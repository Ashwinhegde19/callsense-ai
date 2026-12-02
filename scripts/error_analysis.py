"""Sort word errors in Hindi-English transcripts by cause.

WER counts "tab" against "टैब" as an error although the same word was heard. This
module labels each word error so that script and spelling differences can be told
apart from words that were actually recognised wrongly.

The labels are a diagnosis, not a score. Whether two spellings are "the same word" is
decided by a rough sound comparison that can be wrong in both directions, so every
labelled error should stay open to inspection. Standard library only.
"""

import importlib.util
import re
from difflib import SequenceMatcher
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location("text_scoring", Path(__file__).resolve().parent / "text_scoring.py")
assert _SPEC is not None and _SPEC.loader is not None
text_scoring = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(text_scoring)

# Consonants are reduced to coarse sound classes. Sounds that Hindi and English spelling
# do not map onto each other reliably share a class: t and d, and g, j and z.
_DEVANAGARI_SOUNDS = {
    "क": "k", "ख": "k", "ग": "j", "घ": "j", "ङ": "n", "च": "c", "छ": "c", "ज": "j", "झ": "j", "ञ": "n",
    "ट": "t", "ठ": "t", "ड": "t", "ढ": "t", "ण": "n", "त": "t", "थ": "t", "द": "t", "ध": "t", "न": "n",
    "प": "p", "फ": "f", "ब": "b", "भ": "b", "म": "m", "र": "r", "ल": "l", "व": "v", "श": "s", "ष": "s", "स": "s",
    "ं": "n",  # anusvara
}  # vowels, vowel signs, य, ह and other marks carry no class and are dropped
_LATIN_REWRITES = (
    (r"^x", "j"), ("tion", "sn"), ("gh", ""), ("ck", "k"), ("ch", "c"), ("sh", "s"), ("ph", "f"), ("th", "t"), ("qu", "kv"),
    ("x", "ks"), ("q", "k"), (r"c(?=[eiy])", "s"), ("c", "k"), (r"(?<=[aeiou])w", ""), ("w", "v"), ("[gz]", "j"), ("d", "t"), ("m(?=[pb])", "n"),
)
_DEVANAGARI_SPELLING = (("यें", "एं"), ("ये", "ए"), ("यी", "ई"))  # जायेगा and जाएगा, बायें and बाएं


def script_of(word: str) -> str:
    """Say which script a word is written in: latin, devanagari, arabic, number, mixed or other."""
    if re.search("[\u0600-\u06ff\u0750-\u077f]", word):
        return "arabic"  # Urdu is written in this script
    has_latin = bool(re.search("[A-Za-z]", word))
    has_devanagari = bool(re.search("[ऀ-ॣ॰-ॿ]", word))
    if has_latin and has_devanagari:
        return "mixed"
    if has_latin:
        return "latin"
    if has_devanagari:
        return "devanagari"
    if re.search(r"\d", word):
        return "number"
    return "other"


def sound_key(word: str) -> str:
    """Reduce a word to a rough consonant skeleton that is comparable across scripts."""
    word = text_scoring.normalize_text(word).replace(" ", "")
    if script_of(word) == "devanagari":
        word = re.sub("म(?=्?[पब])", "ं", word)
        key = "".join(_DEVANAGARI_SOUNDS.get(character, "") for character in word)
    else:
        for pattern, replacement in _LATIN_REWRITES:
            word = re.sub(pattern, replacement, word)
        key = re.sub("[^bcfjklmnprstv]", "", word)
    return re.sub(r"(.)\1+", r"\1", key)


def same_word_other_script(first: str, second: str) -> bool:
    """True when one word is Latin, the other Devanagari, and they sound alike."""
    if {script_of(first), script_of(second)} != {"latin", "devanagari"}:
        return False
    one, two = sound_key(first), sound_key(second)
    if not one or not two:
        return False
    if one == two:
        return True
    if one + "s" == two or two + "s" == one:
        return False  # a plural against a singular is a real difference
    return min(len(one), len(two)) >= 3 and SequenceMatcher(None, one, two).ratio() >= 0.8


def spelling_variant(first: str, second: str) -> bool:
    """True for two spellings of one word in the same script.

    Devanagari: only the ये and ए family, as in जायेगा and जाएगा. Latin: the same
    consonant letters in the same order and nearly the same letters overall, as in
    dialog and dialogue. A plural, or any change of consonant, is a different word.
    """
    first, second = text_scoring.normalize_text(first), text_scoring.normalize_text(second)
    scripts = {script_of(first), script_of(second)}
    if first == second or len(scripts) != 1:
        return False
    if scripts == {"devanagari"}:
        for written, standard in _DEVANAGARI_SPELLING:
            first, second = first.replace(written, standard), second.replace(written, standard)
        return first == second
    if scripts == {"latin"}:
        consonants = [re.sub("[aeiou]", "", word) for word in (first, second)]
        return consonants[0] == consonants[1] != "" and SequenceMatcher(None, first, second).ratio() >= 0.8
    return False


def _clearly_alike(first: str, second: str) -> bool:
    """Like the two checks above, but without the looser sound comparison."""
    if text_scoring.normalize_text(first) == text_scoring.normalize_text(second) or spelling_variant(first, second):
        return True
    return {script_of(first), script_of(second)} == {"latin", "devanagari"} and sound_key(first) == sound_key(second) != ""


def classify_errors(reference: str, hypothesis: str) -> list[dict]:
    """Label every word error between a reference and a transcript, after normalization.

    Labels:
    - script: the same word written in the other script ("tab" and "टैब").
    - spelling: an accepted spelling variant in the same script.
    - word_boundary: one word written as two, or two as one ("rgroup" and "r group").
    - number_format: a number in digits on one side and not on the other.
    - third_script: the transcript word is in Arabic script, as when Hindi speech is
      written as Urdu. It is not checked against the reference word, and it stays an error.
    - different_word: a substitution that is none of the above.
    - deletion, insertion: a word missing from, or added to, the transcript.
    """
    steps = text_scoring.align(text_scoring.words(reference, True), text_scoring.words(hypothesis, True))
    errors = [{"kind": kind, "reference": ref, "hypothesis": hyp, "label": kind} for kind, ref, hyp in steps if kind != "hit"]
    positions = [index for index, (kind, _, _) in enumerate(steps) if kind != "hit"]
    for error in errors:
        if error["kind"] != "substitution":
            continue
        ref, hyp = error["reference"], error["hypothesis"]
        if script_of(hyp) == "arabic":
            error["label"] = "third_script"
        elif same_word_other_script(ref, hyp):
            error["label"] = "script"
        elif spelling_variant(ref, hyp):
            error["label"] = "spelling"
        elif (script_of(ref) == "number") != (script_of(hyp) == "number"):
            error["label"] = "number_format"
        else:
            error["label"] = "different_word"
    # One word against two: a substitution next to an insertion or a deletion.
    for a, b in zip(range(len(errors)), range(1, len(errors))):
        first, second = errors[a], errors[b]
        if positions[b] != positions[a] + 1 or "word_boundary" in (first["label"], second["label"]):
            continue
        substitution = first if first["kind"] == "substitution" else second
        if substitution["kind"] == "substitution" and _clearly_alike(substitution["reference"], substitution["hypothesis"]):
            continue  # the substitution is explained without its neighbour
        kinds = (first["kind"], second["kind"])
        if "substitution" in kinds and "insertion" in kinds:
            ref = first["reference"] or second["reference"]
            joined = first["hypothesis"] + second["hypothesis"]
        elif "substitution" in kinds and "deletion" in kinds:
            ref = first["reference"] + second["reference"]
            joined = first["hypothesis"] or second["hypothesis"]
        else:
            continue
        if _clearly_alike(ref, joined):
            first["label"] = second["label"] = "word_boundary"
    return errors


def summarize(errors: list[dict]) -> dict[str, int]:
    """Count errors under each label."""
    counts: dict[str, int] = {}
    for error in errors:
        counts[error["label"]] = counts.get(error["label"], 0) + 1
    return counts
