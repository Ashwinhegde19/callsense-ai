"""Quality gate 1 (DATASET_SPEC.md §7): every labelled amount must be readable from its own text.

Two checks per conversation:
  span    the scorer reads the label's value from the label's spoken_text, with small
          extensions for forms the project scorer does not know yet (ranges, पेटी/खोखा, "fifteen k").
  turn    the project scorer (scripts/amount_scoring.py, unchanged) finds every labelled value
          in the turn text, in order. This is how real transcripts are scored, so forms that fail
          here are counted per form: they show where the scorer needs extending.

Usage: python label_check.py <conversations.jsonl>
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from amount_scoring import extract_numbers, match_amounts  # noqa: E402

SLANG = {"पेटी": 100_000, "खोखा": 10_000_000, "खोखे": 10_000_000}
UNIT_WORDS = {"सौ": 100, "हज़ार": 1_000, "लाख": 100_000, "करोड़": 10_000_000,
              "hundred": 100, "thousand": 1_000, "lakh": 100_000, "crore": 10_000_000}
APPROX = re.compile(r"^(करीब करीब|करीब|लगभग|तकरीबन|around|approx)\s+")


def read_span(text: str, form: str) -> list[int]:
    """Values the span stands for (two for a range)."""
    text = APPROX.sub("", text)
    words = text.split()
    if form == "slang" and words and words[-1] in SLANG:
        return [int(n * SLANG[words[-1]]) for n in extract_numbers(" ".join(words[:-1]))[:1]]
    if form == "en_short" and words and words[-1] == "k":
        return [int(n * 1_000) for n in extract_numbers(" ".join(words[:-1]))[:1]]
    if form in ("range_shared_unit", "range_full"):
        left, right = re.split(r"\s*-\s*|\s+से\s+|\s+to\s+", text, maxsplit=1)
        hi = extract_numbers(right)
        lo = extract_numbers(left)
        if not hi or not lo:
            return []
        hi_v, lo_v = int(hi[-1]), int(lo[0])
        unit = UNIT_WORDS.get(right.split()[-1])
        if form == "range_shared_unit" and unit and lo_v < unit:
            lo_v *= unit  # "बारह-पंद्रह सौ": the unit of the second number applies to the first
        return [lo_v, hi_v]
    return [int(n) if float(n).is_integer() else n for n in extract_numbers(text)]


def expected(a: dict) -> list[int]:
    return [a["min_inr"], a["max_inr"]] if "min_inr" in a else [a["value_inr"]]


def check(convs: list[dict]) -> dict:
    span_fail, turn_fail = [], Counter()
    by_form = Counter()
    for c in convs:
        by_turn = defaultdict(list)
        for a in c["amounts"]:
            by_form[a["form"]] += 1
            if read_span(a["spoken_text"], a["form"]) != expected(a):
                span_fail.append((c["id"], a["spoken_text"], expected(a), read_span(a["spoken_text"], a["form"])))
            by_turn[a["turn"]].append(a)
        for t, amounts in by_turn.items():
            ref = [v for a in amounts for v in expected(a)]
            found = extract_numbers(c["turns"][t]["text"])
            ok = match_amounts(ref, found)
            i = 0
            for a in amounts:
                n = len(expected(a))
                if not all(ok[i:i + n]):
                    turn_fail[a["form"]] += 1
                i += n
    return {"mentions": sum(by_form.values()), "span_fail": span_fail, "turn_fail_by_form": turn_fail,
            "by_form": by_form}


def main() -> None:
    convs = [json.loads(line) for line in open(sys.argv[1])]
    r = check(convs)
    print(f"{len(convs)} conversations, {r['mentions']} amount mentions")
    print(f"span check failures: {len(r['span_fail'])}")
    for f in r["span_fail"][:30]:
        print("  ", f)
    print("project-scorer misses by form (turn text):")
    for form, n in sorted(r["by_form"].items(), key=lambda x: -x[1]):
        print(f"   {form:18s} {r['turn_fail_by_form'][form]:4d} / {n}")
    sys.exit(1 if r["span_fail"] else 0)


if __name__ == "__main__":
    main()
