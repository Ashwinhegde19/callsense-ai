"""Turn a rupee value into the words people say, in one of the forms of DATASET_SPEC.md §3.

Every function returns None when the form cannot express the value (for example
"बारह सौ" style needs 1,100-9,999), so the caller can pick another form.
Hindi is written in Devanagari and English in Latin letters, matching the reference format.
"""

from __future__ import annotations

import random

HI = {
    0: "शून्य", 1: "एक", 2: "दो", 3: "तीन", 4: "चार", 5: "पाँच", 6: "छह", 7: "सात", 8: "आठ", 9: "नौ",
    10: "दस", 11: "ग्यारह", 12: "बारह", 13: "तेरह", 14: "चौदह", 15: "पंद्रह", 16: "सोलह", 17: "सत्रह",
    18: "अठारह", 19: "उन्नीस", 20: "बीस", 21: "इक्कीस", 22: "बाईस", 23: "तेईस", 24: "चौबीस",
    25: "पच्चीस", 26: "छब्बीस", 27: "सत्ताईस", 28: "अट्ठाईस", 29: "उनतीस", 30: "तीस", 31: "इकतीस",
    32: "बत्तीस", 33: "तैंतीस", 34: "चौंतीस", 35: "पैंतीस", 36: "छत्तीस", 37: "सैंतीस", 38: "अड़तीस",
    39: "उनतालीस", 40: "चालीस", 41: "इकतालीस", 42: "बयालीस", 43: "तैंतालीस", 44: "चवालीस",
    45: "पैंतालीस", 46: "छियालीस", 47: "सैंतालीस", 48: "अड़तालीस", 49: "उनचास", 50: "पचास",
    51: "इक्यावन", 52: "बावन", 53: "तिरपन", 54: "चौवन", 55: "पचपन", 56: "छप्पन", 57: "सत्तावन",
    58: "अट्ठावन", 59: "उनसठ", 60: "साठ", 61: "इकसठ", 62: "बासठ", 63: "तिरसठ", 64: "चौंसठ",
    65: "पैंसठ", 66: "छियासठ", 67: "सड़सठ", 68: "अड़सठ", 69: "उनहत्तर", 70: "सत्तर", 71: "इकहत्तर",
    72: "बहत्तर", 73: "तिहत्तर", 74: "चौहत्तर", 75: "पचहत्तर", 76: "छिहत्तर", 77: "सतहत्तर",
    78: "अठहत्तर", 79: "उनासी", 80: "अस्सी", 81: "इक्यासी", 82: "बयासी", 83: "तिरासी", 84: "चौरासी",
    85: "पचासी", 86: "छियासी", 87: "सत्तासी", 88: "अट्ठासी", 89: "नवासी", 90: "नब्बे", 91: "इक्यानवे",
    92: "बानवे", 93: "तिरानवे", 94: "चौरानवे", 95: "पंचानवे", 96: "छियानवे", 97: "सत्तानवे",
    98: "अट्ठानवे", 99: "निन्यानवे",
}
HI_MULT = [(10_000_000, "करोड़"), (100_000, "लाख"), (1_000, "हज़ार"), (100, "सौ")]
EN_ONES = "zero one two three four five six seven eight nine".split()
EN_TEENS = "ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
EN_TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
EN_MULT = [(10_000_000, "crore"), (100_000, "lakh"), (1_000, "thousand"), (100, "hundred")]
UNITS = {100: ("सौ", "hundred"), 1_000: ("हज़ार", "thousand"), 100_000: ("लाख", "lakh"),
         10_000_000: ("करोड़", "crore")}


def en_small(n: int) -> str:
    if n < 10:
        return EN_ONES[n]
    if n < 20:
        return EN_TEENS[n - 10]
    tens, ones = divmod(n, 10)
    return EN_TENS[tens] + ("" if ones == 0 else " " + EN_ONES[ones])


def _indian(n: int, small, mult, rng: random.Random, drop_one: bool) -> str:
    parts = []
    for unit, word in mult:
        q, n = divmod(n, unit)
        if q:
            # A bare "सौ" / "हज़ार" for exactly 100 / 1,000 is common; keep "एक" half the time.
            if q == 1 and drop_one and not parts and n == 0 and unit <= 1_000 and rng.random() < 0.5:
                parts.append(word)
            else:
                head = _indian(q, small, mult, rng, False) if q >= 100 else small(q)
                parts.append(f"{head} {word}")
    if n or not parts:
        parts.append(small(n))
    return " ".join(parts)


def hi_standard(v: int, rng: random.Random) -> str | None:
    if v <= 0 or v >= 10**11:
        return None
    return _indian(v, HI.__getitem__, HI_MULT, rng, True)


def en_hundreds(v: int, rng: random.Random) -> str | None:
    """"twelve hundred fifty" for 1,250."""
    h, rest = divmod(v, 100)
    if not (11 <= h <= SAU_MAX) or h % 10 == 0:
        return None
    return f"{en_small(h)} hundred" + (f" {en_small(rest)}" if rest else "")


def en_words(v: int, rng: random.Random) -> str | None:
    if v <= 0 or v >= 10**11:
        return None
    if 1_100 <= v <= 9_999 and v % 1_000 >= 100 and rng.random() < 0.35 and en_hundreds(v, rng):
        return en_hundreds(v, rng)
    return _indian(v, en_small, EN_MULT, rng, False)


SAU_MAX = 39  # "बारह सौ", "पच्चीस सौ" are common; "चौरासी सौ" for 8,400 is not.


def hi_sau(v: int, rng: random.Random) -> str | None:
    """1,200 as बारह सौ, 1,170 as ग्यारह सौ सत्तर."""
    h, rest = divmod(v, 100)
    if not (11 <= h <= SAU_MAX) or h % 10 == 0:
        return None
    return f"{HI[h]} सौ" + (f" {HI[rest]}" if rest else "")


def hi_fraction(v: int, rng: random.Random) -> str | None:
    """डेढ़ सौ, ढाई हज़ार, सवा लाख, साढ़े तीन हज़ार, पौने दो लाख."""
    for unit in (10_000_000, 100_000, 1_000, 100):
        word = UNITS[unit][0]
        q4, r = divmod(v * 4, unit)
        if r or q4 < 5:
            continue
        whole, quarter = divmod(q4, 4)
        if quarter == 0:
            continue
        if q4 == 6:
            return f"डेढ़ {word}"
        if q4 == 10:
            return f"ढाई {word}"
        # Large multiples (साढ़े छत्तीस सौ, सवा हज़ार) are not said; a smaller unit is tried next.
        cap = 19 if unit == 100 else 50
        if quarter == 2 and 3 <= whole <= cap and not (unit == 100 and 10 <= whole < 11):
            return f"साढ़े {HI[whole]} {word}"
        if quarter == 1 and (whole == 1 and unit != 1_000 or 2 <= whole <= min(cap, 20)):
            return f"सवा {'' if whole == 1 else HI[whole] + ' '}{word}"
        if quarter == 3 and 1 <= whole < min(cap, 20):
            return f"पौने {HI[whole + 1]} {word}"
    return None


def lakh_decimal(v: int, rng: random.Random) -> str | None:
    """"one point five lakh", "two point two five crore" (spoken English decimals)."""
    for unit in (10_000_000, 100_000):
        if v < unit or v % (unit // 100):
            continue
        q, r = divmod(v, unit)
        if r == 0 or q >= 100:
            continue
        digits = f"{r * 100 // unit:02d}".rstrip("0")
        return f"{en_small(q)} point {' '.join(EN_ONES[int(d)] for d in digits)} {UNITS[unit][1]}"
    return None


def slang(v: int, rng: random.Random) -> str | None:
    """पेटी = 1 lakh, खोखा = 1 crore (Mumbai slang, attested)."""
    if v % 10_000_000 == 0 and 1 <= v // 10_000_000 < 100:
        q = v // 10_000_000
        return f"{HI[q]} {'खोखा' if q == 1 else 'खोखे'}"
    if v % 100_000 == 0 and 1 <= v // 100_000 < 100:
        return f"{HI[v // 100_000]} पेटी"
    return None


def digit_pair(v: int, rng: random.Random) -> str | None:
    """[H] 3,650 as छत्तीस-पचास. Unattested; kept rare and tagged."""
    h, rest = divmod(v, 100)
    if not (11 <= h <= 99) or rest < 10 or rest % 10:
        return None
    return f"{HI[h]}-{HI[rest]}"


def en_short(v: int, rng: random.Random) -> str | None:
    """[W] "fifteen k" for 15,000."""
    if v % 1_000 or not (1 <= v // 1_000 < 100):
        return None
    return f"{en_small(v // 1_000)} k"


FORMS = {
    "hi_standard": (hi_standard, "A"),
    "hi_sau": (hi_sau, "A"),
    "hi_fraction": (hi_fraction, "A"),
    "en_words": (en_words, "W"),
    "lakh_decimal": (lakh_decimal, "W"),
    "slang": (slang, "A"),
    "digit_pair": (digit_pair, "H"),
    "en_short": (en_short, "W"),
}
# Target shares of amount mentions (DATASET_SPEC.md §3), renormalised over the forms here.
# Ranges, approximation and per-unit rates are applied on top by the generator.
TARGET = {"hi_standard": 0.36, "hi_sau": 0.15, "hi_fraction": 0.16, "en_words": 0.19,
          "lakh_decimal": 0.07, "slang": 0.03, "digit_pair": 0.02, "en_short": 0.02}
LATIN_FORMS = {"en_words", "lakh_decimal", "en_short"}
# Forms that fit few values get extra weight when they do fit, so they reach their target.
BOOST = {"hi_sau": 4.0, "hi_fraction": 5.0, "slang": 3.0, "lakh_decimal": 6.0, "digit_pair": 2.0, "en_short": 1.5}


def say(v: int, form: str, rng: random.Random) -> str | None:
    return FORMS[form][0](v, rng)


def choose_form(v: int, rng: random.Random, english: float, avoid: str | None = None,
                allowed: set[str] | None = None, exclude: set[str] = frozenset()) -> tuple[str, str]:
    """Pick a form that can express v, weighted by target share and the speaker's English level.

    english is 0..1; 0.5 leaves the targets as they are, higher favours English forms.
    """
    options = []
    for form, share in TARGET.items():
        if form == avoid or form in exclude or (allowed and form not in allowed):
            continue
        text = say(v, form, rng)
        if text is None:
            continue
        # English number words grow fast with the speaker's English level: 0.1 -> x0.04, 0.5 -> x1, 0.8 -> x2.6.
        w = share * (4 * english ** 2 if form in LATIN_FORMS else 2 * (1 - english) + 0.2)
        w *= BOOST.get(form, 1.0)
        options.append((w, form, text))
    if not options:
        return "hi_standard", hi_standard(v, rng)
    x = rng.random() * sum(w for w, _, _ in options)
    for w, form, text in options:
        x -= w
        if x <= 0:
            return form, text
    return options[-1][1], options[-1][2]


def say_range(lo: int, hi: int, rng: random.Random, english: float,
              exclude: set[str] = frozenset()) -> tuple[str, str]:
    """बारह-पंद्रह सौ, दो से तीन हज़ार, सौ-डेढ़ सौ, "two to three thousand"."""
    latin = rng.random() < english * 0.6
    for unit in (100_000, 1_000, 100):
        if lo % unit == 0 and hi % unit == 0 and 1 <= lo // unit < hi // unit < 100:
            a, b = lo // unit, hi // unit
            hw, ew = UNITS[unit]
            if latin:
                return "range_shared_unit", f"{en_small(a)} to {en_small(b)} {ew}"
            sep = rng.choice(["-", " से ", "-"])
            return "range_shared_unit", f"{HI[a]}{sep}{HI[b]} {hw}"
    for unit in (100_000, 1_000, 100):
        if lo == unit and hi * 2 == unit * 3:
            return "range_shared_unit", f"{UNITS[unit][0]}-डेढ़ {UNITS[unit][0]}"
    # Each end in its own words; shorthand forms are not used inside a range.
    # Both ends in the same language as the joining word ("से" or "to").
    no_short = {"slang", "digit_pair", "en_short"} | set(exclude)
    other_script = set(FORMS) - LATIN_FORMS if latin else LATIN_FORMS
    _, t1 = choose_form(lo, rng, english, exclude=no_short | other_script)
    _, t2 = choose_form(hi, rng, english, exclude=no_short | other_script)
    return "range_full", f"{t1} {'to' if latin else 'से'} {t2}"


def say_digits(digits: str, rng: random.Random, english: float) -> str:
    """Read digits one by one, with "double" for repeats; Hindi or English digit words."""
    latin = rng.random() < 0.3 + english * 0.6
    words, i = [], 0
    while i < len(digits):
        d = int(digits[i])
        w = EN_ONES[d] if latin else ("ज़ीरो" if d == 0 else HI[d])  # zero is "ज़ीरो" even in Hindi
        if i + 1 < len(digits) and digits[i + 1] == digits[i] and rng.random() < 0.7:
            words.append(f"double {w}")
            i += 2
        else:
            words.append(w)
            i += 1
    return " ".join(words)
