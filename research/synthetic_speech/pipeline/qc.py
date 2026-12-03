"""Quality control: score each clip against its intended transcript and decide pass or quarantine.

Uses the project scorers unchanged (scoring.py). A clip is never called human-verified here.
"machine_checked" follows docs/evaluation_protocol.md: two recognisers from different developers
must each recover every intended amount under the lenient reading, and no other check may fail.
The Fish Audio recogniser and the local Whisper model are different developers.
"""

from __future__ import annotations

import re

from . import scoring
from .config import MACHINE_STATUSES, Settings

STYLE_WORD = re.compile(r"[a-z]{5,}")
SPEAKER_TAG = re.compile(r"<\|speaker:\d+\|>")


def clean_asr(text: str | None) -> str | None:
    """Fish Transcribe 2 Pro marks speaker turns with <|speaker:N|>. The protocol removes speaker tags before scoring."""
    return None if text is None else " ".join(SPEAKER_TAG.sub(" ", text).split())


def without_numbers(text: str) -> str:
    """Drop every word the amount scorer reads as a number, on either side.

    The recognisers write amounts as digits and the references write them as words (rule K5), so
    plain CER counts a correct "14,710" against "चौदह हज़ार सात सौ दस" as many errors. Amounts
    are judged by the amount scorer instead. Used only as a quality gate, never reported as CER.
    """
    amounts, scorer = scoring.amounts(), scoring.text()
    return " ".join(w for w in scorer.words(text, True) if not amounts.extract_numbers(w))


def _asr_metrics(reference_text: str, expected: list, hypothesis: str | None) -> dict | None:
    if hypothesis is None:
        return None
    amounts, text = scoring.amounts(), scoring.text()
    strict = amounts.score_transcript(expected, hypothesis)
    lenient = amounts.score_transcript(expected, hypothesis, lenient=True)
    clip = text.score_clip(reference_text, hypothesis) if hypothesis.strip() else None
    no_numbers = text.count_errors(list(without_numbers(reference_text).replace(" ", "")), list(without_numbers(hypothesis).replace(" ", ""))) \
        if hypothesis.strip() else None
    errors = scoring.errors()
    labels = errors.summarize(errors.classify_errors(reference_text, hypothesis)) if hypothesis.strip() else {}
    return {
        "text": hypothesis,
        "amounts_strict": {k: strict[k] for k in ("found", "matched_count", "reference_count", "extra_numbers")},
        "amounts_lenient": {k: lenient[k] for k in ("found", "matched_count", "reference_count", "extra_numbers")},
        "all_amounts_strict": strict["matched_count"] == strict["reference_count"],
        "all_amounts_lenient": lenient["matched_count"] == lenient["reference_count"],
        "wer_normalized": clip["normalized"]["wer"]["rate"] if clip else None,
        "cer_normalized": clip["normalized"]["cer"]["rate"] if clip else None,
        "wer_raw": clip["raw"]["wer"]["rate"] if clip else None,
        "cer_raw": clip["raw"]["cer"]["rate"] if clip else None,
        "cer_without_numbers_diagnostic": no_numbers["rate"] if no_numbers else None,
        "error_labels_diagnostic": labels,
        "arabic_script_words": sum(errors.script_of(w) == "arabic" for w in hypothesis.split()),
        "words": len(text.words(hypothesis, True)),
    }


def evaluate(sample: dict, settings: Settings, audio_stats: dict | None = None) -> tuple[dict, list[str], str]:
    """Return (metrics, quarantine reasons, verification status) for a sample that has both transcripts."""
    expected = scoring.expected_values(sample["expected_amounts"])
    reference = sample["transcript"]
    fish_text = clean_asr(sample.get("asr_text"))
    fish = _asr_metrics(reference, expected, fish_text)
    local = _asr_metrics(reference, expected, sample.get("local_asr_text"))
    reference_words = max(1, len(scoring.text().words(reference, True)))
    duration = sample.get("duration_seconds") or 0.0
    metrics = {
        "expected_amounts": expected, "reference_words": reference_words, "duration_seconds": duration,
        "seconds_per_word": round(duration / reference_words, 3), "fish_asr": fish, "local_asr": local,
        "audio": audio_stats or {},
    }
    reasons: list[str] = []

    if fish is None or not (fish_text or "").strip():
        reasons.append("fish_asr_empty")
    else:
        if not fish["all_amounts_lenient"]:
            reasons.append("fish_asr_amount_mismatch")
        # Words, not amounts: the audio passes when either recogniser writes the non-number words closely.
        # Either, because each has a script habit (Fish sometimes writes Hindi in Urdu script, Whisper writes
        # English words in Devanagari) that inflates CER without any fault in the audio.
        cers = [m["cer_without_numbers_diagnostic"] for m in (fish, local) if m and m["cer_without_numbers_diagnostic"] is not None]
        metrics["best_cer_without_numbers"] = min(cers) if cers else None
        if cers and min(cers) > settings.max_normalized_cer:
            reasons.append("words_not_recognised")
        ratio = fish["words"] / reference_words
        metrics["length_ratio"] = round(ratio, 3)
        if not settings.min_length_ratio <= ratio <= settings.max_length_ratio:
            reasons.append("fish_asr_length_ratio")
        spoken = set(STYLE_WORD.findall(" ".join(t["style"] for t in sample["turns"] if t.get("style")).lower()))
        leaked = sorted(w for w in spoken if w in fish_text.lower() and w not in reference.lower())
        if leaked:
            metrics["style_words_heard"] = leaked
            reasons.append("style_direction_spoken")  # a [bracket] direction was read aloud instead of followed
    if local is not None and not local["all_amounts_lenient"]:
        reasons.append("local_asr_amount_mismatch")

    per_word = metrics["seconds_per_word"]
    if duration < 0.8:
        reasons.append("audio_too_short")
    if not settings.min_seconds_per_word <= per_word <= settings.max_seconds_per_word:
        reasons.append("speech_rate_out_of_range")
    audio = audio_stats or {}
    if audio and audio["peak"] < settings.min_peak_amplitude:
        reasons.append("audio_silent")
    if audio and audio["clipped_fraction"] > 0.01:
        reasons.append("audio_clipped")

    status = "unverified"
    if not reasons and expected and fish is not None and local is not None:
        status = "machine_checked"
    elif not reasons:
        metrics["not_machine_checked_because"] = (
            "no amounts to check" if not expected else "local ASR cross-check missing" if local is None else "unknown")
    assert status in MACHINE_STATUSES
    return metrics, reasons, status
