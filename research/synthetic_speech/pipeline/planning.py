"""Turns generated conversations into planned samples: utterances and short two-speaker dialogues.

Texts come from the existing generator (research/synthetic_speech/gen: 55 templates, labels made
while the text is written). Planning costs no requests. A candidate is dropped before any audio
is requested when the project's amount scorer cannot read its own labelled amounts back from the
text (quality gate 1 of DATASET_SPEC.md), so an unreadable form never wastes a request.

Splits follow the generator's rule: the split is fixed by template id, so a template, all its
conversations, all voices (each voice belongs to one split, voices.json) and all degraded
variants stay on one side.
"""

from __future__ import annotations

import hashlib
import json
import random
import sys
from collections import Counter
from pathlib import Path

from . import licensing, scoring
from .config import GEN_DIR, Settings
from .store import Store, utc_now

HERE = Path(__file__).resolve().parent
# Scenarios added by templates/focus_e.py. The first generator's weights are left untouched.
FOCUS_WEIGHTS = {"confusable_numbers": 8, "invoice": 4, "address_delivery": 3, "refund_dispute": 5, "fd_interest": 2}


def load_generator():
    if str(GEN_DIR) not in sys.path:
        sys.path.insert(0, str(GEN_DIR))
    import dsl
    import generate

    generate.load_templates()
    return dsl, generate


def load_voices(path: str | Path | None = None) -> dict:
    registry = json.loads(Path(path or HERE / "voices.json").read_text(encoding="utf-8"))
    for voice in registry["voices"]:
        assert voice["split"] in ("train", "dev", "test"), voice
    return registry


def voices_for(registry: dict, split: str) -> list[dict]:
    return [v for v in registry["voices"] if v["permitted"] and v["split"] == split]


def compose(turn: dict) -> str:
    """The text sent to the speech model: a [bracket] delivery direction and a scoped pace tag.

    Fish Audio reads [directions] and <slow>/<fast> tags as instructions, not as words.
    """
    text = turn["text"]
    if turn.get("pace") in ("slow", "fast"):
        text = f"<{turn['pace']}>{text}</{turn['pace']}>"
    return f"[{turn['style']}] {text}" if turn.get("style") else text


def _pick_voice(pool: list[dict], gender: str, taken: set[str], rng: random.Random) -> dict:
    options = [v for v in pool if v["key"] not in taken and v["gender"] == gender] or [v for v in pool if v["key"] not in taken]
    return rng.choice(options)


def _readable(turns: list[str], mentions: list[dict]) -> bool:
    """Gate 1: the project scorer reads every labelled amount from the spoken text, with and without punctuation."""
    amounts, text = scoring.amounts(), scoring.text()
    expected = scoring.expected_values(mentions)
    if not expected:
        return True
    joined = " ".join(turns)
    for candidate in (joined, text.normalize_text(joined)):
        if not all(amounts.match_amounts(expected, amounts.extract_numbers(candidate, True))):
            return False
    return True


def plan(settings: Settings, store: Store, provider: str, models: tuple[str, str], batch: str, tts_left: int, asr_left: int,
         licence_registry: dict, voice_registry: dict | None = None, max_samples: int | None = None) -> dict:
    """Add new planned samples while the request pools last. Returns what was planned and what was dropped."""
    dsl, generate = load_generator()
    voice_registry = voice_registry or load_voices()
    counter = store.get("plan_counter", 0)
    store.set("plan_counter", counter + 1)
    rng = random.Random(f"{settings.seed}:{counter}")
    scenarios = {**generate.SCENARIO_WEIGHTS, **FOCUS_WEIGHTS}
    scenarios = {name: weight for name, weight in scenarios.items() if dsl.TEMPLATES.get(name)}
    licence = licensing.sample_fields(licence_registry, settings.intended_use)
    dropped: Counter = Counter()
    per_template: Counter = Counter()
    planned: list[dict] = []
    attempts = 0
    while tts_left > 0 and asr_left > 0 and (max_samples is None or len(planned) < max_samples) and attempts < 4000:
        attempts += 1
        scenario = rng.choices(list(scenarios), list(scenarios.values()))[0]
        template = rng.choice(dsl.TEMPLATES[scenario])
        if per_template[template["id"]] >= settings.per_template_daily_cap:
            dropped["template_cap"] += 1
            continue
        year = rng.randint(*template["years"])
        phenomena = {k: rng.random() < p for k, p in generate.PHENOMENA.items()}
        conv = dsl.Conv(f"conv_{settings.seed}_{counter}_{attempts:05d}", scenario, template["id"], template["roles"], year,
                        random.Random(rng.random()), phenomena, template["personas"])
        template["fn"](conv)
        result = conv.result()
        split = generate.split_of(template["id"])
        pool = voices_for(voice_registry, split)
        if not pool:
            dropped["no_voice_for_split"] += 1
            continue
        picked = _pick_indexes(result, rng, settings, dialogue_ok=len(pool) >= 2 and tts_left >= 2, tts_left=tts_left)
        if picked is None:
            dropped["no_suitable_turns"] += 1
            continue
        indexes, mode = picked
        row = _build_row(settings, provider, models, batch, licence, voice_registry, pool, result, indexes, mode, split, rng)
        if not _readable([t["text"] for t in row["turns"]], row["expected_amounts"]):
            dropped["scorer_cannot_read_own_amounts"] += 1
            continue
        if not store.add_sample(row):
            dropped["duplicate"] += 1
            continue
        per_template[template["id"]] += 1
        planned.append(row)
        tts_left -= len(indexes)
        asr_left -= 1
    return {"planned": planned, "dropped": dict(dropped), "attempts": attempts}


def _pick_indexes(result: dict, rng: random.Random, settings: Settings, dialogue_ok: bool, tts_left: int):
    turns = result["turns"]
    with_amounts = sorted({a["turn"] for a in result["amounts"]})
    words = lambda i: len(turns[i]["text"].split())  # noqa: E731
    if dialogue_ok and rng.random() < settings.dialogue_share and with_amounts:
        length = min(rng.randint(2, settings.max_dialogue_turns), len(turns), tts_left)
        if length >= 2:
            anchor = rng.choice(with_amounts)
            start = rng.randint(max(0, anchor - length + 1), min(anchor, len(turns) - length))
            indexes = list(range(start, start + length))
            if sum(words(i) for i in indexes) <= settings.max_clip_words:
                return indexes, "dialogue"
    pool = with_amounts if with_amounts and rng.random() < 0.92 else [i for i in range(len(turns)) if words(i) >= 6]
    pool = [i for i in pool if 3 <= words(i) <= settings.max_clip_words]
    return ([rng.choice(pool)], "utterance") if pool else None


def _build_row(settings, provider, models, batch, licence, voice_registry, pool, result, indexes, mode, split, rng) -> dict:
    roles = list(dict.fromkeys(result["turns"][i]["speaker"] for i in indexes))
    taken: set[str] = set()
    voices: dict[str, dict] = {}
    for role in roles:
        persona = result["speakers"][role]
        voice = _pick_voice(pool, persona["gender"], taken, rng)
        taken.add(voice["key"])
        voices[role] = {"key": voice["key"], "voice_id": voice["voice_id"], "voice_gender": voice["gender"],
                        "persona_gender": persona["gender"], "gender_matches": voice["gender"] == persona["gender"]}
    styles = voice_registry["styles"]
    turns = []
    for i in indexes:
        turn = result["turns"][i]
        role = turn["speaker"]
        turns.append({"speaker": role, "text": turn["text"], "voice_key": voices[role]["key"],
                      "style": rng.choice(styles.get(role, styles["default"])), "pace": rng.choice(settings.paces)})
    shift = {old: new for new, old in enumerate(indexes)}
    mentions = [{**a, "turn": shift[a["turn"]]} for a in result["amounts"] if a["turn"] in shift]
    numbers = [{**n, "turn": shift[n["turn"]]} for n in result["other_numbers"] if n["turn"] in shift]
    transcript = " ".join(t["text"] for t in turns)
    text_key = hashlib.sha256(json.dumps([transcript, [(t["voice_key"], t["style"], t["pace"]) for t in turns]],
                                         ensure_ascii=False).encode()).hexdigest()
    personas = {role: {k: result["speakers"][role][k] for k in ("gender", "age", "area", "region", "english")} for role in roles}
    return {
        "sample_id": f"synfish-{text_key[:12]}", "batch": batch, "provider": provider, "created_utc": utc_now(), "mode": mode,
        "conversation_id": result["id"], "template_id": result["template"], "scenario": result["scenario"],
        "split_group": result["template"], "planned_split": split, "transcript": transcript, "turns": turns,
        "voices": voices, "settings": {"paces": sorted({t["pace"] for t in turns}), "response_format": settings.response_format},
        "expected_amounts": mentions, "expected_numbers": numbers,
        "coverage": {"forms": sorted({a["form"] for a in mentions}), "phenomena": result["phenomena"], "year": result["year"],
                     "personas": personas, "amount_types": sorted({a["type"] for a in mentions}),
                     "amount_roles": sorted({a["role"] for a in mentions}), "other_number_kinds": sorted({n["kind"] for n in numbers})},
        "text_key": text_key, "stage": "planned", "tts_model": models[0], "asr_model": models[1], **licence,
    }
