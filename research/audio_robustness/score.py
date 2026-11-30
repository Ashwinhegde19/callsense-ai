"""Score a run: WER/CER, monetary amount accuracy, latency and real-time factor.

Usage (from research/audio_robustness): python3 score.py runs/<run_id>
Standard library only; amount reading reuses scripts/amount_scoring.py unchanged.

Writes into the run directory:
  per_clip_scores.jsonl      one row per (model, lang_mode, condition, clip)
  metrics_by_condition.csv   aggregates per (model, lang_mode, condition)
  metrics_by_severity.csv    aggregates per (model, lang_mode, severity), pooling seeds, with
                             per-seed spread and a bootstrap 95% CI for strict amount accuracy
  summary.json               the same tables plus scoring metadata
"""

import csv
import importlib.util
import json
import random
import re
import statistics
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import degrade  # noqa: E402

SPEC = importlib.util.spec_from_file_location("amount_scoring", HERE.parent.parent / "scripts" / "amount_scoring.py")
scoring = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(scoring)

_PUNCT = re.compile(r"[।॥]")


def norm_basic(text: str) -> list[str]:
    text = unicodedata.normalize("NFC", text).lower()
    text = re.sub(r"(?<=\d),(?=\d)", "", text)  # 12,500 -> 12500
    text = _PUNCT.sub(" ", text)
    text = "".join(" " if unicodedata.category(ch).startswith(("P", "S")) else ch for ch in text)
    return text.split()


def norm_folded(text: str) -> list[str]:
    """Basic normalisation plus spelling folds that do not change a Hindi word: nukta removed,
    chandrabindu to anusvara, zero-width joiners removed. Numbers are not converted."""
    text = unicodedata.normalize("NFD", " ".join(norm_basic(text)))
    text = text.replace("़", "").replace("ँ", "ं").replace("‍", "").replace("‌", "")
    return unicodedata.normalize("NFC", text).split()


def drop_numbers(tokens: list[str]) -> list[str]:
    """Remove tokens the amount scorer reads as a number (digits or number words), so the WER
    reflects the non-numeric words only; numbers are scored by the amount metric."""
    return [t for t in tokens if not any(ch.isdigit() for ch in t) and not scoring.extract_numbers(t)]


def edits(ref: list, hyp: list) -> int:
    prev = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, 1):
        cur = [i] + [0] * len(hyp)
        for j, h in enumerate(hyp, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (r != h))
        prev = cur
    return prev[-1]


def load_predictions(run_dir: Path) -> list[dict]:
    rows = []
    for p in sorted((run_dir / "predictions").glob("*.jsonl")):
        rows.extend(json.loads(line) for line in p.open(encoding="utf-8"))
    return rows


def pct(a, b):
    return round(100 * a / b, 2) if b else None


def bootstrap_ci(pairs: list[tuple[int, int]], n=2000, seed=0):
    """pairs: (matched, total) per clip. Percentile CI of pooled accuracy, resampling clips."""
    if not pairs or not sum(t for _, t in pairs):
        return None, None
    rng = random.Random(seed)
    vals = []
    for _ in range(n):
        s = [pairs[rng.randrange(len(pairs))] for _ in pairs]
        tot = sum(t for _, t in s)
        if tot:
            vals.append(100 * sum(m for m, _ in s) / tot)
    vals.sort()
    return round(vals[int(0.025 * len(vals))], 2), round(vals[int(0.975 * len(vals)) - 1], 2)


def main(run_dir: Path):
    sources = {s["clip_id"]: s for s in json.loads((HERE / "sources.json").read_text(encoding="utf-8"))["sources"]}
    preds = load_predictions(run_dir)
    per_clip = []
    for p in preds:
        s = sources[p["clip_id"]]
        hyp = p["text"]
        rb, hb = norm_basic(s["reference_text"]), norm_basic(hyp)
        rf, hf = norm_folded(s["reference_text"]), norm_folded(hyp)
        rc, hc = list("".join(rf)), list("".join(hf))
        rn, hn = drop_numbers(rf), drop_numbers(hf)
        row = {"decoding": p.get("decoding", "greedy")}
        row.update({k: p[k] for k in ("model", "lang_mode", "condition", "clip_id", "latency_seconds", "generate_seconds", "rtf", "duration_seconds", "detected_language")})
        row.update({
            "dataset": s["source_dataset"], "verification_status": s["verification_status"], "category": s["category"],
            "family": degrade.family(p["condition"]), "severity": degrade.severity(p["condition"]),
            "ref_words": len(rb), "edits_basic": edits(rb, hb), "ref_words_folded": len(rf), "edits_folded": edits(rf, hf),
            "ref_chars": len(rc), "edits_chars": edits(rc, hc),
            "ref_words_nonnum": len(rn), "edits_nonnum": edits(rn, hn), "empty_output": not hyp.strip(), "runaway_output": len(hb) > 2 * len(rb) + 5, "hyp": hyp,
        })
        if s["amount_scorable"]:
            ref_amounts = scoring.parse_amount_list(s["reference_amounts_inr"])
            st = scoring.score_transcript(ref_amounts, hyp)
            le = scoring.score_transcript(ref_amounts, hyp, lenient=True)
            row.update({"amount_ref": st["reference"], "amount_total": st["reference_count"],
                        "amount_strict_matched": st["matched_count"], "amount_lenient_matched": le["matched_count"],
                        "amount_strict_found": st["found"], "amount_lenient_found": le["found"]})
        per_clip.append(row)

    with (run_dir / "per_clip_scores.jsonl").open("w", encoding="utf-8") as f:
        for r in per_clip:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    def aggregate(rows):
        out = {"n_rows": len(rows)}
        syn = [r for r in rows if r["dataset"] == "synthetic-indus-pocket-tts"]
        mucs = [r for r in rows if r["dataset"] == "mucs-slr104"]
        mucs_v = [r for r in mucs if r["verification_status"] == "verified"]
        for name, sub in (("syn", syn), ("mucs_all", mucs), ("mucs_verified", mucs_v)):
            out[f"wer_basic_{name}"] = pct(sum(r["edits_basic"] for r in sub), sum(r["ref_words"] for r in sub))
            out[f"wer_folded_{name}"] = pct(sum(r["edits_folded"] for r in sub), sum(r["ref_words_folded"] for r in sub))
            out[f"wer_nonnum_{name}"] = pct(sum(r["edits_nonnum"] for r in sub), sum(r["ref_words_nonnum"] for r in sub))
            out[f"cer_folded_{name}"] = pct(sum(r["edits_chars"] for r in sub), sum(r["ref_chars"] for r in sub))
        am = [r for r in rows if "amount_total" in r]
        mc = [r for r in am if r["verification_status"] == "machine_checked"]
        tot = sum(r["amount_total"] for r in am)
        out.update({
            "amount_total": tot,
            "amount_strict_matched": sum(r["amount_strict_matched"] for r in am),
            "amount_strict_acc": pct(sum(r["amount_strict_matched"] for r in am), tot),
            "amount_lenient_acc": pct(sum(r["amount_lenient_matched"] for r in am), tot),
            "amount_strict_acc_machine_checked": pct(sum(r["amount_strict_matched"] for r in mc), sum(r["amount_total"] for r in mc)),
            "amount_lenient_acc_machine_checked": pct(sum(r["amount_lenient_matched"] for r in mc), sum(r["amount_total"] for r in mc)),
            "clip_all_amounts_strict_pct": pct(sum(r["amount_strict_matched"] == r["amount_total"] for r in am), len(am)),
        })
        out["amount_strict_ci95"] = bootstrap_ci([(r["amount_strict_matched"], r["amount_total"]) for r in am])
        lat = sorted(r["latency_seconds"] for r in rows)
        if lat:
            out.update({
                "latency_mean_s": round(statistics.fmean(lat), 4), "latency_p50_s": round(lat[len(lat) // 2], 4),
                "latency_p90_s": round(lat[min(len(lat) - 1, int(0.9 * len(lat)))], 4),
                "rtf_mean": round(statistics.fmean(r["rtf"] for r in rows), 4),
                "rtf_aggregate": round(sum(r["latency_seconds"] for r in rows) / sum(r["duration_seconds"] for r in rows), 4),
            })
        out["empty_output_pct"] = pct(sum(r["empty_output"] for r in rows), len(rows))
        out["runaway_output_pct"] = pct(sum(r["runaway_output"] for r in rows), len(rows))
        det = [r["detected_language"] for r in rows if r["detected_language"]]
        out["detected_hi_pct"] = pct(sum(d == "hi" for d in det), len(det))
        out["detected_ur_pct"] = pct(sum(d == "ur" for d in det), len(det))
        out["detected_en_pct"] = pct(sum(d == "en" for d in det), len(det))
        return out

    groups = defaultdict(list)
    for r in per_clip:
        groups[(r["model"], r["decoding"], r["lang_mode"], r["condition"])].append(r)
    by_condition = []
    for (m, d, l, c), rows in sorted(groups.items()):
        by_condition.append({"model": m, "decoding": d, "lang_mode": l, "condition": c, "family": degrade.family(c), "severity": degrade.severity(c), **aggregate(rows)})

    sev_groups = defaultdict(list)
    for r in per_clip:
        sev_groups[(r["model"], r["decoding"], r["lang_mode"], r["severity"])].append(r)
    by_severity = []
    for (m, d, l, sv), rows in sorted(sev_groups.items()):
        agg = {"model": m, "decoding": d, "lang_mode": l, "severity": sv, "family": degrade.family(rows[0]["condition"]), **aggregate(rows)}
        seeds = sorted({r["condition"] for r in rows})
        agg["n_seeds"] = len(seeds)
        if len(seeds) > 1:
            per_seed = [aggregate([r for r in rows if r["condition"] == c]) for c in seeds]
            for k in ("amount_strict_acc", "wer_folded_syn", "wer_nonnum_syn", "wer_folded_mucs_all"):
                vals = [p[k] for p in per_seed if p[k] is not None]
                agg[f"{k}_seed_sd"] = round(statistics.pstdev(vals), 2) if len(vals) > 1 else None
        by_severity.append(agg)

    for name, table in (("metrics_by_condition.csv", by_condition), ("metrics_by_severity.csv", by_severity)):
        keys = list(dict.fromkeys(k for row in table for k in row))
        with (run_dir / name).open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=keys)
            w.writeheader()
            for row in table:
                w.writerow({k: (json.dumps(v) if isinstance(v, (list, tuple)) else v) for k, v in row.items()})

    summary = {
        "run_dir": run_dir.name, "n_predictions": len(preds),
        "scoring": {
            "amount_scorer": "scripts/amount_scoring.py (unchanged), strict and lenient readings",
            "amount_reference": "intended amounts of synthetic sentences; C03 (rejected) excluded; degraded clips inherit the clean clip's reference",
            "wer_reference_synthetic": "TTS input text after the TTS model's number expansion (numbers as Hindi words); digit outputs count as errors",
            "wer_reference_mucs": "MUCS source transcripts (unverified) except 3 clips listened by one person",
            "wer_nonnum": "folded WER after removing tokens the amount scorer reads as numbers, on both sides",
            "normalisation": "basic: NFC, lowercase, punctuation/symbols removed; folded: also nukta removed, chandrabindu->anusvara",
            "latency": "wall time per clip, batch 1, feature extraction + generate + decode, CUDA-synchronised, after warm-up",
            "rtf": "latency / audio duration",
            "runaway_output": "hypothesis has more than 2x reference words + 5 (repetition loops / hallucination)",
        },
        "by_severity": by_severity,
    }
    (run_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"scored {len(preds)} predictions -> {run_dir}")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
