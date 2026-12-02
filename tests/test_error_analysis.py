"""Tests for labelling word errors by cause."""

import importlib.util
import random
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "error_analysis.py"
SPEC = importlib.util.spec_from_file_location("error_analysis", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
analysis = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(analysis)
scoring = analysis.text_scoring


def labels(reference: str, hypothesis: str) -> list[tuple[str | None, str | None, str]]:
    return [(e["reference"], e["hypothesis"], e["label"]) for e in analysis.classify_errors(reference, hypothesis)]


class AlignTests(unittest.TestCase):
    def test_steps_are_listed_in_order(self) -> None:
        steps = scoring.align("a b c d".split(), "a x c d e".split())
        self.assertEqual(steps, [("hit", "a", "a"), ("substitution", "b", "x"), ("hit", "c", "c"), ("hit", "d", "d"), ("insertion", None, "e")])
        self.assertEqual(scoring.align("a b".split(), "b".split()), [("deletion", "a", None), ("hit", "b", "b")])
        self.assertEqual(scoring.align([], []), [])

    def test_steps_agree_with_count_errors(self) -> None:
        rng = random.Random(5)
        vocabulary = ["दो", "हज़ार", "click", "करें", "tab", "टैब", "में", "file"]
        for _ in range(500):
            reference = [rng.choice(vocabulary) for _ in range(rng.randint(0, 8))]
            hypothesis = [rng.choice(vocabulary) for _ in range(rng.randint(0, 10))]
            steps = scoring.align(reference, hypothesis)
            counted = scoring.count_errors(reference, hypothesis)
            for kind, field in (("hit", "hits"), ("substitution", "substitutions"), ("deletion", "deletions"), ("insertion", "insertions")):
                self.assertEqual(sum(step[0] == kind for step in steps), counted[field], (reference, hypothesis))
            self.assertEqual([ref for _, ref, _ in steps if ref is not None], reference)
            self.assertEqual([hyp for _, _, hyp in steps if hyp is not None], hypothesis)


class ScriptTests(unittest.TestCase):
    def test_script_of(self) -> None:
        self.assertEqual(analysis.script_of("click"), "latin")
        self.assertEqual(analysis.script_of("क्लिक"), "devanagari")
        self.assertEqual(analysis.script_of("2550"), "number")
        self.assertEqual(analysis.script_of("हैंcolumns"), "mixed")
        self.assertEqual(analysis.script_of("₹"), "other")
        self.assertEqual(analysis.script_of("چھوڑنے"), "arabic")

    def test_same_word_in_the_other_script(self) -> None:
        for latin, devanagari in [
            ("click", "क्लिक"), ("tab", "टैब"), ("icon", "आइकन"), ("inbox", "इनबॉक्स"), ("dialog", "डायलॉग"), ("layout", "लेआउट"),
            ("view", "व्यू"), ("file", "फाइल"), ("window", "विंडो"), ("message", "मैसेज"), ("computer", "कंप्यूटर"), ("desktop", "डेस्कटॉप"),
            ("structure", "स्ट्रक्चर"), ("settings", "सेटिंग्स"), ("right", "राइट"), ("this", "दिस"), ("xenon", "ज़ेनॉन"), ("Calcium", "कैल्शियम"),
        ]:
            self.assertTrue(analysis.same_word_other_script(latin, devanagari), (latin, devanagari))
            self.assertTrue(analysis.same_word_other_script(devanagari, latin), (latin, devanagari))

    def test_different_words_in_different_scripts(self) -> None:
        for latin, devanagari in [("picture", "चित्र"), ("click", "करें"), ("tab", "टैब्स"), ("file", "फाइलें"), ("text", "टैब"), ("box", "बटन"), ("save", "सब"), ("view", "पर"), ("accounts", "अकाउंट")]:
            self.assertFalse(analysis.same_word_other_script(latin, devanagari), (latin, devanagari))

    def test_same_script_is_never_a_script_difference(self) -> None:
        self.assertFalse(analysis.same_word_other_script("tab", "tab"))
        self.assertFalse(analysis.same_word_other_script("tab", "tabs"))
        self.assertFalse(analysis.same_word_other_script("टैब", "टैब"))
        self.assertFalse(analysis.same_word_other_script("15", "पंद्रह"))

    def test_spelling_variants(self) -> None:
        for first, second in [("बायें", "बाएँ"), ("दायें", "दाएं"), ("जायेगा", "जाएगा"), ("dialog", "dialogue")]:
            self.assertTrue(analysis.spelling_variant(first, second), (first, second))

    def test_real_differences_are_not_spelling_variants(self) -> None:
        for first, second in [("file", "files"), ("task", "tasks"), ("an", "in"), ("sorter", "shorter"), ("की", "का"), ("में", "मैं"), ("है", "हैं"), ("सात", "साठ"), ("tab", "टैब")]:
            self.assertFalse(analysis.spelling_variant(first, second), (first, second))


class ClassifyErrorsTests(unittest.TestCase):
    def test_no_errors(self) -> None:
        self.assertEqual(labels("आप Normal tab पर click करें।", "आप normal tab पर click करें"), [])

    def test_script_and_spelling(self) -> None:
        found = labels("वह structure की तरह जोड़ा जायेगा", "वह स्ट्रक्चर की तरह जोड़ा जाएगा।")
        self.assertEqual(found, [("structure", "स्ट्रक्चर", "script"), ("जायेगा", "जाएगा", "spelling")])

    def test_different_word_deletion_and_insertion(self) -> None:
        self.assertEqual(labels("नई files खोल सकते हैं", "नई file खोल सकते हैं"), [("files", "file", "different_word")])
        self.assertEqual(labels("अब tab में आप", "tab में आप"), [("अब", None, "deletion")])
        self.assertEqual(labels("tab में आप", "tab में आप भी"), [(None, "भी", "insertion")])
        self.assertEqual(labels("picture भी डालें", "चित्र भी डालें"), [("picture", "चित्र", "different_word")])

    def test_word_boundary(self) -> None:
        self.assertEqual({label for _, _, label in labels("आसपास था", "आस पास था")}, {"word_boundary"})
        self.assertEqual({label for _, _, label in labels("slide sorter view", "slidesorter view")}, {"word_boundary"})
        self.assertEqual({label for _, _, label in labels("की तरह rgroup है", "की तरह आर ग्रुप है")}, {"word_boundary"})

    def test_number_format(self) -> None:
        self.assertEqual(labels("font size 15 रखें", "font size पंद्रह रखें"), [("15", "पंद्रह", "number_format")])
        self.assertEqual(labels("refund 2,550 रुपये", "refund 2,450 रुपये"), [("2550", "2450", "different_word")])

    def test_hindi_written_in_urdu_script(self) -> None:
        found = labels("अब कुछ spaces छोड़ने के बाद", "اب کچھ spaces چھوڑنے کے بعد")
        self.assertEqual([label for _, _, label in found], ["third_script"] * 5)
        self.assertFalse(analysis.same_word_other_script("अब", "اب"))

    def test_labels_account_for_every_normalized_error(self) -> None:
        reference = "message threads आइकन को प्रदर्शित करने के लिए इनबॉक्स के बायें कोने में क्लिक करें"
        hypothesis = "Message Threads icon को प्रदर्शित करने के लिए inbox के बाएँ कोने में click करें। ठीक"
        errors = analysis.classify_errors(reference, hypothesis)
        self.assertEqual(len(errors), scoring.score_clip(reference, hypothesis)["normalized"]["wer"]["errors"])
        self.assertEqual(analysis.summarize(errors), {"script": 3, "spelling": 1, "insertion": 1})


if __name__ == "__main__":
    unittest.main()
