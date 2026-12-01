"""Score the saved predictions for the real speech development clips.

Reads every predictions_*.raw.json in the chosen clip set's output folder and the
reference transcripts from manifests/dev_eval.csv. Set 1 is clips 0005 to 0020 in
outputs/real_speech_benchmark1/; set 2 is clips 0021 to 0033 in
outputs/real_speech_benchmark2/. Reference transcripts are only read. Nothing
in the manifest is changed.

For each system it writes errors_<system>.json with every clip's scores and labelled
word errors, and one scores.json with corpus results. Human-verified and
machine-checked clips are always reported separately. Standard library only.

Standard scores and diagnostics are kept apart. In scores.json each group has a
"standard" part, the WER and CER of scripts/text_scoring.py, and a "diagnostics" part,
everything that depends on the error labels of scripts/error_analysis.py.

Rows of the set that are not scored (unverified or rejected) are listed in scores.json.

Usage, from the repository root: real_speech_score.py [--set N]      set 1 is the default
"""

import csv
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path.cwd()
CLIP_SETS = {"1": ("real_speech_benchmark1", 5, 20), "2": ("real_speech_benchmark2", 21, 33)}  # folder, first and last clip number
SPEC = importlib.util.spec_from_file_location("error_analysis", ROOT / "scripts" / "error_analysis.py")
analysis = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(analysis)
scoring = analysis.text_scoring

# English words that the MUCS references write in Devanagari. Hand-listed from the
# reference transcripts of both clip sets by the project, so that errors can be split by
# spoken language. The second line was added for set 2.
ENGLISH_IN_DEVANAGARI = {
    "आइकन", "इनबॉक्स", "क्लिक", "टैब", "डायलॉग", "बॉक्स", "पैन", "लेआउट", "पैनल",
    "पेज", "सेव", "स्टाइल", "प्रिव्यू",
}
FORGIVEN = ("script", "spelling", "word_boundary")  # not recognition errors


def language(word: str) -> str:
    if analysis.script_of(word) == "latin" or word in ENGLISH_IN_DEVANAGARI:
        return "english"
    return "hindi" if analysis.script_of(word) == "devanagari" else "other"


def percent(measure: dict) -> str:
    return "n/a" if measure["rate"] is None else f"{100 * measure['rate']:.1f}%"


def main() -> None:
    clip_set = sys.argv[2] if len(sys.argv) == 3 and sys.argv[1] == "--set" else "1"
    if clip_set not in CLIP_SETS or len(sys.argv) not in (1, 3):
        raise SystemExit(__doc__)
    folder, first, last = CLIP_SETS[clip_set]
    OUT = ROOT / "outputs" / folder
    rows = csv.DictReader((ROOT / "manifests" / "dev_eval.csv").open(encoding="utf-8", newline=""))
    in_set = [row for row in rows if row["source_dataset"] == "mucs-slr104" and first <= int(row["clip_id"].rsplit("-", 1)[1]) <= last]
    references = {row["clip_id"]: row for row in in_set if row["verification_status"] in scoring.SCORED_STATUSES}
    not_scored = [{"clip_id": row["clip_id"], "verification_status": row["verification_status"]} for row in in_set if row["clip_id"] not in references]
    summary = {
        "note": "Preliminary development results. Human-verified and machine-checked clips are reported separately. "
        "'standard' holds WER and CER; 'diagnostics' depends on rough error labels and is not a score.",
        "clip_set": clip_set, "normalization_version": scoring.NORMALIZATION_VERSION, "not_scored": not_scored, "systems": {},
    }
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
            remaining = corpus["normalized"]["wer"]["errors"] - sum(labels.get(label, 0) for label in FORGIVEN)  # diagnostic only
            system["by_status"][status] = {
                "standard": corpus,
                "diagnostics": {
                    "error_labels": labels,
                    "wer_without_script_and_spelling": {"errors": remaining, "reference_length": words, "rate": remaining / words},
                    "wrong_or_missing_reference_words": {lang: {"errors": wrong_by_language[lang], "words": words_by_language[lang]} for lang in ("english", "hindi")},
                    "english_words_written_in": written,
                    "english_reference_words_in": reference_scripts,
                },
            }
        summary["systems"][name] = system
        stem = path.name.removeprefix("predictions_").removesuffix(".raw.json")
        (OUT / f"errors_{stem}.json").write_text(json.dumps({"system": name, "settings": data["settings"], "clips": clips}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    summary["same_disagreement_from_more_than_one_system"] = [
        {"clip_id": clip_id, "reference": ref, "hypothesis": hyp, "systems": systems} for (clip_id, ref, hyp), systems in sorted(disagreements.items()) if len(systems) > 1
    ]
    (OUT / "scores.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    for status in ("verified", "machine_checked"):
        groups = [(name, system["by_status"][status]) for name, system in summary["systems"].items() if status in system["by_status"]]
        print(f"\n== {status}: standard scores")
        print(f"{'system':52s} {'clips':5s} {'words':5s} {'raw WER':8s} {'norm WER':9s} {'raw CER':8s} {'norm CER':9s} S/D/I (norm)")
        for name, group in groups:
            standard = group["standard"]
            wer = standard["normalized"]["wer"]
            print(
                f"{name[:50]:52s} {standard['clips']:<5d} {wer['reference_length']:<5d} {percent(standard['raw']['wer']):8s} {percent(wer):9s} {percent(standard['raw']['cer']):8s} "
                f"{percent(standard['normalized']['cer']):9s} {wer['substitutions']}/{wer['deletions']}/{wer['insertions']}"
            )
        print(f"\n== {status}: diagnostics (rough error labels, not a score)")
        print(f"{'system':52s} {'words left after script, spelling, spacing':42s} labels")
        for name, group in groups:
            rest = group["diagnostics"]["wer_without_script_and_spelling"]
            print(f"{name[:50]:52s} {rest['errors']:>3d} of {rest['reference_length']:<4d} ({100 * rest['rate']:4.1f}%){'':22s} {group['diagnostics']['error_labels']}")
    print("\nIn the set but not scored:", [(row["clip_id"], row["verification_status"]) for row in not_scored])
    print("\nSame disagreement with the reference from more than one system:")
    for item in summary["same_disagreement_from_more_than_one_system"]:
        print("  ", item["clip_id"], item["reference"], "->", item["hypothesis"], "|", len(item["systems"]), "systems")


if __name__ == "__main__":
    main()
