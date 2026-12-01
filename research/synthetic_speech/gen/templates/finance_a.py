"""Finance templates, part A: credit card, personal loan, loan app recovery, insurance, UPI refund.

Facts and ranges follow spec/finance_scenarios.md §2-6.
"""

import verbalise as V
from dsl import Num, template

# Formal callers (bank, insurer) do not use पेटी/खोखा slang for lakh/crore amounts.
FORMAL_FORMS = set(V.FORMS) - {"slang"}


def _round(v: float, step: int) -> int:
    """Round to a multiple of step, never below step."""
    return max(step, int(round(v / step)) * step)


def _late_fee(due: int) -> int:
    """HDFC credit card late-fee slabs (Aug 2024), finance_scenarios.md §2."""
    for limit, fee in ((500, 100), (1_000, 500), (5_000, 600), (10_000, 750), (25_000, 900), (50_000, 1_100)):
        if due <= limit:
            return fee
    return 1_300


def _emi(principal: int, rate: float, months: int) -> int:
    r = rate / 1200
    return round(principal * r * (1 + r) ** months / ((1 + r) ** months - 1))


def _outstanding(principal: int, rate: float, months: int, paid: int) -> int:
    """Principal left after `paid` EMIs of a reducing-balance loan."""
    r = rate / 1200
    return round(principal * ((1 + r) ** months - (1 + r) ** paid) / ((1 + r) ** months - 1))


def _formal(c, speaker: str, v: int) -> str:
    """Slot option forcing a non-slang form, chosen with the speaker's English level."""
    form, _ = V.choose_form(v, c.rng, c.speakers[speaker].english, allowed=FORMAL_FORMS)
    return "form=" + form


def _digits(c, n: int, first: str = "123456789") -> str:
    return c.pick(first) + "".join(c.pick("0123456789") for _ in range(n - 1))


# ---------------------------------------------------------------- credit card

@template("credit_card", "credit_card_01", roles=("agent", "customer"), years=(2012, 2026))
def credit_card_01(c):
    """Statement reminder: total due, minimum due, interest and late fee; customer decides how much to pay."""
    bank = c.pick(["HDFC", "SBI Card", "ICICI", "Axis Bank", "Kotak"])
    scale = 0.6 + 0.4 * (c.year - 2012) / 14
    total_v = round(c.amount(4_000, 85_000) * scale)
    min_v = max(200, round(total_v * 0.05))
    plan = c.pick(["full", "min", "part", "emi"] if total_v >= 15_000 else ["full", "min", "part"])
    total = c.money(total_v, type="total_due", role="final" if plan == "full" else "mentioned")
    minimum = c.money(min_v, type="minimum_due", role="final" if plan == "min" else "mentioned")
    rate = c.pick([3, 3.5])
    interest = c.money(_round((total_v - min_v) * rate / 100, 10), type="interest", approx=True)
    late = c.money(_late_fee(total_v), type="late_fee")
    due = Num("date", c.pick([3, 5, 7, 12, 15, 18, 20, 25]))

    c.say("agent", "[Hello|नमस्ते|Good afternoon] {hon}, मैं {bank} credit card [department|की तरफ़] से बोल <रहा|रही> हूँ। "
          "क्या मेरी बात {name} जी से हो रही है?", bank=bank, name=c.name("customer"))
    c.say("customer", "[हाँ जी, बोलिए|हाँ, मैं ही बोल <रहा|रही> हूँ|जी, बताइए]।")
    c.say("agent", "{hon}, आपका इस महीने का statement [generate हो गया है|आ गया है]। Total due {total!} है, "
          "और minimum due {minimum} है। Due date {due} है।", total=total, minimum=minimum, due=due)
    c.say("customer", "[अच्छा|ओह], इतना [हो गया|आ गया]? [Minimum भर दूँ|Minimum pay कर दूँ] तो [चलेगा|काम चल जाएगा] ना?")
    c.say("agent", "चलेगा {hon}, late fee नहीं लगेगी। पर बाकी amount पे {rate} [per month|महीने का] interest लगता है, "
          "तो अगले statement में {interest} interest [जुड़ जाएगा|add हो जाएगा]।", rate=Num("percent", rate), interest=interest)
    if c.chance(0.6):
        c.say("customer", "और [due date तक|टाइम पे] कुछ [नहीं भरा|pay नहीं किया] तो?")
        c.say("agent", "तो {late} late fee [plus GST|] लगेगी {hon}, और [CIBIL score|credit score] पे भी [असर पड़ेगा|impact आएगा]।",
              late=late)
    if plan == "full":
        c.say("customer", "[नहीं नहीं|ना], interest क्यों देना। मैं पूरा {total} [due date से पहले|salary आते ही] "
              "[भर <दूँगा|दूँगी>|pay कर <दूँगा|दूँगी>]।", total=total)
        c.final(total)
    elif plan == "min":
        c.say("customer", "[इस महीने हाथ tight है|अभी पैसे कम हैं], [तो|] अभी minimum {minimum} ही [डाल <पाऊँगा|पाऊँगी>|"
              "pay कर <पाऊँगा|पाऊँगी>], बाकी अगले महीने।", minimum=minimum)
        c.final(minimum)
    elif plan == "part":
        part_v = min(total_v - 500, max(min_v + 500, _round(total_v * c.pick([0.3, 0.4, 0.5, 0.6]), 500)))
        part = c.money(part_v, type="payment", role="final")
        rest = c.money(total_v - part_v, type="outstanding")
        c.say("customer", "मैं अभी {part!} कर <देता|देती> हूँ, बाकी [अगले हफ़्ते|salary के बाद]।", part=part)
        c.say("agent", "[ठीक है|Ok] {hon}, उससे minimum cover हो जाएगा। बस बाकी {rest} पे interest लगेगा, वो ध्यान रखिए।",
              rest=rest)
        c.say("customer", "[हाँ, पता है|हाँ जी, ठीक है], बाकी भी [जल्दी|अगले हफ़्ते तक] [कर <दूँगा|दूँगी>|clear कर <दूँगा|दूँगी>]।")
        c.final(part)
    else:
        months = c.pick([6, 9, 12] if total_v > 30_000 else [3, 6])
        emi = c.money(_emi(total_v, c.pick([13, 14, 15, 16]), months), type="emi", role="final", unit="per_month")
        fee = c.money(c.pick([99, 199, 299]), type="processing_fee")
        c.say("customer", "[देखिए|सुनिए], पूरा [अभी|इस महीने] नहीं हो पाएगा, [और|] interest भी नहीं भरना। कोई और [option|रास्ता] है?")
        c.say("agent", "जी, आप इसे EMI में convert करवा सकते हैं। {months} के लिए {emi!} per month [पड़ेगा|बनेगा], "
              "[साथ में|और] {fee} processing fee।", months=Num("count", months, c.pick(["महीने", "months"])), emi=emi, fee=fee)
        c.say("customer", "[हाँ, ये ठीक है|ok, ये सही है], EMI [कर दीजिए|में डाल दीजिए]।")
        c.final(emi)
    c.say("agent", "[ठीक है|Done] {hon}, [note कर लिया है|request डाल दी है]। [Thank you|धन्यवाद], आपका दिन शुभ हो।")


@template("credit_card", "credit_card_02", roles=("recovery_agent", "customer"), years=(2014, 2026))
def credit_card_02(c):
    """Collection agency offers a settlement on a defaulted card; counter, revised offer, instalments, letter."""
    bank = c.pick(["HDFC", "SBI Card", "ICICI", "Axis Bank", "Kotak"])
    agency = c.pick(["Apex Recovery", "Shree Collections", "Unity Credit Services", "Prime Recovery Solutions"])
    out_v = c.amount(80_000, 3_90_000, c.pick([1_000, 1_000, 50]))
    out = c.money(out_v, type="total_outstanding")
    offer = c.money(_round(out_v * c.pick([0.4, 0.45, 0.5]), 5_000), type="settlement_offer", role="offered")
    if c.chance(0.5):
        lo = _round(out_v * c.pick([0.12, 0.15, 0.2]), 10_000)
        counter = c.money(lo=lo, hi=lo + 10_000, type="settlement_offer", role="countered")
        counter_v = lo + 10_000
    else:
        counter_v = _round(out_v * c.pick([0.15, 0.2, 0.25]), 5_000)
        counter = c.money(counter_v, type="settlement_offer", role="countered")
    revised_v = _round((offer.value + counter_v) / 2, 5_000)
    accept = c.chance(0.5) or revised_v - counter_v < 10_000
    revised = c.money(revised_v, type="settlement_offer", role="final" if accept else "offered")
    final_v = revised_v if accept else _round((revised_v + counter_v) / 2, 1_000)
    final = revised if accept else c.money(final_v, type="settlement_offer", role="final")
    dpd = Num("count", c.pick([3, 4, 5, 6, 8]), c.pick(["महीने", "months"]))  # counts >= 100 not supported by Num

    c.say("recovery_agent", "{hon}, मैं {agency} से बोल <रहा|रही> हूँ, आपके {bank} credit card के [सिलसिले में|बारे में]। "
          "Card {dpd} से overdue है, total outstanding {out!} हो गया है।", agency=agency, bank=bank, dpd=dpd, out=out)
    c.say("customer", "[हाँ, पता है|जी, मालूम है]... [job चली गई थी|business बंद हो गया था], इसलिए [नहीं भर <पाया|पाई>|"
          "payment रुक गया]। इतना तो मैं [नहीं दे <पाऊँगा|पाऊँगी>|afford नहीं कर <सकता|सकती>]।")
    c.say("recovery_agent", "इसीलिए call किया है {hon}। Bank आपको settlement offer दे रहा है, {offer} में account close "
          "हो जाएगा, बाकी [सब waive|माफ़]।", offer=offer)
    if counter.lo is not None:
        c.say("customer", "[देखिए|सुनिए] {hon}, मैं [ज़्यादा से ज़्यादा|max] {counter} [तक कर <सकता|सकती> हूँ|arrange कर "
              "<पाऊँगा|पाऊँगी>], वो भी [उधार लेकर|रिश्तेदारों से माँगकर]।", counter=counter)
    else:
        c.say("customer", "{offer:nocur}? [नहीं|ना] {hon}, इतना नहीं होगा। {counter} दे <सकता|सकती> हूँ, वो भी [मुश्किल से|"
              "उधार लेकर]।", offer=offer, counter=counter)
    c.say("recovery_agent", "इतने में तो [bank approve नहीं करेगा|policy में नहीं आता] {hon}। [मैंने manager से बात की है|"
          "Last offer बता <रहा|रही> हूँ], {revised!} कर दीजिए, account settle हो जाएगा।", revised=revised)
    if accept:
        c.say("customer", "[हम्म...|अच्छा...] [ठीक है|चलिए], {revised} [ठीक है|done]।", revised=revised)
        c.say("recovery_agent", "[ठीक है|Good] {hon}, मैं आज ही approval के लिए [डाल <देता|देती> हूँ|bank को भेज <देता|देती> हूँ]।")
    else:
        c.say("customer", "{revised:nocur} भी [ज़्यादा है|बहुत है]... {final!} कर दीजिए, [बस इतना ही होगा|इससे ऊपर नहीं]।",
              revised=revised, final=final)
        c.say("recovery_agent", "[अच्छा|ठीक है] {hon}, {final} पे approval [ले <लेता|लेती> हूँ|करवा <देता|देती> हूँ]।",
              final=final)
    if c.chance(0.6):
        first_v = _round(final_v / 2, 1_000)
        first = c.money(first_v, type="instalment")
        second = c.money(final_v - first_v, type="instalment")
        c.say("customer", "पर पूरा [अभी|इस महीने] नहीं हो पाएगा, {n} में कर <सकता|सकती> हूँ?",
              n=Num("count", 2, c.pick(["किस्तों", "instalments"])))
        c.say("recovery_agent", "हो जाएगा। पहली किस्त {d1} तक {first}, और बाकी {second} अगले महीने।",
              d1=Num("date", c.pick([5, 7, 10, 15])), first=first, second=second)
    c.say("customer", "पर पहले settlement letter [mail पे भेजिए|भेज दीजिए], letter के बाद ही payment <करूँगा|करूँगी>।")
    c.say("recovery_agent", "[हाँ जी|ठीक है], letter आज शाम तक आपकी email पे आ जाएगा। Payment के बाद NOC भी मिल जाएगी।")
    c.final(final)


# ---------------------------------------------------------------- personal loan

@template("personal_loan", "personal_loan_01", roles=("agent", "customer"), years=(2014, 2026))
def personal_loan_01(c):
    """Pre-approved loan pitch: rate, EMI, processing fee (maybe bargained) and the amount actually credited."""
    bank = c.pick(["HDFC", "ICICI", "Axis Bank", "Kotak", "SBI"])
    loan_v = c.pick([75_000, 1_00_000, 1_25_000, 1_50_000, 2_00_000, 2_50_000, 3_00_000, 5_00_000, 7_50_000])
    loan = c.money(loan_v, type="loan_amount", role="offered")
    rate = c.pick([10.5, 11, 11.5, 12, 13, 14, 15.5])
    months = c.pick([12, 24, 36, 48, 60])
    emi = c.money(_emi(loan_v, rate, months), type="emi", unit="per_month")
    tenure = Num("count", months, "महीने") if c.chance(0.5) else Num("count", months // 12, "साल")
    fee_pct = c.pick([1, 1.5, 2])
    fee_v = round(loan_v * fee_pct / 100)
    haggle = c.chance(0.5) and _round(fee_v * 0.6, 500) < fee_v
    fee = c.money(fee_v, type="processing_fee", role="offered" if haggle else "mentioned")
    fee2_v = _round(fee_v * 0.6, 500) if haggle else fee_v
    fee2 = c.money(fee2_v, type="processing_fee", role="final")
    fee_gst = c.money(round(fee2_v * 1.18), type="processing_fee")
    interested = c.chance(0.75)
    credited = c.money(loan_v - fee_gst.value, type="credited_amount", role="final" if interested else "mentioned")

    c.say("agent", "[Good morning|नमस्ते] {hon}, मैं {bank} से बोल <रहा|रही> हूँ। आपके लिए [pre-approved personal loan|"
          "personal loan का pre-approved offer] है, {loan!:%s} तक का।" % _formal(c, "agent", loan_v), bank=bank, loan=loan)
    c.say("customer", "[अच्छा?|हाँ, बोलिए]... interest [कितना है|rate क्या है]?")
    c.say("agent", "सिर्फ़ {rate} per annum {hon}। {tenure} के लिए लेंगे तो EMI {emi} [आएगी|बनेगी]।",
          rate=Num("percent", rate), tenure=tenure, emi=emi)
    c.say("customer", "और processing fee? [कोई hidden charge तो नहीं है?|और क्या क्या कटेगा?]")
    c.say("agent", "Processing fee {pct} है, यानी {fee} plus GST। [बस|और कोई charge नहीं है]।",
          pct=Num("percent", fee_pct), fee=fee)
    if haggle:
        c.say("customer", "{fee:nocur} [तो बहुत है|ज़्यादा है], [थोड़ा कम कीजिए|waive करवा दीजिए ना]।", fee=fee)
        c.say("agent", "[Waive तो नहीं हो पाएगा|पूरा waive नहीं होता]... [मैं manager से बात करके|special case में] "
              "flat {fee2} कर <देता|देती> हूँ, plus GST।", fee2=fee2)
    c.say("customer", "तो [हाथ में|account में] [total|] कितना [आएगा|credit होगा]?")
    c.say("agent", "GST [मिलाकर|लगाकर] {fee_gst} कटेंगे, तो account में {credited!} [आएँगे|credit होंगे]।",
          fee_gst=fee_gst, credited=credited)
    if interested:
        c.say("customer", "[ठीक है|Ok], [documents|KYC] के लिए क्या भेजना है?")
        c.say("agent", "[PAN और Aadhaar|Salary slip और bank statement] WhatsApp पे भेज दीजिए, {days} में disburse हो जाएगा।",
              days=Num("count", c.pick([2, 3]), c.pick(["दिन", "working days"])))
    else:
        c.say("customer", "[हम्म|अच्छा]... मैं [सोच के|घर पे बात करके] <बताता|बताती> हूँ, अभी [ज़रूरत नहीं है|नहीं चाहिए]।")
        c.say("agent", "[ठीक है {hon}|No problem {hon}], offer इस महीने तक valid है। [Thank you|धन्यवाद]।")
    if interested:
        c.final(credited)


@template("personal_loan", "personal_loan_02", roles=("customer", "agent"), years=(2014, 2026))
def personal_loan_02(c):
    """Customer calls to foreclose: guesses what is left, agent quotes principal, charge %, GST and total."""
    loan_v = c.pick([1_00_000, 1_50_000, 2_00_000, 2_50_000, 3_00_000, 4_00_000, 5_00_000])
    rate = c.pick([11, 11.5, 12, 13, 14])
    months = c.pick([36, 48, 60])
    paid = c.pick([8, 12, 14, 18, 20, 25, 28, 30])
    principal_v = _outstanding(loan_v, rate, months, paid)
    principal = c.money(principal_v, type="principal_outstanding")
    # A shared-unit range: "लाख-डेढ़ लाख", "दो-तीन लाख", "साठ-सत्तर हज़ार".
    if 1_00_000 <= principal_v < 1_50_000:
        lo, hi = 1_00_000, 1_50_000
    else:
        unit = 1_00_000 if principal_v >= 1_00_000 else 10_000
        lo = principal_v // unit * unit
        hi = lo + unit
    # "नब्बे हज़ार से एक लाख" falls to say_range's range_full, which may say "एक पेटी"; skip that range.
    guess = c.money(lo=lo, hi=hi, type="principal_outstanding") if lo and hi != 1_00_000 else None
    nil = paid >= 24 and c.chance(0.6)
    go = c.chance(0.7)
    if nil:
        bpi = c.money(round(principal_v * rate / 1200 * c.pick([10, 15, 20]) / 30), type="interest")
        total_v = principal_v + bpi.value
    else:
        pct = c.pick([2, 3, 4, 5])
        charge = c.money(round(principal_v * pct / 100), type="foreclosure_charge")
        gst = c.money(round(charge.value * 0.18), type="gst")
        total_v = principal_v + charge.value + gst.value
    total = c.money(total_v, type="foreclosure_amount", role="final" if go else "mentioned")

    c.say("customer", "[Hello|हाँ हैलो], मेरा personal loan चल रहा है, उसे [foreclose|close] करना है। Amount बता दीजिए [ज़रा|].")
    if c.chance(0.6):
        c.say("agent", "[ज़रूर|जी] {hon}, loan account number बताइए।")
        c.say("customer", "{acct}।", acct=Num("account", _digits(c, 8)))
    else:
        c.say("agent", "[ज़रूर|जी] {hon}, आपके registered number से account दिख रहा है, [ज़रा|] hold कीजिए।")
        c.say("customer", "[जी|हाँ जी]।")
    c.say("agent", "[Thank you|धन्यवाद]। {hon}, loan {loan:%s} का था, अभी तक {paid} pay हुई हैं।" % _formal(c, "agent", loan_v),
          loan=c.money(loan_v, type="loan_amount"), paid=Num("count", paid, "EMI"))
    if guess:
        c.say("customer", "हाँ। तो अब [लगभग|शायद] {guess} [ही बचा होगा|बाकी होगा] ना?", guess=guess)
    else:
        c.say("customer", "[हाँ|जी]। तो अब कितना बाकी है?")
    c.say("agent", "Principal outstanding {principal!} है {hon}।", principal=principal)
    c.say("customer", "और [foreclosure charge|close करने का charge] कितना लगेगा?")
    if nil:
        c.say("agent", "{n} के बाद foreclosure charge नहीं लगता {hon}। बस इस महीने का interest {bpi} जुड़ेगा, "
              "total {total!} [बनता है|होगा]।", n=Num("count", 24, "EMI"), bpi=bpi, total=total)
    else:
        c.say("agent", "{pct} charge है principal पे, यानी {charge}, उसपे GST {gst}। Total {total!} [बनता है|होगा]।",
              pct=Num("percent", pct), charge=charge, gst=gst, total=total)
        c.say("customer", "{charge:nocur} [सिर्फ़ charge का|charge में ही]? Loan लेते टाइम तो [किसी ने बताया नहीं था|ये नहीं बोला था]।",
              charge=charge)
        c.say("agent", "Agreement में [लिखा है|mention है] {hon}, [sorry|मैं इसमें कुछ नहीं कर <सकता|सकती>]।")
    if go:
        c.say("customer", "[ठीक है|चलिए], मैं {date} तक {total} [जमा कर <दूँगा|दूँगी>|pay कर <दूँगा|दूँगी>]। "
              "NOC [भेज दीजिएगा|mail कर दीजिएगा]।", date=Num("date", c.pick([5, 10, 15, 20, 28])), total=total)
        c.say("agent", "जी {hon}, payment होते ही NOC आपकी email पे आ जाएगी।")
        c.final(total)
    else:
        c.say("customer", "[रहने दीजिए|फिर तो रहने दो], EMI ही चलने दीजिए।")
        c.say("agent", "[ठीक है|Ok] {hon}। [और कुछ help चाहिए?|Thank you for calling।]")


# ---------------------------------------------------------------- loan app recovery

APPS = ["CashTurant", "QuickRupee", "PaisaJet", "RupeeBolt", "TurantCash", "LoanZap", "KwikPaisa"]


@template("loan_app_recovery", "loan_app_recovery_01", roles=("recovery_agent", "customer"), years=(2019, 2026))
def loan_app_recovery_01(c):
    """Aggressive recovery call: overdue days, daily penalty, total today; loan vs credited vs repayable."""
    app = c.pick(APPS)
    loan_v = c.pick([1_500, 2_000, 3_000, 4_000, 5_000, 6_000, 8_000, 10_000, 12_000, 15_000])
    credited = c.money(round(loan_v * (1 - c.pick([0.15, 0.18, 0.2]) * 1.18)), type="credited_amount")
    repay_v = round(loan_v * c.pick([1.25, 1.3, 1.36, 1.43]))
    repay = c.money(repay_v, type="repayment")
    days = c.pick([3, 5, 7, 10, 12])
    pen_v = round(loan_v * 0.01)
    penalty = c.money(pen_v, type="penalty", unit="per_day")
    total = c.money(repay_v + days * pen_v, type="total_due")
    plan = c.pick(["offer", "refuse"])
    loan = c.money(loan_v, type="loan_amount")

    c.say("recovery_agent", "{name} [बोल रहे हो|जी]? मैं {app} की recovery team से बोल <रहा|रही> हूँ। आपका loan {days} से "
          "overdue है, [पता भी है?|कोई ख़बर है?]", name=c.name("customer"), app=app, days=Num("count", days, "दिन"))
    c.say("customer", "[हाँ|जी]... [थोड़ी problem चल रही है|salary late आई है], [कुछ दिन रुक जाइए|थोड़ा time दीजिए]।")
    c.say("recovery_agent", "[Time?|और कितना रुकें?] [रोज़|हर दिन] {penalty} penalty लग रही है! आज का total {total!} हो गया है। "
          "आज शाम तक [clear करो|payment करो], [वरना|नहीं तो] आपके सारे contacts को call जाएगा।", penalty=penalty, total=total)
    c.say("customer", "{total:nocur}? मैंने तो {loan} का loan लिया था, और account में [आए थे|credit हुए थे] सिर्फ़ {credited}!",
          total=total, loan=loan, credited=credited)
    c.say("recovery_agent", "Processing fee और GST कटके ही आता है, [app में लिखा था|terms में लिखा है]। Due date पे {repay} "
          "देना था, नहीं दिया, तो penalty तो लगेगी।", repay=repay)
    if plan == "offer":
        settle_v = c.pick([repay_v, _round((repay_v + total.value) / 2, 50)])
        counter = c.money(settle_v, type="settlement", role="countered")
        final = c.money(settle_v, type="settlement", role="final")
        offer = c.money(loan_v, type="settlement", role="offered")
        c.say("customer", "[देखिए|सुनिए], आज {offer} दे <सकता|सकती> हूँ, [बस|] [penalty हटाइए|loan close कीजिए]।", offer=offer)
        c.say("recovery_agent", "{offer:nocur} से close नहीं होगा। [Penalty में थोड़ा कम कर देते हैं|Senior से बात करके], "
              "{counter} आज ही डालो, link [भेज <रहा|रही> हूँ|आ जाएगा]।", offer=offer, counter=counter)
        c.say("customer", "[ठीक है|अच्छा], {final!} भेज <रहा|रही> हूँ, पर close होने का message [चाहिए|भेजना]।", final=final)
        c.say("recovery_agent", "हाँ हाँ, payment आते ही NOC आ जाएगी। [Time पे करो|देर मत करना]।")
        c.final(final)
    else:
        promise = c.money(repay_v, type="repayment", role="final")
        date = Num("date", c.pick([5, 7, 10, 15, 20]))
        c.say("customer", "धमकी मत दीजिए। RBI के rules हैं, contacts को call किया तो मैं [cyber cell में complaint कर <दूँगा|दूँगी>|"
              "police में शिकायत <करूँगा|करूँगी>]। {date} को {promise!} दे <दूँगा|दूँगी>, penalty नहीं।", date=date,
              promise=promise)
        c.say("recovery_agent", "ठीक है, {date} को {promise} नहीं आया तो फिर देख लेना।", date=date, promise=promise)
        c.final(promise)


@template("loan_app_recovery", "loan_app_recovery_02", roles=("customer", "agent"), years=(2019, 2026))
def loan_app_recovery_02(c):
    """Borrower calls the app before the due date for an extension; extension fee does not reduce what is owed."""
    app = c.pick(APPS)
    loan_v = c.pick([3_000, 4_000, 5_000, 6_000, 8_000, 10_000, 12_000])
    loan = c.money(loan_v, type="loan_amount")
    fee_v = round(loan_v * c.pick([0.15, 0.18, 0.2]) * 1.18)
    credited = c.money(loan_v - fee_v, type="credited_amount")
    interest = c.money(round(loan_v * c.pick([0.18, 0.2, 0.25, 0.3])), type="interest")
    repay = c.money(loan_v + interest.value, type="repayment")
    ext_v = _round(loan_v * c.pick([0.15, 0.2, 0.25]), 50)
    take_ext = c.chance(0.7)
    ext = c.money(ext_v, type="extension_fee", role="final" if take_ext else "offered")
    # What the borrower has in hand, a little above the fee: "आठ-नौ सौ", "दो-तीन हज़ार".
    if ext_v < 1_000:
        hi = -(-ext_v // 100) * 100 + 100
        avail = c.money(lo=hi - 100, hi=hi, type="available_funds")
    else:
        lo = -(-ext_v // 1_000) * 1_000
        avail = c.money(lo=lo, hi=lo + 1_000, type="available_funds")

    c.say("customer", "[Hello|हैलो], {app} customer care? मेरे loan की due date [कल|परसों] है, [पैसे arrange नहीं हुए|"
          "salary अभी नहीं आई]... extension मिल सकता है?", app=app)
    c.say("agent", "[जी {hon}|हाँ जी {hon}], registered mobile number बताइए।")
    c.say("customer", "{phone}।", phone=Num("phone", _digits(c, 10, "6789")))
    c.say("agent", "[Thank you|धन्यवाद] {hon}। आपका loan {loan} का है, due date पे {repay!} देना है। Extension लेना है तो "
          "{ext} extension fee लगेगी, due date {d} आगे हो जाएगी।", loan=loan, repay=repay, ext=ext,
          d=Num("count", c.pick([7, 14]), "दिन"))
    c.say("customer", "{ext:nocur} दे दूँ तो बाद में कितना देना होगा? [कम हो जाएगा ना?|उतना कट जाएगा ना?]", ext=ext)
    c.say("agent", "नहीं {hon}, extension fee अलग है, बाद में भी पूरा {repay} ही देना होगा।", repay=repay)
    c.say("customer", "ये क्या बात हुई! {loan:nocur} लिया था, हाथ में {credited} आए, और अब ऊपर से extension का अलग?",
          loan=loan, credited=credited)
    c.say("agent", "{hon}, processing fee और GST पहले ही कट गया था, और interest {interest} है, [सब app में दिखाया था|"
          "KFS में लिखा था]। Extension नहीं लिया तो due date के बाद रोज़ {pct} penalty लगेगी।",
          interest=interest, pct=Num("percent", 1))
    if take_ext:
        c.say("customer", "[हाथ में|मेरे पास] अभी बस {avail} हैं... [ठीक है|चलो], extension ही कर दीजिए, {ext!} "
              "[भेज <रहा|रही> हूँ|pay कर <रहा|रही> हूँ]।", avail=avail, ext=ext)
        c.say("agent", "[ठीक है|Done] {hon}, payment होते ही app में नई due date दिख जाएगी।")
        c.final(ext)
    else:
        c.say("customer", "[नहीं|रहने दीजिए], extension में पैसा [बेकार जाएगा|डूब जाएगा]। मैं [कहीं से arrange करके|"
              "उधार लेकर] पूरा {repay} due date पे ही <भरूँगा|भरूँगी>।", repay=repay)
        c.say("agent", "[ठीक है|Ok] {hon}, time पे कर दीजिएगा, वरना penalty शुरू हो जाएगी।")
        c.final(repay)


# ---------------------------------------------------------------- insurance

@template("insurance", "insurance_01", roles=("agent", "customer"), years=(2014, 2026))
def insurance_01(c):
    """Term-plan renewal reminder: annual premium vs monthly mode, cover amount, grace period."""
    insurer = c.pick(["HDFC Life", "SBI Life", "ICICI Prudential", "Kotak Life"])
    cover_v = c.pick([50_00_000, 75_00_000, 1_00_00_000, 1_00_00_000, 1_50_00_000])
    cover = c.money(cover_v, type="sum_assured")
    annual_v = round(c.amount(9_800, 14_000) * (cover_v / 1_00_00_000) ** 0.8)
    plan = c.pick(["annual", "monthly", "monthly", "lapse"])
    annual = c.money(annual_v, type="premium", unit="per_year", role="final" if plan == "annual" else "mentioned")
    monthly_v = round(annual_v * 1.04 / 12)
    monthly = c.money(monthly_v, type="premium", unit="per_month", role="final" if plan == "monthly" else "mentioned")
    approx = c.money(_round(annual_v, 1_000), type="premium", unit="per_year", approx=True)
    gst = " GST मिलाकर," if c.year <= 2024 and c.chance(0.5) else ""
    grace = Num("count", 30, "दिन")

    c.say("agent", "[नमस्ते|Hello] {hon}, मैं {insurer} से बोल <रहा|रही> हूँ। आपकी term insurance policy का renewal "
          "[due है|आने वाला है]।", insurer=insurer)
    if c.chance(0.5):
        c.say("customer", "[हाँ जी|जी], बोलिए। हर साल तो {approx} ही [कटता है|जाता है] ना?", approx=approx)
        c.say("agent", "जी, exactly {annual!} है,{gst} due date {due} है। {cover:%s} का cover है आपका।" % _formal(c, "agent", cover_v),
              annual=annual, gst=gst, due=Num("date", c.pick([4, 9, 14, 21, 26])), cover=cover)
    else:
        c.say("customer", "[हाँ जी|जी], बोलिए। [कितना premium है इस बार?|कितना भरना है?]")
        c.say("agent", "Annual premium {annual!} है,{gst} due date {due} है। {cover:%s} का cover है आपका।" % _formal(c, "agent", cover_v),
              annual=annual, gst=gst, due=Num("date", c.pick([4, 9, 14, 21, 26])), cover=cover)
    c.say("customer", "[इस बार हाथ थोड़ा tight है|पूरा साथ में भरना भारी पड़ता है]... monthly का [option|कुछ] है क्या?")
    if c.chance(0.4):
        lo = monthly_v // 100 * 100
        guess = c.money(lo=lo, hi=lo + 100, type="premium", unit="per_month")
        c.say("agent", "जी {hon}, monthly mode में {guess} के आसपास [पड़ता है|आता है]... [check करके <बताता|बताती> हूँ|"
              "रुकिए]... exact {monthly} per month।", guess=guess, monthly=monthly)
    else:
        c.say("agent", "हाँ {hon}, monthly mode में {monthly} per month [आएगा|पड़ेगा], बस साल भर में थोड़ा ज़्यादा पड़ता है।",
              monthly=monthly)
    if plan == "annual":
        c.say("customer", "[नहीं|अच्छा], फिर तो annual ही ठीक है। {annual} [इस हफ़्ते|salary आते ही] भर <दूँगा|दूँगी>।",
              annual=annual)
        c.say("agent", "[ठीक है|Perfect] {hon}, payment link SMS पे भेज <रहा|रही> हूँ।")
        c.final(annual)
    elif plan == "monthly":
        c.say("customer", "[हाँ|ठीक है], monthly ही कर दीजिए, {monthly!} [auto-debit|हर महीने कट जाएगा] ना?", monthly=monthly)
        c.say("agent", "जी, mandate [set कर देते हैं|लग जाएगा], हर महीने {date} को कटेगा।",
              date=Num("date", c.pick([1, 5, 10])))
        c.final(monthly)
    else:
        c.say("customer", "[सोच <रहा|रही> हूँ|मन है] [policy बंद कर दूँ|अब renew न करूँ], [पैसे बहुत जाते हैं|कुछ मिलता तो है नहीं]।")
        c.say("agent", "ऐसा मत कीजिए {hon}, {grace} का grace period है, उसके बाद policy lapse हो जाएगी और {cover:%s} का "
              "cover चला जाएगा। [दोबारा लेंगे तो|उम्र बढ़ने पे] premium और ज़्यादा लगेगा।" % _formal(c, "agent", cover_v),
              grace=grace, cover=cover)
        c.say("customer", "[ठीक है|अच्छा], [सोच के|घर पे बात करके] <बताता|बताती> हूँ।")


@template("insurance", "insurance_02", roles=("scammer", "customer"), years=(2016, 2026),
          personas={"customer": {"age": "old"}})
def insurance_02(c):
    """Fake 'policy refund' call: big payout promised, processing charge, then GST 'refundable' and a raised payout."""
    payout_v = c.pick([6_40_000, 8_70_000, 12_50_000, 15_00_000, 19_50_000])
    payout = c.money(payout_v, type="payout")
    fee1_v = c.pick([24_999, 35_500, 49_500, 75_000, 99_227])
    stage = c.pick(["first", "second"])
    ack = Num("account", _digits(c, 7))

    if stage == "first":
        pays = c.chance(0.4)
        fee1 = c.money(fee1_v, type="processing_fee", role="final" if pays else "offered")
        c.say("scammer", "[Hello|नमस्ते] {hon}, मैं insurance [refund department|claim settlement cell] से बोल <रहा|रही> हूँ। "
              "आपकी पुरानी policy पे [bonus|refund] approve हुआ है।")
        c.say("customer", "[अच्छा?|कौन सी policy?] [मैंने तो कोई claim नहीं किया|मुझे तो कुछ पता नहीं]।")
        c.say("scammer", "{hon}, आपने जो premium भरे थे, उसपे interest जुड़कर {payout!:%s} बनता है। आपका acknowledgement number "
              "नोट कीजिए, {ack}।" % _formal(c, "scammer", payout_v), payout=payout, ack=ack)
        c.say("customer", "इतना पैसा? [सच में?|ये कैसे?] [मुझे क्या करना होगा?|पैसा कब आएगा?]")
        c.say("scammer", "बस {fee1} processing charge [जमा करना होगा|भरना है], [QR भेज रहे हैं|account number देते हैं], "
              "{days} में पूरा amount आपके account में।", fee1=fee1, days=Num("count", c.pick([2, 3, 7]), "दिन"))
        if pays:
            c.say("customer", "[अच्छा ठीक है|चलो ठीक है]... {fee1} भेज <देता|देती> हूँ, पर पैसा पक्का आएगा ना?", fee1=fee1)
            c.say("scammer", "बिल्कुल {hon}, [government का काम है|सब record में है], आज ही भेज दीजिए।")
            c.final(fee1)
        else:
            c.say("customer", "[नहीं <<भाई|बहन>>|देखो], [मेरे बेटे ने बताया था|TV पे सुना था], refund के लिए कोई पैसे नहीं माँगता। "
                  "मैं branch जाकर ही [पूछ <लूँगा|लूँगी>|बात <करूँगा|करूँगी>]।")
            c.say("scammer", "{hon}, आज last date है, वरना claim cancel हो जाएगा...")
            c.say("customer", "होने दो cancel। [रखो phone|मुझे नहीं चाहिए]।")
    else:
        fee1 = c.money(fee1_v, type="processing_fee")
        fee2_v = _round(payout_v * 0.18, 1_000)
        fee2 = c.money(fee2_v, type="gst", role="offered")
        payout2 = c.money(payout_v + _round(payout_v * c.pick([0.2, 0.25, 0.3]), 10_000), type="payout")
        part = c.chance(0.5)
        c.say("scammer", "{hon}, नमस्ते, refund department से। आपका {fee1} processing charge मिल गया है, [thank you|धन्यवाद]।",
              fee1=fee1)
        c.say("customer", "[हाँ|जी], तो पैसा कब [आएगा|मिलेगा]? आपने बोला था {payout} आएँगे।", payout=payout)
        c.say("scammer", "[अच्छी खबर है|Good news] {hon}, interest जुड़के आपका amount बढ़कर {payout2:%s} हो गया है। बस GST {fee2!} "
              "जमा करना है, वो refundable है, पैसे के साथ वापस आ जाएगा।" % _formal(c, "scammer", payout2.value),
              payout2=payout2, fee2=fee2)
        c.say("customer", "[फिर से पैसा?|अब ये क्या?] पहले तो बोला था बस processing charge... [इतना मेरे पास नहीं है|"
              "मैं pension पे हूँ]।")
        if part:
            part_v = _round(fee2_v * c.pick([0.3, 0.4, 0.5]), 5_000)
            offer = c.money(part_v, type="gst", role="countered")
            final = c.money(part_v, type="gst", role="final")
            c.say("scammer", "[कोई बात नहीं|चिंता मत कीजिए] {hon}, अभी जितना हो सके भेज दीजिए, बाकी amount में से adjust कर देंगे।")
            c.say("customer", "{offer} तक [हो पाएगा|है मेरे पास], FD तोड़नी पड़ेगी।", offer=offer)
            c.say("scammer", "[ठीक है|चलिए], {final} आज ही भेज दीजिए, [QR भेज <रहा|रही> हूँ|account WhatsApp कर दिया है]।",
                  final=final)
            c.final(final)
        else:
            c.say("scammer", "{hon}, आज नहीं भरा तो पुराना {fee1} भी [डूब जाएगा|वापस नहीं आएगा]।", fee1=fee1)
            c.say("customer", "[मुझे शक हो रहा है|ये सब ठीक नहीं लग रहा]। मैं [बेटे से|bank में] बात करके ही कुछ <करूँगा|करूँगी>, "
                  "[और|] {helpline} पे complaint भी <करूँगा|करूँगी>।", helpline=Num("phone", "1930"))


# ---------------------------------------------------------------- UPI refund

@template("upi_refund", "upi_refund_01", roles=("customer", "agent"), years=(2019, 2026))
def upi_refund_01(c):
    """Bank care: double debit / debited-not-credited / partial refund; reversal timeline and ₹100/day compensation."""
    bank = c.pick(["SBI", "HDFC", "ICICI", "Axis Bank", "Kotak"])
    kind = c.pick(["double", "failed", "partial"])
    amt_v = c.amount(904, 48_600) if c.chance(0.5) else c.pick(
        [904, 1_250, 2_499, 3_500, 6_300, 12_000, 15_750, 25_000, 48_600])
    amt = c.money(amt_v, type="transaction")
    # P2P transfers reverse by T+1, merchant payments by T+5; ₹100/day after that (RBI TAT 2019).
    to, missing = c.pick([("भाई को", "उसको मिले नहीं"), ("मकान मालिक को", "उनको मिले नहीं"),
                          ("दोस्त को", "उसके account में आए नहीं"), ("बिजली bill के लिए", "bill paid नहीं दिखा रहा"),
                          ("school fees के लिए", "school वाले बोल रहे हैं payment नहीं आया")])
    merchant = kind != "failed" or "के लिए" in to
    tat = 5 if merchant else 1
    since = tat + c.pick([2, 3, 4, 6])
    comp_days = since - tat
    per_day = c.money(100, type="compensation", unit="per_day")
    comp = c.money(100 * comp_days, type="compensation")
    if kind == "partial":
        partial = c.money(_round(amt_v * c.pick([0.5, 0.6, 0.75]), 100), type="refund")
        refund_v = amt_v - partial.value
    else:
        refund_v = amt_v
    refund = c.money(refund_v, type="refund")
    total = c.money(refund_v + comp.value, type="refund", role="final")
    date = Num("date", c.pick([2, 4, 9, 13, 17, 22, 27]))

    c.say("agent", "[Thank you for calling|नमस्ते], {bank} customer care, मैं {aname} बात कर <रहा|रही> हूँ। बताइए {hon}, "
          "[क्या help कर <सकता|सकती> हूँ?|कैसे मदद करूँ?]", bank=bank, aname=c.name("agent"))
    if kind == "double":
        c.say("customer", "[हाँ जी|Hello], मैंने {date} को [दुकान पे|petrol pump पे|online] {amt!} का UPI payment किया था, "
              "[पैसे दोबारा कट गए|double debit हो गया]। [पहले fail दिखा तो फिर से किया|app में pending दिखा रहा था]।",
              date=date, amt=amt)
    elif kind == "failed":
        c.say("customer", "[हाँ जी|Hello], मैंने {date} को {to} {amt!} [भेजे थे|transfer किए थे], account से कट गए पर "
              "{missing}।", date=date, to=to, amt=amt, missing=missing)
    else:
        c.say("customer", "[हाँ जी|Hello], {date} को मेरे {amt!} [कटे थे|debit हुए थे] failed transaction में। "
              "[Refund आया|पैसे वापस आए] पर सिर्फ़ {partial}, बाकी [नहीं आए|pending है]।", date=date, amt=amt, partial=partial)
    c.say("agent", "[ठीक है|Ok] {hon}, UTR number बताइए [ज़रा|].")
    c.say("customer", "{utr}।", utr=Num("account", _digits(c, 12)))
    found = ("[दो debit दिख रहे हैं, दूसरा वाला failed है|double debit दिख रहा है]" if kind == "double"
             else "[transaction failed दिख रहा है|beneficiary को credit नहीं हुआ है]")
    c.say("agent", "[ज़रा hold कीजिए|रुकिए, check कर <रहा|रही> हूँ]... हाँ {hon}, " + found +
          "। ये auto-reverse हो जाता है {tat} में।",
          tat=Num("count", tat, c.pick(["working days" if tat > 1 else "working day", "दिन"])))
    c.say("customer", "पर आज {since} हो गए, [अभी तक नहीं आया|पैसा नहीं आया]!", since=Num("count", since, "दिन"))
    if kind == "partial":
        c.say("agent", "[Sorry for the inconvenience|माफ़ी चाहते हैं] {hon}। बाकी {refund} [आपके account में|] आ जाएँगे, "
              "और delay के लिए {per_day} per day compensation भी मिलता है, आपका {comp!} बनता है।",
              refund=refund, per_day=per_day, comp=comp)
    else:
        c.say("agent", "[Sorry for the inconvenience|माफ़ी चाहते हैं] {hon}। RBI rule के हिसाब से delay के लिए {per_day} per day "
              "compensation मिलता है, आपके case में {comp!} बनता है, refund के साथ आ जाएगा।", per_day=per_day, comp=comp)
    if c.chance(0.6):
        c.say("customer", "मतलब {refund:nocur} और {comp:nocur}, total {total} [आएँगे|मिलेंगे]?", refund=refund, comp=comp, total=total)
        c.say("agent", "[जी {hon}, सही|हाँ जी, बिल्कुल]। Complaint number {cno} है, SMS पे भी आ जाएगा।",
              cno=Num("account", _digits(c, 6)))
    else:
        c.say("customer", "[ठीक है|ok], [पक्का|sure] आ जाएगा ना? [Complaint number दे दीजिए|Reference number दीजिए]।")
        c.say("agent", "जी, complaint number {cno} है। {refund} और compensation मिलाकर {total} आपके account में "
              "[आ जाएँगे|credit हो जाएँगे]।", cno=Num("account", _digits(c, 6)), refund=refund, total=total)
    c.final(total)


@template("upi_refund", "upi_refund_02", roles=("customer", "trader"), years=(2016, 2026))
def upi_refund_02(c):
    """Sender calls the stranger who got a wrong UPI transfer; full return, partial return or 'go through the bank'."""
    amt_v = c.amount(904, 48_600) if c.chance(0.4) else c.pick(
        [3_000, 2_750, 6_500, 9_999, 12_000, 18_400, 25_000, 48_600])
    outcome = c.pick(["full", "partial", "bank"])
    amt = c.money(amt_v, type="transfer")
    hour = c.pick([10, 11, 12, (1, True), (2, True), (3, True), 4, 5, 6])

    c.say("customer", "[Hello|हैलो], [ये number पे UPI है ना आपका?|आप ये number use करते हैं?] मैं {cname} बोल <रहा|रही> हूँ।",
          cname=c.name("customer"))
    c.say("trader", "[हाँ|जी], बोलिए, [क्या काम है?|कौन?]")
    c.say("customer", "{hon}, मैंने [गलती से|ग़लती से] आपके number पे {amt!} [transfer कर दिए|भेज दिए]। [number का digit गलत "
          "लग गया|supplier को भेजने थे]।", amt=amt)
    c.say("trader", "[अच्छा?|क्या?] [रुकिए, check <करता|करती> हूँ|ज़रा देखने दो]... हाँ, {hour} के आसपास {amt} आए तो हैं। "
          "पर [आजकल बहुत fraud होता है, मुझे कैसे पता आपके ही हैं?|मुझे कैसे पता आपके ही हैं?]", hour=Num("time", hour), amt=amt)
    c.say("customer", "[मैं screenshot भेज <देता|देती> हूँ|UTR number भेज <देता|देती> हूँ], please वापस कर दीजिए, "
          "[बहुत ज़रूरी पैसे हैं|दुकान का payment था]।")
    if outcome == "full":
        back = c.money(amt_v, type="refund", role="final")
        c.say("trader", "[ठीक है|चलो], screenshot भेजो, पूरे {back} वापस [भेज <देता|देती> हूँ|कर <देता|देती> हूँ] [शाम तक|अभी]।",
              back=back)
        c.say("customer", "[बहुत बहुत धन्यवाद|Thank you so much] {hon}, [आजकल ऐसे लोग कम मिलते हैं|बड़ी मेहरबानी]।")
        c.final(back)
    elif outcome == "partial":
        kept_v = _round(amt_v * 0.1, 100)
        kept = c.money(kept_v, type="deduction")
        accept = c.chance(0.5)
        offer = c.money(amt_v - kept_v, type="refund", role="final" if accept else "offered")
        c.say("trader", "वापस तो कर <दूँगा|दूँगी>, पर [मेरा भी time खराब हुआ|bank के चक्कर लगेंगे]। {kept} <रख रहा|रख रही> हूँ, "
              "{offer!} भेज <देता|देती> हूँ।", kept=kept, offer=offer)
        if accept:
            c.say("customer", "{kept:nocur} क्यों? [ये गलत बात है|पूरे पैसे मेरे हैं]... [चलिए ठीक है|अच्छा ठीक है], {offer} ही "
                  "भेज दीजिए।", kept=kept, offer=offer)
            c.final(offer)
        else:
            full = c.money(amt_v, type="refund", role="final")
            c.say("customer", "नहीं {hon}, पूरे {full} भेजिए, वरना मैं bank में complaint <करूँगा|करूँगी>, [account freeze हो जाएगा|"
                  "lien लग जाएगा]।", full=full)
            c.say("trader", "[अच्छा बाबा|ठीक है ठीक है], पूरे भेज <देता|देती> हूँ, [गुस्सा मत करो|धमकी मत दो]।")
            c.final(full)
    else:
        c.say("trader", "देखिए, मैं ऐसे [नहीं <भेजूँगा|भेजूँगी>|किसी के कहने पे नहीं <भेजता|भेजती>]। आप अपने bank में complaint "
              "डालो, bank से call आएगा तो मैं confirm कर <दूँगा|दूँगी>।")
        c.say("customer", "[ठीक है|अच्छा], मैं [आज ही|अभी] complaint <डालता|डालती> हूँ। पर {amt} [निकालना मत|खर्च मत करना] please।",
              amt=amt)
        c.say("trader", "[नहीं नहीं|अरे नहीं], हमें किसी का पैसा नहीं चाहिए। Bank वाले बोलेंगे तो लौटा देंगे।")
