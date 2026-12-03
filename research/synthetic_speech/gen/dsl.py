"""Small language for writing conversation templates, and the conversation builder.

A template is a Python function that receives a Conv and calls c.say(speaker, markup, **slots).

Markup inside the text:
  [a|b|c]       pick one option; an empty option makes the part optional: [जी|]
                Options containing Latin letters are favoured by speakers with more English.
  <m|f>         pick by the SPEAKER's gender: बोल <रहा|रही> हूँ
  <<m|f>>       pick by the ADDRESSEE's gender: <<भाई|बहन>>
  {slot}        a Money (spoken amount), a Num (date, OTP...), or a plain string
  {slot!}       a key amount: a correction, read-back or repeat request may happen on it
  {slot:opts}   options, comma separated: nocur (no रुपये), cur (always रुपये), noslang,
                form=<form> (force a form from verbalise.FORMS)
  {hon}         honorific for the addressee (sir, madam, जी, भैया, दीदी, आंटी, अंकल)

Labels are produced while rendering, so they always match the text.
"""

from __future__ import annotations

import random
import re
from dataclasses import dataclass, field

import verbalise as V

LATIN = re.compile(r"[A-Za-z]")


@dataclass
class Money:
    value: int | None = None
    type: str = "amount"
    role: str = "mentioned"
    unit: str = "total"
    approx: bool = False
    lo: int | None = None
    hi: int | None = None

    def __post_init__(self):
        for k in ("value", "lo", "hi"):
            v = getattr(self, k)
            if v is not None:
                assert abs(v - round(v)) < 1e-9 and v > 0, f"{k}={v} must be a positive whole rupee amount"
                setattr(self, k, int(round(v)))

    def wrong(self, rng: random.Random) -> int:
        """A plausible wrong amount for a self-correction: a nearby value or a slip of the tongue."""
        v = self.value
        mag = 10 ** max(1, len(str(v)) - 2)
        choices = [v + mag * rng.choice([1, 2, 5]), v - mag * rng.choice([1, 2, 5])]
        s = str(v)
        if len(s) >= 2 and s[0] != s[1] and s[1] != "0":
            swapped = int(s[1] + s[0] + s[2:])  # slip of the tongue, kept only if close to the real value
            if abs(swapped - v) <= 0.3 * v:
                choices.append(swapped)
        w = rng.choice([c for c in choices if c > 0 and c != v] or [v + mag])
        return w


@dataclass
class Num:
    """A number that is not money: date, time, otp, phone, percent, count, duration, account, id, pincode."""
    kind: str
    value: object
    noun: str = ""


@dataclass
class Persona:
    role: str
    gender: str          # "m" / "f"
    age: str             # young / middle / old
    area: str            # urban / rural
    region: str
    english: float       # 0..1, share of English choices
    name: str

    def as_dict(self) -> dict:
        return self.__dict__.copy()


# English level by role (low, high); age and area shift it (DATASET_SPEC.md §5).
ROLE_ENGLISH = {
    "agent": (0.45, 0.75), "customer": (0.15, 0.6), "shopkeeper": (0.05, 0.3), "driver": (0.05, 0.3),
    "landlord": (0.15, 0.5), "tenant": (0.25, 0.65), "recovery_agent": (0.2, 0.5), "scammer": (0.3, 0.6),
    "family": (0.1, 0.5), "farmer": (0.0, 0.15), "trader": (0.05, 0.3), "employer": (0.2, 0.6),
    "worker": (0.0, 0.2), "parent": (0.1, 0.5), "staff": (0.3, 0.6), "broker": (0.2, 0.5),
    "supplier": (0.05, 0.35), "delivery": (0.1, 0.4),
}
REGIONS = ["Delhi/NCR", "Mumbai", "Bihar/UP east", "Haryana", "Rajasthan/Marwari", "Hyderabad",
           "Madhya Pradesh", "Punjab", "South Indian Hindi speaker", "Kolkata"]
NAMES = {
    "m": ["Rahul", "Amit", "Suresh", "Ramesh", "Vikas", "Arjun", "Imran", "Sandeep", "Manoj", "Rohit",
          "Deepak", "Faizan", "Harpreet", "Prakash", "Ravi", "Naveen", "Sanjay", "Ajay", "Mohit", "Karthik"],
    "f": ["Priya", "Neha", "Sunita", "Pooja", "Anjali", "Kavita", "Ayesha", "Rekha", "Meena", "Divya",
          "Shweta", "Nisha", "Lakshmi", "Simran", "Geeta", "Ritu", "Swati", "Farah", "Komal", "Asha"],
}
FILLERS_START = ["हाँ", "हाँ जी", "अच्छा", "uh", "हम्म", "देखिए", "अरे", "जी", "ok"]
NO_FILLER_BEFORE = {
    "हाँ", "जी", "नहीं", "ना", "अरे", "अच्छा", "हम्म", "देखिए", "देखो", "ok", "uh", "ओह", "क्या", "हैं", "हैलो", "hello",
    "नमस्ते", "राम", "जय", "good", "thank", "thanks", "sorry", "चलो", "चलिए", "ठीक", "sir", "madam", "ma'am", "सुनिए",
    "बस", "पक्का", "हो", "ये", "yes", "correct", "right",
}
# Call-centre agents, scammers and delivery staff are not old.
ROLE_AGES = {r: ["young", "young", "middle"] for r in ("agent", "scammer", "delivery", "recovery_agent")}
REPEAT_ASK = ["क्या? कितना बोला?", "हैं? कितना?", "एक बार फिर से [बोलो|बताइए]?", "[हाँ?|हैलो?] कितना? फिर से बोलिए", "sorry, आवाज़ कट रही है, कितना बोला?", "फिर से बोलना ज़रा?",
              "[हाँ?|] सुनाई नहीं दिया, कितना?", "one minute, network [weak|खराब] है... कितना बोला आपने?"]
REPEAT_REPLY = ["[मैंने बोला|मैं बोल <रहा था|रही थी>|] {x}", "{x}, {x2}", "{x}... सुनाई दिया?"]
READBACK = ["[अच्छा,|ok,|] {x}[, सही है?|, right?|, ना?| ना?]", "मतलब {x}[, है ना?|?]",
            "{x}?", "{x}, ठीक है?"]
READBACK_YES = ["हाँ जी", "हाँ, सही", "जी हाँ, बिल्कुल", "yes", "हाँ हाँ", "correct"]
EDIT_TERMS = ["नहीं नहीं", "sorry", "मतलब", "I mean", "sorry sorry", "अरे नहीं"]
CURRENCY_HI = ["रुपये", "रुपए", "रुपये"]
CURRENCY_EN = ["rupees", "rupees"]
APPROX_HI = ["करीब", "लगभग", "तकरीबन", "करीब करीब"]
APPROX_EN = ["around", "approx"]
# Roles that speak formally: no slang (पेटी, खोखा) or digit-pair shorthand, and are addressed as sir/madam.
FORMAL_ROLES = {"agent", "staff", "recovery_agent", "scammer", "employer"}
# पेटी / खोखा are Mumbai market and property slang: only these roles use them.
SLANG_ROLES = {"broker", "trader", "supplier", "landlord"}


def make_persona(role: str, rng: random.Random, **fixed) -> Persona:
    lo, hi = ROLE_ENGLISH.get(role, (0.1, 0.5))
    age = fixed.get("age") or rng.choice(ROLE_AGES.get(role, ["young", "middle", "middle", "old"]))
    area = fixed.get("area") or rng.choice(["urban", "urban", "rural"])
    eng = rng.uniform(lo, hi) + {"young": 0.1, "middle": 0.0, "old": -0.1}[age] + (0 if area == "urban" else -0.1)
    gender = fixed.get("gender") or rng.choice("mf")
    return Persona(role=role, gender=gender, age=age, area=area,
                   region=fixed.get("region") or rng.choice(REGIONS),
                   english=round(min(0.9, max(0.0, eng)), 2), name=rng.choice(NAMES[gender]))


class Conv:
    def __init__(self, conv_id: str, scenario: str, template_id: str, roles: tuple[str, ...],
                 year: int, rng: random.Random, phenomena: dict[str, bool], persona_fixed: dict | None = None):
        self.id, self.scenario, self.template_id, self.year, self.rng = conv_id, scenario, template_id, year, rng
        persona_fixed = persona_fixed or {}
        self.speakers = {}
        for role in roles:
            p = make_persona(role, rng, **persona_fixed.get(role, {}))
            while any(p.name == q.name for q in self.speakers.values()):
                p.name = rng.choice(NAMES[p.gender])
            self.speakers[role] = p
        self.turns: list[dict] = []
        self.mentions: list[dict] = []
        self.numbers: list[dict] = []
        self.pending = dict(phenomena)          # correction / readback / repeat still to place
        self.done: list[str] = []
        self.final_amount: int | None = None

    # ---- helpers for template writers ----
    def chance(self, p: float) -> bool:
        return self.rng.random() < p

    def pick(self, items):
        return self.rng.choice(items)

    def amount(self, lo: int, hi: int, step: int = 1) -> int:
        """A random amount between lo and hi, a multiple of step."""
        return self.rng.randrange(lo // step, hi // step + 1) * step

    def money(self, value: int | None = None, type: str = "amount", role: str = "mentioned",
              unit: str = "total", approx: bool = False, lo: int | None = None, hi: int | None = None) -> Money:
        return Money(value=value, type=type, role=role, unit=unit, approx=approx, lo=lo, hi=hi)

    def final(self, m: Money) -> None:
        self.final_amount = m.value

    def other(self, speaker: str) -> str:
        return next(r for r in self.speakers if r != speaker)

    def name(self, role: str) -> str:
        return self.speakers[role].name

    # ---- rendering ----
    def _choose(self, options: list[str], persona: Persona) -> str:
        weights = []
        for o in options:
            latin = bool(LATIN.search(re.sub(r"\{[^}]*\}", "", o)))
            weights.append(0.3 + 1.4 * persona.english if latin else 0.3 + 1.4 * (1 - persona.english))
        return self.rng.choices(options, weights)[0]

    def _honorific(self, speaker: str) -> str:
        me, you = self.speakers[speaker], self.speakers[self.other(speaker)]
        if (me.role in FORMAL_ROLES or you.role in FORMAL_ROLES) and "employer" not in (me.role, you.role):
            return self.rng.choice(["sir", "sir", "जी"] if you.gender == "m" else ["madam", "ma'am", "जी"])
        if you.age == "old":
            return self.rng.choice(["अंकल", "जी", "बाबूजी"] if you.gender == "m" else ["आंटी", "जी", "अम्मा जी"])
        if you.role in ("shopkeeper", "driver", "worker", "delivery", "trader", "supplier"):
            return self.rng.choice(["भैया", "भाई साहब", "भैया जी"] if you.gender == "m" else ["दीदी", "बहन जी", "जी"])
        return self.rng.choice(["जी", "भैया", "sir"] if you.gender == "m" else ["जी", "दीदी", "madam"])

    def _money_text(self, m: Money, speaker: str, opts: dict, avoid_form: str | None = None) -> tuple[str, dict]:
        p = self.speakers[speaker]
        rng = self.rng
        exclude = set()
        if p.role in FORMAL_ROLES:
            exclude |= {"slang", "digit_pair"}
        if p.role not in SLANG_ROLES or "noslang" in opts:
            exclude.add("slang")
        if p.age == "old" or p.area == "rural":
            exclude.add("en_short")  # "fifteen k" is young urban speech
        if m.lo is not None:
            form, text = V.say_range(m.lo, m.hi, rng, p.english, exclude)
            tag = "A"
        else:
            if "form" in opts and V.say(m.value, opts["form"], rng):
                form, text = opts["form"], V.say(m.value, opts["form"], rng)
            else:
                form, text = V.choose_form(m.value, rng, p.english, avoid=avoid_form, exclude=exclude)
            tag = V.FORMS[form][1]
        if m.approx:
            latin = form in V.LATIN_FORMS
            text = f"{rng.choice(APPROX_EN if latin else APPROX_HI)} {text}"
        span = text
        cur_p = 0.0 if "nocur" in opts else 1.0 if "cur" in opts else 0.45
        if form != "slang" and rng.random() < cur_p:
            text += " " + rng.choice(CURRENCY_EN if form in V.LATIN_FORMS else CURRENCY_HI)
        label = {"spoken_text": span, "speaker": speaker, "type": m.type, "role": m.role, "unit": m.unit,
                 "form": form, "evidence_tag": tag, "approx": m.approx}
        if m.lo is not None:
            label.update(min_inr=m.lo, max_inr=m.hi)
        else:
            label["value_inr"] = m.value
        return text, label

    def _num_text(self, n: Num, speaker: str) -> tuple[str, str]:
        p, rng = self.speakers[speaker], self.rng
        k, v = n.kind, n.value
        if k == "date":
            word = V.HI[v] if v == 1 or rng.random() > p.english * 0.5 else V.en_small(v)
            return f"{word} तारीख", f"{v} तारीख"
        if k == "time":
            h, half = v if isinstance(v, tuple) else (v, False)
            if half:
                text = {1: "डेढ़ बजे", 2: "ढाई बजे"}.get(h, f"साढ़े {V.HI[h]} बजे")
                return text, f"{h}:30"
            return f"{V.HI[h]} बजे", f"{h}:00"
        if k in ("otp", "phone", "account", "id", "pincode"):
            return V.say_digits(str(v), rng, p.english), str(v)
        if k == "percent":
            if not isinstance(v, int) and (v * 2 != int(v * 2) or v < 1):  # 9.9 -> "nine point nine percent"
                w, frac = f"{v}".split(".")
                return f"{V.en_small(int(w))} point {' '.join(V.EN_ONES[int(d)] for d in frac)} percent", f"{v}%"
            whole, half = (v, False) if isinstance(v, int) else (int(v), True)
            if rng.random() < p.english * 0.7:
                words = V.en_small(whole) + (" point five" if half else "")
                return f"{words} percent", f"{v}%"
            words = (f"साढ़े {V.HI[whole]}" if half and whole >= 3 else V.HI[whole]) if (not half or whole >= 3) \
                else {1: "डेढ़", 2: "ढाई"}[whole]
            return f"{words} {rng.choice(['percent', 'प्रतिशत', 'परसेंट'])}", f"{v}%"
        if k in ("count", "duration"):
            if v in (1.5, 2.5):
                words = "डेढ़" if v == 1.5 else "ढाई"
            else:
                latin_noun = bool(LATIN.search(n.noun))
                v = int(v)
                if latin_noun and rng.random() < 0.7:
                    words = V.en_small(v) if v < 100 else V.en_words(v, rng)
                else:
                    words = V.HI[v] if v < 100 else V.hi_standard(v, rng)
            return f"{words} {n.noun}".strip(), f"{v} {n.noun}".strip()
        raise ValueError(k)

    def _expand(self, markup: str, speaker: str) -> str:
        p = self.speakers[speaker]
        you = self.speakers[self.other(speaker)]
        markup = re.sub(r"<<([^<>|]*)\|([^<>|]*)>>", lambda mo: mo.group(1) if you.gender == "m" else mo.group(2), markup)
        markup = re.sub(r"<([^<>|]*)\|([^<>|]*)>", lambda mo: mo.group(1) if p.gender == "m" else mo.group(2), markup)
        markup = re.sub(r"\[([^\[\]]*)\]", lambda mo: self._choose(mo.group(1).split("|"), p), markup)
        return markup

    def say(self, speaker: str, markup: str, **slots) -> None:
        """Add one turn. Slots are Money, Num or plain strings."""
        assert speaker in self.speakers, speaker
        text = self._expand(markup, speaker)
        p = self.speakers[speaker]
        turn_index = len(self.turns)
        mentions, numbers = [], []
        out, norm = [], []
        pos = 0
        key_money: Money | None = None
        for mo in re.finditer(r"\{(\w+)(!?)(?::([^}]*))?\}", text):
            out.append(text[pos:mo.start()])
            norm.append(text[pos:mo.start()])
            pos = mo.end()
            name, key, raw_opts = mo.group(1), mo.group(2), mo.group(3) or ""
            opts = dict((o.split("=", 1) + [True])[:2] for o in raw_opts.split(",") if o)
            if name == "hon":
                h = self._honorific(speaker)
                out.append(h)
                norm.append(h)
                continue
            val = slots[name]
            if isinstance(val, Money):
                if key and self.pending.get("correction") and val.value is not None:
                    wrong = Money(**{**val.__dict__, "value": val.wrong(self.rng), "role": "corrected_away"})
                    wt, wl = self._money_text(wrong, speaker, {"nocur": True})
                    edit = self.rng.choice(EDIT_TERMS)
                    out.append(f"{wt}... {edit}, ")
                    norm.append(f"{wrong.value}... {edit}, ")
                    mentions.append(wl)
                    self.pending["correction"] = False
                    self.done.append("correction")
                t, label = self._money_text(val, speaker, opts)
                out.append(t)
                norm.append(f"{val.lo}-{val.hi}" if val.lo is not None else str(val.value))
                mentions.append(label)
                if key and key_money is None:
                    key_money = val
            elif isinstance(val, Num):
                t, nt = self._num_text(val, speaker)
                out.append(t)
                norm.append(nt)
                numbers.append({"kind": val.kind, "value": val.value, "spoken_text": t, "speaker": speaker})
            else:
                out.append(str(val))
                norm.append(str(val))
        out.append(text[pos:])
        norm.append(text[pos:])
        line, line_norm = "".join(out), "".join(norm)
        # Turn-initial filler sometimes; never turn-final (speech_patterns.md §0.6).
        # Not on the opening line, and not before a turn that already starts with an interjection or greeting.
        first = line.split(" ", 1)[0].strip(",.?!।").lower()
        if turn_index > 0 and self.rng.random() < 0.25 and first not in NO_FILLER_BEFORE:
            f = self._choose(FILLERS_START, p)
            if f == "देखिए" and {p.role, self.speakers[self.other(speaker)].role} & {"family", "parent"}:
                f = "देखो"  # family members do not use the formal imperative with each other
            line, line_norm = f"{f}, {line}", f"{f}, {line_norm}"
        line, line_norm = _tidy(line), _tidy(line_norm)
        for m in mentions:
            m["turn"] = turn_index
        for n in numbers:
            n["turn"] = turn_index
        self.turns.append({"speaker": speaker, "text": line, "text_norm": line_norm})
        self.mentions += mentions
        self.numbers += numbers
        if key_money is not None:
            self._after_key(speaker, key_money)

    def _after_key(self, speaker: str, m: Money) -> None:
        """Insert a repeat request or a read-back by the listener after a key amount."""
        listener = self.other(speaker)
        if self.pending.get("repeat"):
            self.pending["repeat"] = False
            self.done.append("repeat")
            self.say(listener, self._choose(REPEAT_ASK, self.speakers[listener]))
            x = Money(**{**m.__dict__, "approx": False})
            self.say(speaker, self.pick(REPEAT_REPLY), x=x, x2=x)
        elif self.pending.get("readback") and m.lo is None:
            self.pending["readback"] = False
            self.done.append("readback")
            self.say(listener, self.pick(READBACK), x=Money(**{**m.__dict__, "approx": False}))
            self.say(speaker, self._choose(READBACK_YES, self.speakers[speaker]))

    def result(self) -> dict:
        return {
            "id": self.id, "scenario": self.scenario, "template": self.template_id, "year": self.year,
            "speakers": {r: p.as_dict() for r, p in self.speakers.items()},
            "phenomena": self.done, "final_amount": self.final_amount,
            "turns": self.turns, "amounts": self.mentions, "other_numbers": self.numbers,
        }


def _tidy(s: str) -> str:
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s+([,?.!।])", r"\1", s)
    s = re.sub(r",\s*,", ",", s)
    s = re.sub(r"^[,\s]+", "", s)
    return s


# ---- template registry ----
TEMPLATES: dict[str, list[dict]] = {}


def template(scenario: str, tid: str, roles: tuple[str, str], years: tuple[int, int] = (2012, 2026),
             personas: dict | None = None):
    """Register a template function for a scenario."""
    def wrap(fn):
        TEMPLATES.setdefault(scenario, []).append(
            {"id": tid, "fn": fn, "roles": roles, "years": years, "personas": personas or {}})
        return fn
    return wrap
