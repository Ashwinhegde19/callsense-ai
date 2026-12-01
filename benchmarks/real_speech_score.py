"""Score the saved predictions for the real speech development clips.

Reads every predictions_*.raw.json in outputs/real_speech_benchmark1/ and the reference
transcripts from manifests/dev_eval.csv. Reference transcripts are only read. Nothing
in the manifest is changed.

For each system it writes errors_<system>.json with every clip's scores and labelled
word errors, and one scores.json with corpus results. Human-verified and
machine-checked clips are always reported separately. Standard library only.

Usage, from the repository root: real_speech_score.py
"""

import csv
import importlib.util
import json
from pathlib import Path

ROOT = Path.cwd()
OUT = ROOT / "outputs" / "real_speech_benchmark1"
SPEC = importlib.util.spec_from_file_location("error_analysis", ROOT / "scripts" / "error_analysis.py")
analysis = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(analysis)
scoring = analysis.text_scoring

# English words that the MUCS references write in Devanagari. Hand-listed from the 16
# reference transcripts by the project, so that errors can be split by spoken language.
ENGLISH_IN_DEVANAGARI = {"आइकन", "इनबॉक्स", "क्लिक", "टैब", "डायलॉग", "बॉक्स", "पैन", "लेआउट", "पैनल"}
FORGIVEN = ("script", "spelling", "word_boundary")  # not recognition errors


def language(word: str) -> str:
    if analysis.script_of(word) == "latin" or word in ENGLISH_IN_DEVANAGARI:
        return "english"
    return "hindi" if analysis.script_of(word) == "devanagari" else "other"


def percent(measure: dict) -> str:
    return "n/a" if measure["rate"] is None else f"{100 * measure['rate']:.1f}%"


def main() -> None:
    rows = csv.DictReader((ROOT / "manifests" / "dev_eval.csv").open(encoding="utf-8", newline=""))
    references = {row["clip_id"]: row for row in rows if row["source_dataset"] == "mucs-slr104" and row["verification_status"] in scoring.SCORED_STATUSES}
    summary = {"note": "Preliminary development results. Human-verified and machine-checked clips are reported separately.", "systems": {}}
    disagreements: dict[tuple, list[str]] = {}

    for path in sorted(OUT.glob("predictions_*.raw.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        name = data["system"]
        clips = []
        for result in data["results"]:
            row = references[result["clip_id"]]
            assert row["audio_sha256"] == result["audio_sha256"], result["clip_id"]
            reference, prediction = row["transcript"], result["text"]
            errors = analysis.classify_errors(reference, prediction)
            for error in errors:
                if error["label"] in ("different_word", "deletion"):
                    disagreements.setdefault((result["clip_id"], error["reference"], error["hypothesis"]), []).append(name)
            reference_words = scoring.words(reference, True)
            written = {"latin": 0, "devanagari": 0, "other": 0, "missing": 0}  # how the transcript wrote each English word
            for kind, ref, hyp in scoring.align(reference_words, scoring.words(prediction, True)):
                if ref is not None and language(ref) == "english":
                    script = "missing" if hyp is None else analysis.script_of(hyp)
                    written[script if script in written else "other"] += 1
            clips.append(
                {
                    "clip_id": result["clip_id"], "verification_status": row["verification_status"], "reference": reference, "prediction": prediction,
                    "scores": scoring.score_clip(reference, prediction), "errors": errors, "error_labels": analysis.summarize(errors),
                    "reference_words_by_language": {lang: sum(language(word) == lang for word in reference_words) for lang in ("english", "hindi", "other")},
                    "english_words_written_in": written,
                    "english_reference_words_in": {script: sum(language(word) == "english" and analysis.script_of(word) == script for word in reference_words) for script in ("latin", "devanagari")},
                }
            )
        assert len(clips) == len(references), f"{name}: {len(clips)} predictions for {len(references)} clips"

        by_status = scoring.scores_by_status(clips)["by_status"]
        system = {"file": path.name, "settings": data["settings"], "by_status": {}}
        for status, corpus in by_status.items():
            group = [clip for clip in clips if clip["verification_status"] == status]
            labels: dict[str, int] = {}
            wrong_by_language = {"english": 0, "hindi": 0, "other": 0}
            words_by_language = {"english": 0, "hindi": 0, "other": 0}
            for clip in group:
                for label, count in clip["error_labels"].items():
                    labels[label] = labels.get(label, 0) + count
                for lang, count in clip["reference_words_by_language"].items():
                    words_by_language[lang] += count
                for error in clip["errors"]:
                    if error["label"] in ("different_word", "deletion", "number_format", "third_script"):
                        wrong_by_language[language(error["reference"])] += 1
            written = {key: sum(clip["english_words_written_in"][key] for clip in group) for key in ("latin", "devanagari", "other", "missing")}
            reference_scripts = {key: sum(clip["english_reference_words_in"][key] for clip in group) for key in ("latin", "devanagari")}
            words = corpus["normalized"]["wer"]["reference_length"]
            remaining = corpus["normalized"]["wer"]["errors"] - sum(labels.get(label, 0) for label in FORGIVEN)
            system["by_status"][status] = {
                **corpus,
                "error_labels": labels,
                "wer_without_script_and_spelling": {"errors": remaining, "reference_length": words, "rate": remaining / words},
                "wrong_or_missing_reference_words": {lang: {"errors": wrong_by_language[lang], "words": words_by_language[lang]} for lang in ("english", "hindi")},
                "english_words_written_in": written,
                "english_reference_words_in": reference_scripts,
            }
        summary["systems"][name] = system
        stem = path.name.removeprefix("predictions_").removesuffix(".raw.json")
        (OUT / f"errors_{stem}.json").write_text(json.dumps({"system": name, "settings": data["settings"], "clips": clips}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    summary["same_disagreement_from_more_than_one_system"] = [
        {"clip_id": clip_id, "reference": ref, "hypothesis": hyp, "systems": systems} for (clip_id, ref, hyp), systems in sorted(disagreements.items()) if len(systems) > 1
    ]
    (OUT / "scores.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    for status in ("verified", "machine_checked"):
        print(f"\n== {status}")
        print(f"{'system':52s} {'clips':5s} {'words':5s} {'raw WER':8s} {'norm WER':9s} {'raw CER':8s} {'norm CER':9s} {'S/D/I (norm)':13s} {'no-script WER':13s} labels")
        for name, system in summary["systems"].items():
            group = system["by_status"].get(status)
            if not group:
                continue
            wer = group["normalized"]["wer"]
            rest = group["wer_without_script_and_spelling"]
            print(
                f"{name[:50]:52s} {group['clips']:<5d} {wer['reference_length']:<5d} {percent(group['raw']['wer']):8s} {percent(wer):9s} {percent(group['raw']['cer']):8s} "
                f"{percent(group['normalized']['cer']):9s} {wer['substitutions']}/{wer['deletions']}/{wer['insertions']:<9d} {100 * rest['rate']:5.1f}%        {group['error_labels']}"
            )
    print("\nSame disagreement with the reference from more than one system:")
    for item in summary["same_disagreement_from_more_than_one_system"]:
        print("  ", item["clip_id"], item["reference"], "->", item["hypothesis"], "|", len(item["systems"]), "systems")


if __name__ == "__main__":
    main()
