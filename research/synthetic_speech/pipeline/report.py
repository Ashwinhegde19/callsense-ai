"""Daily summary report (Markdown and JSON) built from the progress database."""

from __future__ import annotations

import json
from collections import Counter

from . import licensing, scoring
from .config import PROVIDERS, Settings
from .store import Store, utc_day


def _percent(value) -> str:
    return "n/a" if value is None else f"{100 * value:.1f}%"


def _amount_rates(samples: list[dict], key: str) -> dict:
    """Exact amount match rate over samples that have this recogniser's transcript, strict and lenient."""
    amounts = scoring.amounts()
    out = {}
    for mode, lenient in (("strict", False), ("lenient", True)):
        scores = []
        for s in samples:
            from .qc import clean_asr
            text = clean_asr(s.get("asr_text" if key == "fish" else "local_asr_text"))
            if text is not None and s["expected_amounts"]:
                scores.append(amounts.score_transcript(scoring.expected_values(s["expected_amounts"]), text, lenient))
        out[mode] = {"mentions": sum(x["reference_count"] for x in scores), "matched": sum(x["matched_count"] for x in scores),
                     "rate": amounts.exact_amount_match_rate(scores)}
    return out


def _corpus(samples: list[dict], key: str) -> dict | None:
    text = scoring.text()
    from .qc import clean_asr
    field = "asr_text" if key == "fish" else "local_asr_text"
    clips = [text.score_clip(s["transcript"], clean_asr(s[field])) for s in samples if s.get(field) is not None]
    if not clips:
        return None
    totals = text.corpus_scores(clips)
    return {"clips": len(clips), "wer_normalized": totals["normalized"]["wer"]["rate"], "cer_normalized": totals["normalized"]["cer"]["rate"],
            "wer_raw": totals["raw"]["wer"]["rate"], "cer_raw": totals["raw"]["cer"]["rate"]}


def build(store: Store, settings: Settings, licence: dict, day: str | None = None) -> dict:
    day = day or utc_day()
    data: dict = {"day_utc": day, "providers": {}, "licence": {use: e["status"] for use, e in licence["uses"].items()}}
    scored = [s for s in store.samples() if s["stage"] in ("scored", "complete")]
    for name, cfg in PROVIDERS.items():
        used = store.requests_used(name, day)
        mine = [s for s in store.samples(name)]
        data["providers"][name] = {
            "models": [cfg.tts_model, cfg.asr_model], "quota": {"total": cfg.quota.daily_total, "tts": cfg.quota.daily_tts, "asr": cfg.quota.daily_asr,
                                                                "reserve": cfg.quota.daily_reserve},
            "requests_today": used, "outcomes_today": [dict(r) for r in store.request_outcomes(name, day)],
            "halt": store.get(f"halt:{name}"), "cost_alert": store.get(f"cost_alert:{name}"),
            "daily_enabled": store.get(f"daily_enabled:{name}"), "pilot_review": store.get(f"pilot_review:{name}"),
            "samples": len(mine), "stages": dict(Counter(s["stage"] for s in mine)),
        }
        runs = [r for r in store.runs(name) if r["summary"]]
        if runs:
            last = runs[-1]["summary"]
            data["providers"][name]["last_run"] = {k: last.get(k) for k in ("run_id", "mode", "stopped_because", "cost_check", "account_before", "account_after", "free_check")}
    passed = [s for s in scored if s["qc_status"] == "pass"]
    quarantined = [s for s in scored if s["qc_status"] == "quarantined"]
    data["samples"] = {
        "total": len(store.samples()), "by_stage": store.count_by("stage"), "scored": len(scored), "passed": len(passed), "quarantined": len(quarantined),
        "failed": len(store.samples(stages=("failed",))), "machine_checked": sum(s["verification_status"] == "machine_checked" for s in scored),
        "human_verified": 0, "by_split": dict(Counter(s["planned_split"] for s in scored)), "by_mode": dict(Counter(s["mode"] for s in scored)),
        "quarantine_reasons": dict(Counter(r for s in quarantined for r in s["quarantine_reasons"])),
        "audio_seconds": {"all_scored": round(sum(s["duration_seconds"] or 0 for s in scored), 1), "passed": round(sum(s["duration_seconds"] or 0 for s in passed), 1)},
        "variants": len(store.variants()),
    }
    data["accuracy"] = {"fish_asr": {"amounts": _amount_rates(scored, "fish"), "text": _corpus(scored, "fish")},
                        "local_asr": {"amounts": _amount_rates(scored, "local"), "text": _corpus(scored, "local")}}
    data["coverage"] = {
        "forms": dict(Counter(f for s in scored for f in s["coverage"]["forms"])),
        "phenomena": dict(Counter(p for s in scored for p in s["coverage"]["phenomena"])),
        "scenarios": dict(Counter(s["scenario"] for s in scored)), "voices": dict(Counter(v["key"] for s in scored for v in s["voices"].values())),
        "paces": dict(Counter(t["pace"] for s in scored for t in s["turns"])),
    }
    return data


def to_markdown(data: dict) -> str:
    out = [f"# Synthetic speech pipeline: daily report {data['day_utc']} (UTC)", "",
           "Machine-checked clips are not human-verified. No clip in this dataset has been listened to by a person unless a `verified` status says so, and this pipeline never writes one.", "",
           "## Requests today (failed attempts count)", "", "| Provider | Pool | Used | Quota |", "|---|---|---|---|"]
    for name, p in data["providers"].items():
        for pool in ("tts", "asr", "reserve", "total"):
            out.append(f"| {name} | {pool} | {p['requests_today'].get(pool, 0)} | {p['quota'][pool]} |")
    out += ["", "| Provider | Halt | Cost alert | Daily generation enabled | Pilot reviewed |", "|---|---|---|---|---|"]
    for name, p in data["providers"].items():
        out.append(f"| {name} | {p['halt']['reason'][:80] if p['halt'] else 'none'} | {p['cost_alert']['detail'][:80] if p['cost_alert'] else 'none'} | "
                   f"{'yes' if p['daily_enabled'] else 'no'} | {'yes' if p['pilot_review'] else 'no'} |")
    s = data["samples"]
    out += ["", "## Samples", "", f"- Total {s['total']}; scored {s['scored']}; passed {s['passed']}; quarantined {s['quarantined']}; failed {s['failed']}.",
            f"- Machine-checked {s['machine_checked']}; human-verified {s['human_verified']}.",
            f"- Audio generated: {s['audio_seconds']['all_scored']} s scored, {s['audio_seconds']['passed']} s passed. Variants: {s['variants']}.",
            f"- By split: {s['by_split']}. By kind: {s['by_mode']}.", f"- Quarantine reasons: {s['quarantine_reasons'] or 'none'}."]
    out += ["", "## Accuracy against the intended transcripts", "", "| Recogniser | Amounts strict | Amounts lenient | WER (normalized) | CER (normalized) |", "|---|---|---|---|---|"]
    for key, label in (("fish_asr", "Fish Transcribe 2 Pro"), ("local_asr", "Whisper large-v3 (local)")):
        a, t = data["accuracy"][key]["amounts"], data["accuracy"][key]["text"]
        out.append(f"| {label} | {a['strict']['matched']}/{a['strict']['mentions']} ({_percent(a['strict']['rate'])}) | "
                   f"{a['lenient']['matched']}/{a['lenient']['mentions']} ({_percent(a['lenient']['rate'])}) | "
                   f"{_percent(t['wer_normalized']) if t else 'n/a'} | {_percent(t['cer_normalized']) if t else 'n/a'} |")
    c = data["coverage"]
    out += ["", "## Coverage", "", f"- Number forms: {c['forms']}", f"- Phenomena: {c['phenomena']}", f"- Voices: {c['voices']}", f"- Pace: {c['paces']}",
            f"- Scenarios: {c['scenarios']}", "", "## Licence status", ""]
    out += [f"- `{use}`: {status}" for use, status in data["licence"].items()]
    return "\n".join(out) + "\n"


def write(store: Store, settings: Settings, licence: dict, day: str | None = None) -> tuple[dict, str]:
    data = build(store, settings, licence, day)
    folder = settings.dataset_dir / "reports"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{data['day_utc']}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    markdown = to_markdown(data)
    (folder / f"{data['day_utc']}.md").write_text(markdown, encoding="utf-8")
    return data, str(folder / f"{data['day_utc']}.md")
