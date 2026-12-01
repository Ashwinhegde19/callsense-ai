"""Tests for word error rate and character error rate scoring."""

import importlib.util
import random
import unittest
from pathlib import Path

try:
    import jiwer
except ImportError:  # the reference implementation is optional
    jiwer = None


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "text_scoring.py"
SPEC = importlib.util.spec_from_file_location("text_scoring", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
scoring = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(scoring)


def counts(measure: dict) -> tuple[int, int, int]:
    return measure["substitutions"], measure["deletions"], measure["insertions"]


class NormalizeTextTests(unittest.TestCase):
    def test_case_and_punctuation(self) -> None:
        self.assertEqual(scoring.normalize_text("Message Threads icon पर Click करें।"), "message threads icon पर click करें")
        self.assertEqual(scoring.normalize_text("Sorry, what?!  (ठीक है)"), "sorry what ठीक है")

    def test_apostrophe_and_hyphen(self) -> None:
        self.assertEqual(scoring.normalize_text("Don't save"), "dont save")
        self.assertEqual(scoring.normalize_text("आस-पास"), "आस पास")

    def test_hindi_characters_are_preserved(self) -> None:
        # Vowel signs, virama, anusvara and visarga must survive normalization.
        for text in ["किताब कुर्सी", "दुःख क्रम संख्या", "प्रस्तुति में स्वागत है", "कृपया ऑफिस खोलें"]:
            self.assertEqual(scoring.normalize_text(text), text)

    def test_hindi_spelling_variants(self) -> None:
        self.assertEqual(scoring.normalize_text("हज़ार"), scoring.normalize_text("हजार"))
        self.assertEqual(scoring.normalize_text("बाएँ"), scoring.normalize_text("बाएं"))
        self.assertEqual(scoring.normalize_text("क़लम"), "कलम")  # precomposed nukta letter
        self.assertNotEqual(scoring.normalize_text("सात"), scoring.normalize_text("साठ"))

    def test_number_formatting_is_removed(self) -> None:
        self.assertEqual(scoring.normalize_text("2,550"), "2550")
        self.assertEqual(scoring.normalize_text("1,25,000 रुपये"), "125000 रुपये")
        self.assertEqual(scoring.normalize_text("२,५५० रुपये"), "2550 रुपये")

    def test_numerical_differences_are_kept(self) -> None:
        self.assertNotEqual(scoring.normalize_text("2,550"), scoring.normalize_text("2,450"))
        self.assertEqual(scoring.normalize_text("2.5 lakh"), "2.5 lakh")
        self.assertNotEqual(scoring.normalize_text("2.5 lakh"), scoring.normalize_text("25 lakh"))
        self.assertEqual(scoring.normalize_text("fee 99.50 है."), "fee 99.50 है")
        self.assertNotEqual(scoring.normalize_text("15"), scoring.normalize_text("50"))

    def test_symbols_are_kept(self) -> None:
        self.assertEqual(scoring.normalize_text("₹3,000 और 18% GST"), "₹3000 और 18% gst")

    def test_whitespace_and_zero_width_characters(self) -> None:
        self.assertEqual(scoring.normalize_text("  दो \t हज़ार\n"), "दो हजार")
        self.assertEqual(scoring.normalize_text("क्‍ष"), "क्ष")

    def test_raw_text_is_not_changed(self) -> None:
        self.assertEqual(scoring.words("Click, करें।  हज़ार"), ["Click,", "करें।", "हज़ार"])
        self.assertEqual(scoring.characters("दो  हज़ार"), list("दो हज़ार"))


class CountErrorsTests(unittest.TestCase):
    def test_identical(self) -> None:
        measure = scoring.count_errors("a b c".split(), "a b c".split())
        self.assertEqual((measure["hits"], measure["errors"], measure["rate"]), (3, 0, 0.0))

    def test_each_kind_of_error(self) -> None:
        self.assertEqual(counts(scoring.count_errors("a b c".split(), "a x c".split())), (1, 0, 0))
        self.assertEqual(counts(scoring.count_errors("a b c".split(), "a c".split())), (0, 1, 0))
        self.assertEqual(counts(scoring.count_errors("a b c".split(), "a b x c".split())), (0, 0, 1))

    def test_counts_are_consistent(self) -> None:
        measure = scoring.count_errors("a b c d e".split(), "a x c e f g".split())
        self.assertEqual(measure["hits"] + measure["substitutions"] + measure["deletions"], measure["reference_length"])
        self.assertEqual(measure["hits"] + measure["substitutions"] + measure["insertions"], measure["hypothesis_length"])
        self.assertEqual(measure["errors"], sum(counts(measure)))

    def test_ties_keep_the_most_matches(self) -> None:
        measure = scoring.count_errors("a b".split(), "b a".split())
        self.assertEqual((measure["hits"], *counts(measure)), (1, 0, 1, 1))


class ScoreClipTests(unittest.TestCase):
    def test_english(self) -> None:
        score = scoring.score_clip("the cat sat on the mat", "the cat sit on mat")
        wer = score["raw"]["wer"]
        self.assertEqual(counts(wer), (1, 1, 0))
        self.assertEqual(wer["reference_length"], 6)
        self.assertAlmostEqual(wer["rate"], 2 / 6)
        self.assertEqual(score["normalized"]["wer"], wer)

    def test_hindi(self) -> None:
        reference = "दो हज़ार पाँच सौ रुपये"
        self.assertEqual(counts(scoring.score_clip(reference, "दो हज़ार पाँच सो रुपये")["raw"]["wer"]), (1, 0, 0))
        self.assertEqual(counts(scoring.score_clip(reference, "दो हज़ार सौ रुपये")["raw"]["wer"]), (0, 1, 0))
        self.assertEqual(counts(scoring.score_clip(reference, "दो हज़ार पाँच सौ पचास रुपये")["raw"]["wer"]), (0, 0, 1))
        self.assertAlmostEqual(scoring.score_clip(reference, "दो हज़ार सौ रुपये")["raw"]["wer"]["rate"], 1 / 5)

    def test_hindi_characters(self) -> None:
        score = scoring.score_clip("दो हज़ार", "दो हजार")
        cer = score["raw"]["cer"]
        self.assertEqual(cer["reference_length"], 8)  # द ो space ह ज nukta ा र
        self.assertEqual(counts(cer), (0, 1, 0))
        self.assertAlmostEqual(cer["rate"], 1 / 8)
        self.assertEqual(score["normalized"]["cer"]["errors"], 0)
        # A wrong vowel sign is one character error, not a whole-syllable error.
        self.assertEqual(counts(scoring.score_clip("किताब", "कीताब")["raw"]["cer"]), (1, 0, 0))

    def test_mixed_language_raw_and_normalized(self) -> None:
        reference = "आप normal टैब पर click करें"
        hypothesis = "आप Normal tab पर क्लिक करें।"
        score = scoring.score_clip(reference, hypothesis)
        self.assertEqual(counts(score["raw"]["wer"]), (4, 0, 0))
        self.assertAlmostEqual(score["raw"]["wer"]["rate"], 4 / 6)
        # Case and punctuation are forgiven. A word in the other script is still an error.
        self.assertEqual(counts(score["normalized"]["wer"]), (2, 0, 0))
        self.assertAlmostEqual(score["normalized"]["wer"]["rate"], 2 / 6)

    def test_numbers(self) -> None:
        self.assertEqual(scoring.score_clip("refund 2,550 रुपये", "refund 2550 रुपये")["raw"]["wer"]["errors"], 1)
        self.assertEqual(scoring.score_clip("refund 2,550 रुपये", "refund 2550 रुपये")["normalized"]["wer"]["errors"], 0)
        self.assertEqual(scoring.score_clip("refund 2,550 रुपये", "refund 2,450 रुपये")["normalized"]["wer"]["errors"], 1)
        self.assertEqual(scoring.score_clip("refund 2,550 रुपये", "refund 2,450 रुपये")["normalized"]["cer"]["errors"], 1)
        self.assertEqual(scoring.score_clip("2.5 lakh", "25 lakh")["normalized"]["wer"]["errors"], 1)

    def test_empty_prediction(self) -> None:
        for mode in ("raw", "normalized"):
            score = scoring.score_clip("दो हज़ार रुपये", "")[mode]
            self.assertEqual(counts(score["wer"]), (0, 3, 0))
            self.assertEqual(score["wer"]["rate"], 1.0)
            self.assertEqual(score["cer"]["rate"], 1.0)
            self.assertEqual(score["cer"]["hypothesis_length"], 0)
        self.assertEqual(scoring.score_clip("hello there", "   ")["raw"]["wer"]["rate"], 1.0)
        self.assertEqual(scoring.score_clip("hello there", "...")["normalized"]["wer"]["rate"], 1.0)

    def test_wer_above_one_hundred_percent(self) -> None:
        wer = scoring.score_clip("हाँ", "हाँ जी बिल्कुल ठीक है")["raw"]["wer"]
        self.assertEqual(counts(wer), (0, 0, 4))
        self.assertEqual(wer["rate"], 4.0)
        wer = scoring.score_clip("yes", "no way at all")["raw"]["wer"]
        self.assertEqual(counts(wer), (1, 0, 3))
        self.assertEqual(wer["rate"], 4.0)
        self.assertGreater(scoring.score_clip("हाँ", "हाँ जी बिल्कुल ठीक है")["raw"]["cer"]["rate"], 1.0)

    def test_empty_reference_has_no_rate(self) -> None:
        wer = scoring.score_clip("", "कुछ शब्द")["raw"]["wer"]
        self.assertEqual(counts(wer), (0, 0, 2))
        self.assertIsNone(wer["rate"])
        self.assertIsNone(scoring.score_clip("", "")["raw"]["wer"]["rate"])


class CorpusTests(unittest.TestCase):
    def test_corpus_rate_adds_counts(self) -> None:
        long_clip = scoring.score_clip("a b c d e f g h i j", "a b c d e f g h i x")  # 1 error in 10 words
        short_clip = scoring.score_clip("k l", "m n")  # 2 errors in 2 words
        corpus = scoring.corpus_scores([long_clip, short_clip])
        wer = corpus["raw"]["wer"]
        self.assertEqual(corpus["clips"], 2)
        self.assertEqual((wer["reference_length"], wer["errors"], wer["substitutions"]), (12, 3, 3))
        self.assertAlmostEqual(wer["rate"], 3 / 12)  # not the mean of 0.1 and 1.0
        self.assertEqual(corpus["raw"]["cer"]["reference_length"], 19 + 3)

    def test_corpus_counts_clip_with_empty_reference(self) -> None:
        corpus = scoring.corpus_scores([scoring.score_clip("a b", "a b"), scoring.score_clip("", "c")])
        self.assertEqual(corpus["raw"]["wer"]["insertions"], 1)
        self.assertAlmostEqual(corpus["raw"]["wer"]["rate"], 1 / 2)

    def test_empty_corpus(self) -> None:
        corpus = scoring.corpus_scores([])
        self.assertEqual(corpus["clips"], 0)
        self.assertIsNone(corpus["raw"]["wer"]["rate"])

    def test_statuses_are_reported_separately(self) -> None:
        clips = [
            {"verification_status": "verified", "scores": scoring.score_clip("a b", "a b")},
            {"verification_status": "verified", "scores": scoring.score_clip("c d", "c x")},
            {"verification_status": "machine_checked", "scores": scoring.score_clip("e f", "x y")},
            {"verification_status": "unverified", "scores": scoring.score_clip("g", "g")},
            {"verification_status": "rejected", "scores": scoring.score_clip("h", "h")},
        ]
        result = scoring.scores_by_status(clips)
        self.assertEqual(list(result["by_status"]), ["verified", "machine_checked"])
        self.assertEqual(result["by_status"]["verified"]["clips"], 2)
        self.assertAlmostEqual(result["by_status"]["verified"]["raw"]["wer"]["rate"], 1 / 4)
        self.assertEqual(result["by_status"]["machine_checked"]["clips"], 1)
        self.assertEqual(result["by_status"]["machine_checked"]["raw"]["wer"]["rate"], 1.0)
        self.assertEqual(result["not_scored"], {"unverified": 1, "rejected": 1})


FIXED_PAIRS = [
    ("the cat sat on the mat", "the cat sit on mat"),
    ("दो हज़ार पाँच सौ रुपये", "दो हजार पांच सो रुपये है"),
    ("आप normal टैब पर click करें", "आप Normal tab पर क्लिक करें।"),
    ("refund 2,550 रुपये है, sorry, 2,450 रुपये है", "refund 2550 रुपये है sorry 2450 रुपये"),
    ("हाँ", "हाँ जी बिल्कुल ठीक है"),
    ("a b", "b a"),
    ("save message डायलॉग बॉक्स प्रदर्शित होता है", ""),
]
VOCABULARY = ["दो", "हज़ार", "पाँच", "सौ", "रुपये", "करें", "में", "क्लिक", "click", "tab", "टैब", "file", "2550", "2,450", "है।", "Normal"]


@unittest.skipIf(jiwer is None, "jiwer is not installed")
class ReferenceImplementationTests(unittest.TestCase):
    """Cross-check against jiwer.

    The number of errors, the rate, and insertions minus deletions must match exactly.
    The split between substitutions and deletion-insertion pairs is compared only
    through those totals: where alignments tie, jiwer and this scorer may pick
    different ones.
    """

    def pairs(self) -> list[tuple[str, str]]:
        rng = random.Random(20261130)
        generated = []
        for _ in range(400):
            reference = " ".join(rng.choice(VOCABULARY) for _ in range(rng.randint(1, 10)))
            hypothesis = " ".join(rng.choice(VOCABULARY) for _ in range(rng.randint(0, 13)))
            generated.append((reference, hypothesis))
        return FIXED_PAIRS + generated

    def assert_same(self, mine: dict, theirs, rate: float, label: str) -> None:
        self.assertEqual(mine["errors"], theirs.substitutions + theirs.deletions + theirs.insertions, label)
        self.assertEqual(mine["insertions"] - mine["deletions"], theirs.insertions - theirs.deletions, label)
        self.assertGreaterEqual(mine["hits"], theirs.hits, label)
        self.assertAlmostEqual(mine["rate"], rate, places=12, msg=label)

    def test_per_clip_scores(self) -> None:
        for reference, hypothesis in self.pairs():
            score = scoring.score_clip(reference, hypothesis)
            for mode, normalized in (("raw", False), ("normalized", True)):
                ref_text = " ".join(scoring.words(reference, normalized))
                hyp_text = " ".join(scoring.words(hypothesis, normalized))
                if not ref_text:
                    continue  # jiwer rejects an empty reference
                word_output = jiwer.process_words(ref_text, hyp_text)
                char_output = jiwer.process_characters(ref_text, hyp_text)
                label = f"{mode}: {reference!r} / {hypothesis!r}"
                self.assert_same(score[mode]["wer"], word_output, word_output.wer, label)
                self.assert_same(score[mode]["cer"], char_output, char_output.cer, label)

    def test_corpus_scores(self) -> None:
        pairs = [(reference, hypothesis) for reference, hypothesis in self.pairs() if scoring.words(reference, True)]
        corpus = scoring.corpus_scores([scoring.score_clip(reference, hypothesis) for reference, hypothesis in pairs])
        for mode, normalized in (("raw", False), ("normalized", True)):
            references = [" ".join(scoring.words(reference, normalized)) for reference, _ in pairs]
            hypotheses = [" ".join(scoring.words(hypothesis, normalized)) for _, hypothesis in pairs]
            self.assertAlmostEqual(corpus[mode]["wer"]["rate"], jiwer.wer(references, hypotheses), places=12)
            self.assertAlmostEqual(corpus[mode]["cer"]["rate"], jiwer.cer(references, hypotheses), places=12)


class DocumentedNormalizationRulesTests(unittest.TestCase):
    """One example per rule in the normalization table of docs/evaluation_protocol.md.

    If a rule changes, change the table, this test and NORMALIZATION_VERSION together.
    """

    def test_version(self) -> None:
        self.assertEqual(scoring.NORMALIZATION_VERSION, "1")

    def test_rules_that_change_the_text(self) -> None:
        changed = {
            "N1": ("क\u093c", "क"),  # a letter and a separate nukta: composed first, then N6 applies
            "N2": ("Click", "click"),
            "N3": ("करें। आस-पास, Don't", "करें आस पास dont"),
            "N4": ("२५५०", "2550"),
            "N5": ("1,25,000", "125000"),
            "N6": ("हज़ार", "हजार"),
            "N7": ("बाएँ", "बाएं"),
            "N8": ("  दो \t हज़ार\n", "दो हजार"),
        }
        for rule, (text, expected) in changed.items():
            self.assertEqual(scoring.normalize_text(text), expected, rule)
        self.assertEqual(scoring.normalize_text("क\u093cलम"), scoring.normalize_text("\u0958लम"), "N1")

    def test_differences_that_are_kept(self) -> None:
        kept = {
            "K1": ("सात", "साठ"), "K1 vowel sign": ("में", "मैं"), "K1 anusvara": ("है", "हैं"),
            "K2": ("2.5", "25"), "K3 percent": ("18%", "18"), "K3 currency": ("₹3000", "3000"),
            "K4": ("tab", "टैब"), "K5": ("15", "पंद्रह"), "K6": ("tool bar", "toolbar"), "K7": ("जायेगा", "जाएगा"),
        }
        for rule, (first, second) in kept.items():
            self.assertNotEqual(scoring.normalize_text(first), scoring.normalize_text(second), rule)

    def test_reference_and_transcript_get_the_same_rules(self) -> None:
        score = scoring.score_clip("Refund ₹2,550 दीजिए।", "refund ₹२५५० दीजिए")
        self.assertEqual(score["normalized"]["wer"]["errors"], 0)
        self.assertEqual(score["normalized"]["cer"]["errors"], 0)
        self.assertGreater(score["raw"]["wer"]["errors"], 0)


if __name__ == "__main__":
    unittest.main()
