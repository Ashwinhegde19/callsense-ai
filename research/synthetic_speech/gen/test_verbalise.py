"""Round trip: every form the verbaliser produces must be read back to the same value.

Run: python -m pytest test_verbalise.py   (or: python test_verbalise.py)
"""

import random

import verbalise as V
from label_check import read_span

VALUES = sorted({*range(1, 1000), *range(1000, 100_000, 50), *range(100_000, 2_000_000, 2_500),
                 *range(2_000_000, 50_000_000, 250_000), 125, 175, 1250, 12_500, 1_25_000, 1_75_000, 2_25_00_000})


def test_every_form_reads_back():
    rng = random.Random(0)
    failures = []
    for v in VALUES:
        for form in V.FORMS:
            text = V.say(v, form, rng)
            if text is not None and read_span(text, form) != [v]:
                failures.append((v, form, text, read_span(text, form)))
    assert not failures, failures[:20]


def test_ranges_read_back():
    rng = random.Random(0)
    pairs = [(1200, 1500), (2000, 3000), (100, 150), (450, 600), (100_000, 200_000), (15_000, 20_000),
             (500, 700), (1_000, 1_500), (1_500, 2_000)]
    failures = []
    for lo, hi in pairs:
        for english in (0.0, 0.5, 0.9):
            for _ in range(20):
                form, text = V.say_range(lo, hi, rng, english)
                if read_span(text, form) != [lo, hi]:
                    failures.append((lo, hi, form, text, read_span(text, form)))
    assert not failures, failures[:20]


def test_known_phrases():
    rng = random.Random(0)
    assert V.hi_sau(1200, rng) == "बारह सौ"
    assert V.hi_fraction(150, rng) == "डेढ़ सौ"
    assert V.hi_fraction(2500, rng) == "ढाई हज़ार"
    assert V.hi_fraction(125_000, rng) == "सवा लाख"
    assert V.hi_fraction(3500, rng) == "साढ़े तीन हज़ार"
    assert V.hi_fraction(175_000, rng) == "पौने दो लाख"
    assert V.hi_fraction(1250, rng) == "साढ़े बारह सौ"
    assert V.slang(200_000, rng) == "दो पेटी"
    assert V.lakh_decimal(150_000, rng) == "one point five lakh"
    assert V.en_short(15_000, rng) == "fifteen k"


if __name__ == "__main__":
    test_every_form_reads_back()
    test_ranges_read_back()
    test_known_phrases()
    print("ok")
