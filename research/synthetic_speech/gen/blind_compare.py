"""Quality gate 2: compare labels with a blind extraction made by another model from the text alone.

Usage: python blind_compare.py <conversations.jsonl> <blind_extraction.json>
A mention matches when the same turn has the same value (or the same min/max for a range).
"""

from __future__ import annotations

import json
import sys
from collections import Counter


def key(turn: int, a: dict) -> tuple:
    if "min_inr" in a or "min" in a:
        return (turn, a.get("min_inr", a.get("min")), a.get("max_inr", a.get("max")))
    return (turn, a.get("value_inr", a.get("value")))


def main() -> None:
    convs = [json.loads(line) for line in open(sys.argv[1])]
    blind = json.load(open(sys.argv[2]))
    total = agree = 0
    bad = []
    for c in convs:
        ref = Counter(key(a["turn"], a) for a in c["amounts"])
        got = Counter(key(m["turn"], m) for m in blind.get(c["id"], []))
        total += sum(ref.values())
        agree += sum((ref & got).values())
        missing, extra = ref - got, got - ref
        if missing or extra:
            bad.append((c["id"], sorted(missing.elements()), sorted(extra.elements())))
    print(f"{len(convs)} conversations, {total} labelled mentions, {agree} found by blind extraction "
          f"({agree / total:.1%}); conversations with any disagreement: {len(bad)}")
    for cid, missing, extra in bad:
        print(f"  {cid}: labelled-not-found {missing}  found-not-labelled {extra}")
    unsure = blind.get("_unsure", [])
    print(f"blind extractor unsure items: {len(unsure)}")
    for u in unsure:
        print("  ", u)


if __name__ == "__main__":
    main()
