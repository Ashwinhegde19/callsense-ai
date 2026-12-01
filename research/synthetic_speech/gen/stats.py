"""Compare a generated set with the targets in DATASET_SPEC.md.

Usage: python stats.py <conversations.jsonl>
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter

from generate import PHENOMENA, SCENARIO_WEIGHTS
from verbalise import TARGET

LATIN = re.compile(r"[A-Za-z]")
WORD = re.compile(r"[A-Za-z']+|[ऀ-ॿ]+")
SPEC_FORMS = {  # DATASET_SPEC.md §3 targets (share of amount mentions)
    "hi_standard": 0.30, "hi_sau": 0.12, "hi_fraction": 0.12, "en_words": 0.15, "lakh_decimal": 0.06,
    "range": 0.05, "approx": 0.04, "slang": 0.02, "digit_pair": 0.02, "en_short": 0.02,
}


def main() -> None:
    convs = [json.loads(line) for line in open(sys.argv[1])]
    n = len(convs)
    mentions = [a for c in convs for a in c["amounts"]]
    forms = Counter("range" if a["form"].startswith("range") else a["form"] for a in mentions)
    forms["approx"] = sum(a["approx"] for a in mentions)
    print(f"{n} conversations, {len(mentions)} amount mentions, "
          f"{len(mentions) / n:.1f} per conversation, {sum(len(c['turns']) for c in convs) / n:.1f} turns each")
    print("\namount forms (share of mentions vs spec target):")
    for f, target in SPEC_FORMS.items():
        print(f"  {f:14s} {forms[f] / len(mentions):6.1%}   target {target:.0%}")
    print("\nphenomena (share of conversations vs target):")
    for p, target in PHENOMENA.items():
        print(f"  {p:12s} {sum(p in c['phenomena'] for c in convs) / n:6.1%}   target {target:.0%}")
    multi = sum(len({(a.get('value_inr'), a['type']) for a in c['amounts']}) >= 2 for c in convs) / n
    neg = sum(any(a["role"] in ("countered",) for a in c["amounts"]) for c in convs) / n
    distr = sum(bool(c["other_numbers"]) for c in convs) / n
    print(f"  several distinct amounts {multi:6.1%}   target 50%")
    print(f"  negotiation              {neg:6.1%}   target 20%")
    print(f"  distractor numbers       {distr:6.1%}   target 40%")
    print("\nEnglish share of words, by speaker role:")
    by_role = Counter(), Counter()
    for c in convs:
        for t in c["turns"]:
            words = WORD.findall(t["text"])
            by_role[0][t["speaker"]] += sum(bool(LATIN.match(w)) for w in words)
            by_role[1][t["speaker"]] += len(words)
    for role, total in by_role[1].most_common():
        print(f"  {role:15s} {by_role[0][role] / total:6.1%}  ({total} words)")
    print("\nscenarios:")
    sc = Counter(c["scenario"] for c in convs)
    tw = sum(SCENARIO_WEIGHTS.values())
    for s, w in SCENARIO_WEIGHTS.items():
        print(f"  {s:22s} {sc[s]:4d}  ({sc[s] / n:5.1%} vs {w / tw:5.1%})")
    print("\nsplits:", dict(Counter(c["split"] for c in convs)))
    years = Counter(c["year"] // 5 * 5 for c in convs)
    print("years:", dict(sorted(years.items())))


if __name__ == "__main__":
    main()
