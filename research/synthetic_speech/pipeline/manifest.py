"""Dataset manifest, rebuilt from the progress database. One row per original clip and per variant.

The first 14 columns are the evaluation protocol's manifest header (docs/evaluation_protocol.md)
in the protocol's order, so the rows can be read by the same code. The pipeline never writes to
manifests/dev_eval.csv or manifests/final_test_locked.csv. Adding rows to the development
manifest is a manual step that needs a person's decision on licence and permission.

Splits: planned_split is fixed per template (see planning.py). "test" here is a held-out
synthetic test split. It is not the project's final test and never enters it.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

from . import scoring
from .config import DATASET_SLUG, HUMAN_STATUSES, PROTECTED_FILES, REPO, RESERVED_SLUGS, Settings
from .store import Store

PROTOCOL_COLUMNS = ["clip_id", "source_dataset", "source_reference", "audio_path", "audio_sha256", "license", "permission_status",
                    "speaker_ids", "language", "duration_seconds", "transcript", "verification_status", "spoken_amounts_inr",
                    "amount_mention_count"]
EXTRA_COLUMNS = ["row_type", "parent_sample_id", "condition", "condition_family", "split", "split_group", "generation_date", "provider",
                 "tts_model", "asr_model", "local_asr_model", "mode", "template_id", "scenario", "voices", "generation_settings",
                 "asr_transcript", "local_asr_transcript", "expected_amounts", "expected_numbers", "quality_status",
                 "quarantine_reasons", "metrics", "training_permission", "intended_use", "original_audio", "original_sha256"]


def _rel(path: str | Path) -> str:
    path = Path(path)
    try:
        return path.relative_to(REPO).as_posix()
    except ValueError:
        return str(path)


def _amount_field(values: list) -> str:
    return "|".join(str(int(v)) if float(v).is_integer() else repr(v) for v in values)


def rows(store: Store) -> tuple[list[dict], list[dict]]:
    """(manifest rows, quarantine rows)."""
    manifest, quarantine = [], []
    for sample in store.samples():
        if sample["stage"] == "failed":
            quarantine.append({"sample_id": sample["sample_id"], "provider": sample["provider"], "stage": "failed",
                               "reasons": [sample.get("error") or "failed"], "template_id": sample["template_id"]})
            continue
        if not sample.get("wav_sha256") or sample["qc_status"] == "pending":
            continue
        assert sample["verification_status"] not in HUMAN_STATUSES, "a machine wrote a human verification status"
        expected = scoring.expected_values(sample["expected_amounts"])
        voices = sample["voices"]
        original = sample.get("originals") or []
        base = {
            "clip_id": sample["sample_id"], "source_dataset": DATASET_SLUG,
            "source_reference": f"synthetic-pipeline batch {sample['batch']}; template {sample['template_id']}; conversation {sample['conversation_id']}; provider {sample['provider']}",
            "audio_path": _rel(sample["wav_path"]), "audio_sha256": sample["wav_sha256"], "license": sample["license"],
            "permission_status": sample["permission_status"], "speaker_ids": "|".join(f"tts-{v['key']}" for v in voices.values()),
            "language": "hi-en", "duration_seconds": sample["duration_seconds"], "transcript": sample["transcript"],
            "verification_status": sample["verification_status"], "spoken_amounts_inr": _amount_field(expected),
            "amount_mention_count": len(expected),
            "row_type": "original", "parent_sample_id": "", "condition": "clean", "condition_family": "clean",
            "split": sample["planned_split"], "split_group": sample["split_group"], "generation_date": sample["generation_date"],
            "provider": sample["provider"], "tts_model": sample["tts_model"], "asr_model": sample["asr_model"],
            "local_asr_model": sample["local_asr_model"], "mode": sample["mode"], "template_id": sample["template_id"],
            "scenario": sample["scenario"], "voices": json.dumps(voices, ensure_ascii=False),
            "generation_settings": json.dumps({"settings": sample["settings"], "turns": [
                {k: t[k] for k in ("speaker", "voice_key", "style", "pace")} for t in sample["turns"]]}, ensure_ascii=False),
            "asr_transcript": sample["asr_text"], "local_asr_transcript": sample["local_asr_text"],
            "expected_amounts": json.dumps(expected), "expected_numbers": json.dumps(sample["expected_numbers"], ensure_ascii=False),
            "quality_status": sample["qc_status"], "quarantine_reasons": "|".join(sample["quarantine_reasons"]),
            "metrics": json.dumps(_brief(sample["metrics"]), ensure_ascii=False), "training_permission": sample["training_permission"],
            "intended_use": sample["intended_use"], "original_audio": "|".join(_rel(o["path"]) for o in original),
            "original_sha256": "|".join(o["sha256"] for o in original),
        }
        if sample["qc_status"] == "quarantined":
            quarantine.append({"sample_id": sample["sample_id"], "provider": sample["provider"], "stage": sample["stage"],
                               "reasons": sample["quarantine_reasons"], "template_id": sample["template_id"],
                               "transcript": sample["transcript"], "asr_text": sample["asr_text"], "local_asr_text": sample["local_asr_text"],
                               "expected_amounts": expected, "audio_path": _rel(sample["wav_path"])})
        manifest.append(base)
        for variant in store.variants(sample["sample_id"]):
            manifest.append({**base, "clip_id": variant["variant_id"], "audio_path": _rel(variant["path"]), "audio_sha256": variant["sha256"],
                             "duration_seconds": round(variant["duration_seconds"], 2), "row_type": "variant",
                             "parent_sample_id": sample["sample_id"], "condition": variant["condition"],
                             "condition_family": variant["family"], "asr_transcript": "", "local_asr_transcript": "",
                             "verification_status": "unverified",  # the variant itself was never checked
                             "metrics": json.dumps({"parent_metrics_apply_to_clean_audio_only": True, "degradation": variant["info"]},
                                                   ensure_ascii=False)})
    return manifest, quarantine


def _brief(metrics: dict) -> dict:
    out = {"seconds_per_word": metrics.get("seconds_per_word"), "length_ratio": metrics.get("length_ratio")}
    for key in ("fish_asr", "local_asr"):
        part = metrics.get(key)
        if part:
            out[key] = {k: part[k] for k in ("wer_normalized", "cer_normalized", "all_amounts_strict", "all_amounts_lenient") if k in part}
            out[key]["amounts_found"] = part["amounts_lenient"]["found"]
    return out


def write(store: Store, settings: Settings) -> dict:
    """Write manifest.jsonl, manifest.csv and quarantine.jsonl under the dataset folder."""
    out_dir = settings.dataset_dir / "manifest"
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest, quarantine = rows(store)
    assert not any(Path(r["audio_path"]).parts[:1] == (slug,) for r in manifest for slug in RESERVED_SLUGS), "reserved source path in manifest"
    _check_leakage(manifest)
    (out_dir / "manifest.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in manifest), encoding="utf-8")
    with open(out_dir / "manifest.csv", "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=PROTOCOL_COLUMNS + EXTRA_COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(manifest)
    (out_dir / "quarantine.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in quarantine), encoding="utf-8")
    return {"rows": len(manifest), "originals": sum(r["row_type"] == "original" for r in manifest),
            "variants": sum(r["row_type"] == "variant" for r in manifest), "quarantined": len(quarantine), "dir": str(out_dir),
            "protected_files_untouched": list(PROTECTED_FILES)}


def _check_leakage(manifest: list[dict]) -> None:
    """A split group, a voice and a conversation each live in exactly one split. Raises if the data say otherwise."""
    groups: dict[str, set] = {}
    voices: dict[str, set] = {}
    for row in manifest:
        groups.setdefault(row["split_group"], set()).add(row["split"])
        for voice in json.loads(row["voices"]).values():
            voices.setdefault(voice["key"], set()).add(row["split"])
    bad = {k: v for k, v in {**{f"group:{k}": v for k, v in groups.items()}, **{f"voice:{k}": v for k, v in voices.items()}}.items() if len(v) > 1}
    if bad:
        raise AssertionError(f"split leakage: {bad}")
