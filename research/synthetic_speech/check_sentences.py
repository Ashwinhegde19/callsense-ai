"""Check that the amount scorer reads every intended amount from the sentence text itself.

Usage: python3 check_sentences.py SENTENCES.csv
"""

import csv
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("amount_scoring", ROOT / "scripts" / "amount_scoring.py")
scoring = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scoring)

ok = tot = 0
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8")):
    ref = scoring.parse_amount_list(r["intended_amounts_inr"])
    s = scoring.score_transcript(ref, r["text"])
    ok += s["matched_count"]
    tot += s["reference_count"]
    if s["matched_count"] < s["reference_count"]:
        print("SCORER MISS", r["case_id"], ref, s["found"])
print(f"scorer reads {ok}/{tot} intended amounts from the text")
