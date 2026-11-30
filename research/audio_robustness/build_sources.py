"""Build sources.json: the clean source clips, their references, and their provenance.

Run from the repository root. Reads only local, already-collected data:
- synthetic batch 1 clean clips (manifests/dev_eval.csv + outputs/synthetic_batch1/generation.json)
- MUCS SLR104 test clips present under data/mucs-slr104/test (excluding cuts rejected by a person)

No reference is created here. Synthetic references are the words the TTS model was asked to
say (after its own number expansion) and the amounts each sentence was written to contain.
MUCS references are the source dataset transcripts, except the three re-cut clips whose
transcripts a person checked on 2026-11-30.
"""

import csv
import hashlib
import json
import wave
from pathlib import Path

import os
import subprocess

HERE = Path(__file__).resolve().parent
OUT = HERE / "sources.json"
# Local data (data/, manifests/, outputs/) is gitignored and lives in the main checkout, not in worktrees.
ROOT = Path(os.environ.get("CALLSENSE_DATA_ROOT") or Path(subprocess.run(
    ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True, text=True, cwd=HERE).stdout.strip()).parent)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def duration(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (16000, 1, 2), path
        return w.getnframes() / w.getframerate()


manifest = list(csv.DictReader((ROOT / "manifests" / "dev_eval.csv").open(encoding="utf-8", newline="")))
by_path = {r["audio_path"]: r for r in manifest}
generation = json.loads((ROOT / "outputs" / "synthetic_batch1" / "generation.json").read_text(encoding="utf-8"))
cases = {r["case_id"]: r for r in csv.DictReader((ROOT / "synthetic" / "amount_cases.csv").open(encoding="utf-8", newline=""))}

sources = []
for case in generation["cases"]:
    cid = case["case_id"]
    clean_row = by_path[case["clean_path"]]
    phone_row = by_path.get(case["phone_noise_path"])
    path = ROOT / case["clean_path"]
    assert sha256(path) == clean_row["audio_sha256"], cid
    sources.append({
        "clip_id": f"syn-{cid.lower()}",
        "source_dataset": "synthetic-indus-pocket-tts",
        "manifest_clip_id": clean_row["clip_id"],
        "case_id": cid,
        "category": cases[cid]["category"],
        "audio_path": case["clean_path"],
        "audio_sha256": clean_row["audio_sha256"],
        "duration_seconds": round(duration(path), 3),
        "reference_text": case["text_after_tts_normalisation"],
        "reference_text_origin": "TTS input after the TTS model's own number expansion (not a listened transcript)",
        "reference_amounts_inr": clean_row["spoken_amounts_inr"],
        "verification_status": clean_row["verification_status"],
        "amount_scorable": clean_row["verification_status"] != "rejected",
        "legacy_phone_noise_path": case["phone_noise_path"],
        "legacy_phone_noise_sha256": phone_row["audio_sha256"] if phone_row else None,
        "license": clean_row["license"],
    })

# MUCS: skip the three source-timestamp cuts a person rejected; use their re-cuts instead.
rejected_paths = {r["audio_path"] for r in manifest if r["source_dataset"] == "mucs-slr104" and r["verification_status"] == "rejected"}
human = json.loads((ROOT / "outputs" / "mucs_candidates" / "human_check_mucs_0005_0007.json").read_text(encoding="utf-8"))
verified = {c["audio_path"]: c for c in human["clips"]}
for wav in sorted((ROOT / "data" / "mucs-slr104" / "test").glob("*.wav")):
    rel = wav.relative_to(ROOT).as_posix()
    if rel in rejected_paths:
        continue
    text = wav.with_suffix(".txt").read_text(encoding="utf-8").strip()
    row = by_path.get(rel)
    status = "unverified"
    if rel in verified:
        assert sha256(wav) == verified[rel]["audio_sha256"]
        text, status = verified[rel]["transcript"], "verified"
    sources.append({
        "clip_id": "mucs-" + wav.stem.lower().replace("_", "-"),
        "source_dataset": "mucs-slr104",
        "manifest_clip_id": row["clip_id"] if row else (next(c["clip_id"] for c in human["clips"] if c["audio_path"] == rel) if rel in verified else None),
        "case_id": None,
        "category": "mucs",
        "audio_path": rel,
        "audio_sha256": sha256(wav),
        "duration_seconds": round(duration(wav), 3),
        "reference_text": text,
        "reference_text_origin": "listened by one person 2026-11-30" if status == "verified" else "MUCS source transcript (script for narrator; source timestamps known to be misaligned in some cuts)",
        "reference_amounts_inr": "" if status == "verified" else None,
        "verification_status": status,
        "amount_scorable": False,
        "license": "CC-BY-SA-4.0",
    })

OUT.write_text(json.dumps({"sources": sources}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(len(sources), "sources;", sum(s["source_dataset"] == "mucs-slr104" for s in sources), "MUCS;",
      round(sum(s["duration_seconds"] for s in sources), 1), "s audio")
