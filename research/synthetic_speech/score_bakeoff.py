"""Score a TTS bake-off run: for each TTS model and voice, how many intended amounts each ASR recovers.

A clip "passes" when both ASR models (different developers) recover every intended amount under the
lenient reading, the project's machine-check rule. Usage: python3 score_bakeoff.py runs/<run_id>
"""

import csv
import importlib.util
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("amount_scoring", HERE.parents[1] / "scripts" / "amount_scoring.py")
scoring = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scoring)

run = Path(sys.argv[1])
sent = {r["case_id"]: r for r in csv.DictReader((HERE / "bakeoff_sentences.csv").open(encoding="utf-8"))}
clips = json.loads((run / "clips.json").read_text(encoding="utf-8"))
agg = defaultdict(lambda: defaultdict(int))
rows = []
for c in clips:
    key = (c["model"], c["voice"])
    a = agg[key]
    a["clips"] += 1
    if not c["path"]:
        a["tts_failed"] += 1
        continue
    ref = scoring.parse_amount_list(sent[c["case_id"]]["intended_amounts_inr"])
    a["amounts"] += len(ref)
    passed = True
    for asr in ("tara", "nemotron"):
        text = c.get(f"asr_{asr}")
        if text is None:
            passed = False
            continue
        st = scoring.score_transcript(ref, text)
        le = scoring.score_transcript(ref, text, lenient=True)
        a[f"{asr}_strict"] += st["matched_count"]
        a[f"{asr}_lenient"] += le["matched_count"]
        passed &= le["matched_count"] == len(ref)
        rows.append({"model": c["model"], "voice": c["voice"], "case_id": c["case_id"], "asr": asr, "ref": ref, "found": le["found"], "text": text})
    a["both_pass"] += passed
print(f"{'model/voice':24s} clips  ttsfail  amounts  tara strict/len  nemotron strict/len  clips passing both")
for (m, v), a in sorted(agg.items()):
    print(f"{m + '/' + v:24s} {a['clips']:5d}  {a['tts_failed']:7d}  {a['amounts']:7d}  {a['tara_strict']:6d}/{a['tara_lenient']:<6d}  "
          f"{a['nemotron_strict']:8d}/{a['nemotron_lenient']:<8d}  {a['both_pass']}/{a['clips'] - a['tts_failed']}")
(run / "scores.json").write_text(json.dumps({"summary": {f"{m}/{v}": dict(a) for (m, v), a in agg.items()}, "rows": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
