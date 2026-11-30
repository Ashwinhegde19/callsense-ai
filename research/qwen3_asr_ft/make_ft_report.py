"""Markdown tables for a fine-tuning run, from score.py outputs and train_*.json summaries.

Usage: python3 make_ft_report.py runs/<run_id> [whisper_run_dir]
"""

import csv
import json
import sys
from pathlib import Path

run = Path(sys.argv[1])
rows = list(csv.DictReader((run / "metrics_by_condition.csv").open(encoding="utf-8")))
if len(sys.argv) > 2:  # add Whisper large-v3 / turbo greedy forced-hi on the same conditions, for reference
    conds = {r["condition"] for r in rows}
    for r in csv.DictReader((Path(sys.argv[2]) / "metrics_by_condition.csv").open(encoding="utf-8")):
        if r["lang_mode"] == "hi" and r["decoding"] == "greedy" and r["condition"] in conds and r["model"] != "whisper-small":
            rows.append(r)
models = sorted({r["model"] for r in rows}, key=lambda m: (not m.startswith("qwen"), m))
conds = list(dict.fromkeys(r["condition"] for r in rows if r["model"].startswith("qwen")))
idx = {(r["model"], r["condition"]): r for r in rows}
out = [f"# Qwen3-ASR fine-tuning results ({run.name})", "",
       "Amount accuracy: 41 synthetic TTS sentences (51 amounts), preliminary, not human-verified. "
       "MUCS WER: mostly unverified source transcripts. Language forced to Hindi for all models. Whisper rows come from the earlier audio_robustness greedy run.", ""]
for metric, label, nd in (("amount_strict_acc", "Amount accuracy, strict (%)", 1), ("amount_lenient_acc", "Amount accuracy, lenient (%)", 1),
                          ("cer_folded_syn", "CER synthetic (%)", 1), ("wer_nonnum_syn", "WER synthetic, non-number words (%)", 1),
                          ("wer_folded_mucs_all", "WER MUCS (%)", 1), ("rtf_aggregate", "Real-time factor", 3), ("latency_mean_s", "Mean latency (s)", 3)):
    out += [f"## {label}", "", "| condition | " + " | ".join(models) + " |", "|---|" + "---|" * len(models)]
    for c in conds:
        cells = []
        for m in models:
            r = idx.get((m, c))
            cells.append(f"{float(r[metric]):.{nd}f}" if r and r.get(metric) not in (None, "") else "")
        out.append(f"| {c} | " + " | ".join(cells) + " |")
    out.append("")
out += ["## Training", ""]
for p in sorted(run.glob("train_*.json")):
    s = json.loads(p.read_text())
    losses = [(h.get("step"), h["loss"]) for h in s.get("log_history", []) if "loss" in h]
    out.append(f"- **{s['model']} / {s['variant']}**: return code {s['returncode']}, {s['train_seconds']} s on {s.get('gpu_name')}, "
               f"steps {s.get('global_step')}/{s.get('max_steps')}, loss {losses[0][1] if losses else 'n/a'} -> {losses[-1][1] if losses else 'n/a'}, "
               f"checkpoints {s.get('checkpoints')}")
(run / "RESULTS.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print("wrote", run / "RESULTS.md")
