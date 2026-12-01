"""Word error rate (WER) and character error rate (CER) for Hindi-English transcripts.

Every clip is scored twice:

- raw: the text exactly as written. Words are split at whitespace and nothing else changes.
- normalized: differences that are not recognition errors are removed first. See
  normalize_text for the exact rules.

For each score the substitutions, deletions and insertions are reported, not only the
rate. A corpus score adds up the counts of its clips, so long clips weigh more than
short ones. It is not the mean of the per-clip rates.

Characters are Unicode code points. A Hindi syllable such as "कि" is two characters, the
consonant and its vowel sign. No Hindi character is removed except where normalize_text
says so.

Not handled: the same English word written in two scripts ("tab" and "टैब"), and the
same number written as digits and as words ("15" and "पंद्रह"). Both count as errors in
raw and normalized scoring.
"""

import re
import unicodedata

_DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
_APOSTROPHES = "'’‘ʼ`"
_ZERO_WIDTH = re.compile("[​-‍﻿]")
_THOUSANDS_SEPARATOR = re.compile(r"(?<=\d),(?=\d)")

# The rules in normalize_text are version 1 of the project's normalization, as listed in
# docs/evaluation_protocol.md. Change this number whenever a rule changes, so that saved
# scores say which rules produced them.
NORMALIZATION_VERSION = "1"

# Rows with any other status, such as "unverified" or "rejected", are never scored.
SCORED_STATUSES = ("double_checked", "verified", "machine_checked")


def normalize_text(text: str) -> str:
    """Remove differences that are not recognition errors.

    Changed:
    - The text is put in Unicode NFC form, so one letter is always one code point sequence.
    - Latin letters are lowercased.
    - Punctuation is removed, including the danda. A hyphen becomes a space and an
      apostrophe is dropped, so "don't" reads as "dont".
    - Devanagari digits become ASCII digits, and grouping commas inside a number are
      dropped: "२,५५०" and "2,550" both read as "2550".
    - The nukta is dropped and chandrabindu becomes anusvara, so हज़ार and हजार, or
      बाएँ and बाएं, read the same.
    - Zero-width characters are dropped and runs of whitespace become one space.

    Kept:
    - Every other Hindi character, including vowel signs, anusvara, visarga and virama.
    - Every digit, and a decimal point between digits: "2.5" stays different from "25".
    - Currency and other symbols such as ₹, and the percent sign.
    """
    text = unicodedata.normalize("NFC", text).lower().translate(_DEVANAGARI_DIGITS)
    text = text.replace("़", "").replace("ँ", "ं")
    text = _ZERO_WIDTH.sub("", text)
    text = _THOUSANDS_SEPARATOR.sub("", text)
    kept = []
    for index, character in enumerate(text):
        if character == "." and 0 < index < len(text) - 1 and text[index - 1].isdigit() and text[index + 1].isdigit():
            kept.append(character)  # a decimal point
        elif character in _APOSTROPHES:
            continue
        elif character == "%":
            kept.append(character)  # Unicode files it under punctuation, but it changes what a number means
        elif unicodedata.category(character).startswith("P"):
            kept.append(" ")
        else:
            kept.append(character)
    return " ".join("".join(kept).split())


def words(text: str, normalized: bool = False) -> list[str]:
    """Split text into words at whitespace."""
    return (normalize_text(text) if normalized else text).split()


def characters(text: str, normalized: bool = False) -> list[str]:
    """Split text into characters, with one space between words."""
    return list(" ".join(words(text, normalized)))


def count_errors(reference: list[str], hypothesis: list[str]) -> dict:
    """Align two sequences with the fewest edits and count each kind of edit.

    Several alignments can have the same number of edits. The one with the most
    matching items is used, which fixes the split between substitutions, deletions
    and insertions. For example "a b" against "b a" is one deletion and one insertion
    around a match, not two substitutions.
    """
    rows, columns = len(reference), len(hypothesis)
    # Each cell holds (edits, -matches); the smallest tuple is the best alignment so far.
    previous = [(j, 0) for j in range(columns + 1)]
    for i in range(1, rows + 1):
        current = [(i, 0)]
        for j in range(1, columns + 1):
            edits, matches = previous[j - 1]
            if reference[i - 1] == hypothesis[j - 1]:
                diagonal = (edits, matches - 1)
            else:
                diagonal = (edits + 1, matches)
            deletion = (previous[j][0] + 1, previous[j][1])
            insertion = (current[j - 1][0] + 1, current[j - 1][1])
            current.append(min(diagonal, deletion, insertion))
        previous = current
    errors, hits = previous[columns][0], -previous[columns][1]
    insertions = errors - (rows - hits)
    deletions = insertions - (columns - rows)
    substitutions = rows - hits - deletions
    return _measure(rows, columns, hits, substitutions, deletions, insertions)


def align(reference: list[str], hypothesis: list[str]) -> list[tuple[str, str | None, str | None]]:
    """List the edits behind count_errors, in order.

    Each item is (kind, reference item, hypothesis item), where kind is "hit",
    "substitution", "deletion" or "insertion". The missing side of a deletion or an
    insertion is None. The alignment follows the same rule as count_errors.
    """
    rows, columns = len(reference), len(hypothesis)
    table = [[(j, 0) for j in range(columns + 1)]]
    for i in range(1, rows + 1):
        table.append([(i, 0)] + [(0, 0)] * columns)
        for j in range(1, columns + 1):
            same = reference[i - 1] == hypothesis[j - 1]
            table[i][j] = min(_diagonal(table[i - 1][j - 1], same), _step(table[i - 1][j]), _step(table[i][j - 1]))
    steps = []
    i, j = rows, columns
    while i > 0 or j > 0:
        if i > 0 and j > 0 and table[i][j] == _diagonal(table[i - 1][j - 1], reference[i - 1] == hypothesis[j - 1]):
            kind = "hit" if reference[i - 1] == hypothesis[j - 1] else "substitution"
            steps.append((kind, reference[i - 1], hypothesis[j - 1]))
            i, j = i - 1, j - 1
        elif i > 0 and table[i][j] == _step(table[i - 1][j]):
            steps.append(("deletion", reference[i - 1], None))
            i -= 1
        else:
            steps.append(("insertion", None, hypothesis[j - 1]))
            j -= 1
    return steps[::-1]


def _diagonal(cell: tuple[int, int], same: bool) -> tuple[int, int]:
    return (cell[0], cell[1] - 1) if same else (cell[0] + 1, cell[1])


def _step(cell: tuple[int, int]) -> tuple[int, int]:
    return (cell[0] + 1, cell[1])


def _measure(reference_length: int, hypothesis_length: int, hits: int, substitutions: int, deletions: int, insertions: int) -> dict:
    errors = substitutions + deletions + insertions
    return {
        "reference_length": reference_length,
        "hypothesis_length": hypothesis_length,
        "hits": hits,
        "substitutions": substitutions,
        "deletions": deletions,
        "insertions": insertions,
        "errors": errors,
        # The rate can exceed 1.0 when there are many insertions. It is undefined for an empty reference.
        "rate": errors / reference_length if reference_length else None,
    }


def score_clip(reference: str, hypothesis: str) -> dict:
    """Score one transcript against its reference, raw and normalized."""
    return {
        mode: {
            "wer": count_errors(words(reference, normalized), words(hypothesis, normalized)),
            "cer": count_errors(characters(reference, normalized), characters(hypothesis, normalized)),
        }
        for mode, normalized in (("raw", False), ("normalized", True))
    }


def corpus_scores(clip_scores: list[dict]) -> dict:
    """Add up per-clip counts into corpus-level WER and CER."""
    totals: dict = {"clips": len(clip_scores)}
    for mode in ("raw", "normalized"):
        totals[mode] = {}
        for metric in ("wer", "cer"):
            parts = [score[mode][metric] for score in clip_scores]
            totals[mode][metric] = _measure(
                *(sum(part[field] for part in parts) for field in ("reference_length", "hypothesis_length", "hits", "substitutions", "deletions", "insertions"))
            )
    return totals


def scores_by_status(clips: list[dict]) -> dict:
    """Corpus scores for each verification status, never merged.

    Each clip is a dict with "verification_status" and "scores" (from score_clip).
    Human-verified and machine-checked clips are reported under separate keys. Clips
    whose status is not scored are left out and counted under "not_scored".
    """
    groups: dict[str, list[dict]] = {}
    not_scored: dict[str, int] = {}
    for clip in clips:
        status = clip["verification_status"]
        if status in SCORED_STATUSES:
            groups.setdefault(status, []).append(clip["scores"])
        else:
            not_scored[status] = not_scored.get(status, 0) + 1
    return {
        "by_status": {status: corpus_scores(groups[status]) for status in SCORED_STATUSES if status in groups},
        "not_scored": not_scored,
    }
