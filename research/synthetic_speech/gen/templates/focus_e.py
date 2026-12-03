"""Focus templates for the daily speech pipeline (research/synthetic_speech/pipeline).

They add what the first 45 templates cover thinly: look-alike numbers that a listener mishears
and the speaker corrects, invoices, addresses and identifiers, refunds argued with negation, and
decimal interest rates. All wording is our construction [H]. Every person, firm, building and
identifier is invented; identifiers are short (order, invoice, flat, PIN, last four digits).

A plain word always stands between two numbers ("पचास नहीं, पच्चीस", "मतलब one five"), so the
amounts can still be read from a transcript that has no punctuation.
"""

from dsl import Num, template

# (said, misheard): pairs that sound alike in Hindi (पच्चीस/पचास) or in English (fifteen/fifty).
HI_PAIRS = [(25, 50), (50, 25), (29, 39), (39, 29), (39, 49), (49, 59), (17, 70), (70, 17), (23, 33),
            (38, 48), (67, 77), (19, 29), (66, 46)]
EN_PAIRS = [(15, 50), (50, 15), (13, 30), (30, 13), (14, 40), (40, 14), (16, 60), (60, 16), (17, 70),
            (18, 80), (19, 90), (90, 19)]
EN_DIGITS = "zero one two three four five six seven eight nine".split()

FIRMS = ["Navkar Polymers", "Shubham Packaging", "Trimurti Hardware", "Annapurna Foods", "Vardhman Print House"]
BUILDINGS = ["Gulmohar Residency", "Shanti Kunj", "Sai Darshan Apartments", "Green Valley Society", "Ashirwad Heights"]
LANDMARKS = ["mandir के सामने", "park के पीछे", "main gate के पास", "school वाली गली में", "water tank के बगल में"]


def _digits(c, n: int, first: str = "123456789") -> str:
    return c.pick(first) + "".join(c.pick("0123456789") for _ in range(n - 1))


def _spell(n: int) -> str:
    """15 -> "one five": how an agent spells a two-digit number over a bad line."""
    return " ".join(EN_DIGITS[int(d)] for d in str(n))


# ---------------------------------------------------------------- look-alike numbers

@template("confusable_numbers", "confusable_hi_01", roles=("customer", "shopkeeper"))
def confusable_hi_01(c):
    """Kirana counter: the customer mishears a small price (पच्चीस / पचास) and the shopkeeper corrects it."""
    said, heard = c.pick(HI_PAIRS)
    item = c.pick(["दूध का packet", "bread", "biscuit का बड़ा packet", "दही", "चायपत्ती का छोटा packet", "नमकीन"])
    price = c.money(said, type="price", role="final", unit="per_piece")
    wrong = c.money(heard, type="price", role="misheard", unit="per_piece")
    qty = c.pick([2, 3, 4])
    total = c.money(said * qty, type="total", role="final")
    c.say("customer", "{hon}, ये {item} [कितने का है|कितने का दिया|का क्या rate है]?", item=item)
    c.say("shopkeeper", "{price:form=hi_standard,cur}[ का है|]।", price=price)
    if heard > said:
        c.say("customer", "{wrong:form=hi_standard,nocur}? [इतना महँगा?|इतना कैसे?|कल तो कम था।]", wrong=wrong)
    else:
        c.say("customer", "{wrong:form=hi_standard,nocur}? [सच में?|इतना सस्ता?|पक्का?]", wrong=wrong)
    c.say("shopkeeper", "[अरे नहीं|नहीं नहीं] {hon}, {wrong:form=hi_standard,nocur} नहीं, {price:form=hi_standard,nocur}। "
          "[मतलब|यानी] {price2:form=en_words,nocur}।", wrong=wrong, price=price, price2=price)
    c.say("customer", "अच्छा अच्छा, {price:form=hi_standard,nocur}। [ठीक है|चलो ठीक है], {qty} दे दो।",
          price=price, qty=Num("count", qty, "packet"))
    c.say("shopkeeper", "[ये लो|लो जी], {total!:cur} हुए।", total=total)
    c.final(total)


@template("confusable_numbers", "confusable_hi_02", roles=("agent", "customer"), years=(2016, 2026))
def confusable_hi_02(c):
    """Loan offer call on a weak line: पच्चीस हज़ार heard as पचास हज़ार, then repeated slowly."""
    said, heard = c.pick(HI_PAIRS)
    unit = c.pick([1_000, 1_000, 100_000]) if max(said, heard) <= 50 else 1_000  # no ₹77 lakh phone offers
    offer = c.money(said * unit, type="loan_amount", role="offered")
    wrong = c.money(heard * unit, type="loan_amount", role="misheard")
    months = c.pick([12, 24, 36])
    emi = c.money(round(said * unit * (1 + 0.07 * months / 12) / months, -1), type="emi", approx=True)
    c.say("agent", "[नमस्ते|Hello] {hon}, आपके account पर एक [pre-approved loan|top-up loan] का offer है, {offer:form=hi_standard,cur} तक का।",
          offer=offer)
    c.say("customer", "[हैलो?|हाँ?] आवाज़ [कट रही है|साफ़ नहीं आ रही]। कितना, {wrong:form=hi_standard,nocur}?", wrong=wrong)
    c.say("agent", "[जी नहीं|नहीं {hon}], {wrong:form=hi_standard,nocur} नहीं, {offer:form=hi_standard,nocur}। "
          "मैं [फिर से|दोबारा] बोल <देता|देती> हूँ, {offer2:form=hi_standard,cur}।", wrong=wrong, offer=offer, offer2=offer)
    c.say("customer", "[अच्छा अच्छा|ओके], {offer:form=hi_standard,nocur}। [और इस पर|तो] EMI कितनी [बनेगी|आएगी]?", offer=offer)
    c.say("agent", "{months} के लिए EMI {emi!} [आएगी|बनेगी] {hon}।", months=Num("duration", months, "महीने"), emi=emi)
    c.say("customer", "[नहीं, अभी नहीं चाहिए|अभी ज़रूरत नहीं है]। [बाद में देखेंगे|ज़रूरत होगी तो बता <दूँगा|दूँगी>]।")
    c.say("agent", "[कोई बात नहीं|ठीक है] {hon}, ये offer {date} तक valid है। [Thank you|धन्यवाद]।",
          date=Num("date", c.pick([10, 15, 20, 25, 28])))
    c.final(offer)


@template("confusable_numbers", "confusable_en_01", roles=("agent", "customer"), years=(2015, 2026),
          personas={"agent": {"area": "urban"}, "customer": {"area": "urban"}})
def confusable_en_01(c):
    """Card limit call in English numbers: fifteen heard as fifty, then spelled digit by digit."""
    said, heard = c.pick(EN_PAIRS)
    limit = c.money(said * 1_000, type="credit_limit", role="final")
    wrong = c.money(heard * 1_000, type="credit_limit", role="misheard")
    fee = c.money(c.pick([499, 999, 1_499, 2_999]), type="annual_fee")
    c.say("agent", "[Hello|Good afternoon] {hon}, आपके credit card की limit [increase|revise] हुई है, अब {limit:form=en_words,cur} [हो गई है|है]।",
          limit=limit)
    c.say("customer", "{wrong:form=en_words,nocur}? [Are you sure?|पक्का?|सच में?]", wrong=wrong)
    c.say("agent", "[No {hon}|नहीं {hon}], {wrong:form=en_words,nocur} नहीं, {limit:form=en_words,nocur}। "
          "[मतलब|I mean] {spell}, यानी {limit2:form=en_words,cur}।", wrong=wrong, limit=limit, spell=_spell(said), limit2=limit)
    c.say("customer", "ओह, {limit:form=en_words,nocur}। [ठीक है|ok, fine]। [इसका कोई charge लगेगा?|कोई extra fees?]", limit=limit)
    c.say("agent", "[जी नहीं|नहीं {hon}], limit बढ़ाने का कोई charge नहीं है। [बस|सिर्फ़] annual fee {fee} [वही रहेगी|पहले जैसी रहेगी]।", fee=fee)
    c.say("customer", "[ठीक है, thank you|अच्छा, ठीक है]।")
    c.final(limit)


# ---------------------------------------------------------------- invoices

@template("invoice", "invoice_followup_01", roles=("supplier", "shopkeeper"), years=(2018, 2026))
def invoice_followup_01(c):
    """Supplier's accounts desk follows up a part-paid GST invoice; the balance is agreed."""
    base = c.money(c.amount(8_000, 240_000, 500), type="invoice_base")
    gst = c.money(base.value * 18 // 100, type="gst")
    total = c.money(base.value + gst.value, type="invoice_total")
    paid = c.money(max(1_000, round(total.value * c.pick([0.3, 0.4, 0.5, 0.6]), -3)), type="part_payment")
    balance = c.money(total.value - paid.value, type="balance", role="final")
    c.say("supplier", "[नमस्ते|Hello] {hon}, {firm} के accounts से बोल <रहा|रही> हूँ। आपका एक invoice [pending दिख रहा है|अभी तक clear नहीं हुआ है]।",
          firm=c.pick(FIRMS))
    c.say("shopkeeper", "कौन सा invoice? number [बताइए|बताओ ज़रा]।")
    c.say("supplier", "invoice number {inv}, {date} का है।", inv=Num("id", _digits(c, 4)), date=Num("date", c.pick([2, 4, 9, 11, 14, 18, 21])))
    c.say("shopkeeper", "[हाँ हाँ|अच्छा वो], [याद आया|वो वाला]। कितने का था वो?")
    c.say("supplier", "basic amount {base!} [था|है], उस पर {pct} GST {gst}, तो total {total} [बनता है|हुआ]।",
          base=base, pct=Num("percent", 18), gst=gst, total=total)
    c.say("shopkeeper", "[देखिए|उसमें से] {paid} तो मैंने [पिछले हफ़्ते|last week] [NEFT|transfer] कर दिया था।", paid=paid)
    c.say("supplier", "[जी, वो आ गया है|हाँ, वो receive हो गया है]। अब balance {balance!} [बचता है|बाकी है]।", balance=balance)
    c.say("shopkeeper", "ठीक है, {date} तक [कर <देता|देती> हूँ|डाल <दूँगा|दूँगी>]।", date=Num("date", c.pick([25, 27, 28, 30])))
    c.say("supplier", "[ठीक है {hon}|जी], payment [के बाद|करके] screenshot [भेज दीजिएगा|WhatsApp कर दीजिएगा]।")
    c.final(balance)


@template("invoice", "invoice_tds_01", roles=("customer", "staff"), years=(2017, 2026),
          personas={"customer": {"area": "urban"}, "staff": {"area": "urban"}})
def invoice_tds_01(c):
    """A freelancer asks a client's accounts staff why less than the invoice amount was credited (TDS)."""
    invoice = c.money(c.amount(20_000, 180_000, 5_000), type="invoice_total")
    tds = c.money(invoice.value // 10, type="tds")
    net = c.money(invoice.value - tds.value, type="net_credit", role="final")
    c.say("customer", "Hello, मैंने {date} को invoice भेजा था, {invoice!} का। लेकिन account में कम पैसे आए हैं।",
          date=Num("date", c.pick([1, 3, 5, 7])), invoice=invoice)
    c.say("staff", "[एक minute|one second], check <करता|करती> हूँ... invoice number [क्या है|बताइए]?")
    c.say("customer", "{inv}।", inv=Num("id", _digits(c, 3)))
    c.say("staff", "[हाँ, मिल गया|जी, दिख रहा है]। invoice {invoice:nocur} का है, उसमें से {pct} TDS कटा है, यानी {tds}।",
          invoice=invoice, pct=Num("percent", 10), tds=tds)
    c.say("customer", "[अच्छा|ओह], तो मुझे कितना [मिला है|credit हुआ है]?")
    c.say("staff", "{net!} [credit हुआ है|आपके account में गया है]। TDS certificate [quarter end पर|अगले महीने] mail हो जाएगा।", net=net)
    c.say("customer", "[ठीक है|ok], certificate [ज़रूर भेजिएगा|मत भूलिएगा], return file करनी है।")
    c.final(net)


# ---------------------------------------------------------------- addresses and identifiers

@template("address_delivery", "address_cod_01", roles=("delivery", "customer"), years=(2016, 2026))
def address_cod_01(c):
    """Courier confirms a wrong flat number, a PIN code and the cash-on-delivery amount."""
    flat = _digits(c, 3)
    flat_wrong = flat[0] + flat[2] + flat[1] if flat[1] != flat[2] else flat[:2] + str((int(flat[2]) + 1) % 10)
    cod = c.money(c.amount(249, 4_999, 1), type="cod_amount", role="final")
    c.say("delivery", "Hello, {name} जी? courier से बोल <रहा|रही> हूँ, आपका [parcel|order] आया है।", name=c.name("customer"))
    c.say("customer", "हाँ जी, [बोलिए|बताइए]।")
    c.say("delivery", "address में flat number {wrong} लिखा है, {bldg}। [सही है?|ठीक है ना?]",
          wrong=Num("id", flat_wrong), bldg=c.pick(BUILDINGS))
    c.say("customer", "[नहीं नहीं|अरे नहीं], {wrong} नहीं, flat {flat} है। building वही है, {mark}।",
          wrong=Num("id", flat_wrong), flat=Num("id", flat), mark=c.pick(LANDMARKS))
    c.say("delivery", "अच्छा, flat {flat}। और PIN code?", flat=Num("id", flat))
    c.say("customer", "{pin}।", pin=Num("pincode", _digits(c, 6, "1234567")))
    c.say("delivery", "ठीक है। [cash on delivery है|COD है], {cod!:cur} [देने होंगे|ready रखिएगा]।", cod=cod)
    c.say("customer", "[UPI चलेगा?|online कर <दूँ|दूँ>?] cash नहीं है अभी।")
    c.say("delivery", "[हाँ जी, QR है मेरे पास|चलेगा, scanner है]। {mins} में <पहुँचता|पहुँचती> हूँ।",
          mins=Num("duration", c.pick([10, 15, 20]), "minute"))
    c.final(cod)


# ---------------------------------------------------------------- refunds with negation

@template("refund_dispute", "refund_negation_01", roles=("customer", "agent"), years=(2017, 2026))
def refund_negation_01(c):
    """Only part of a refund was raised; the customer denies receiving even that."""
    full = c.money(c.amount(600, 18_000, 10), type="refund_expected")
    part = c.money(max(100, round(full.value * c.pick([0.25, 0.4, 0.5]), -1)), type="refund_processed")
    rest = c.money(full.value - part.value, type="refund_pending", role="final")
    c.say("customer", "Hello, मेरा refund अभी तक नहीं आया है।")
    c.say("agent", "[Sorry for the inconvenience {hon}|जी {hon}, मैं check <करता|करती> हूँ]। order ID [बताइए|बता दीजिए]।")
    c.say("customer", "{oid}।", oid=Num("id", _digits(c, 6)))
    c.say("agent", "[एक minute|one moment]... {hon}, यहाँ {part} का refund [process हुआ है|initiate हुआ दिख रहा है]।", part=part)
    c.say("customer", "{part:nocur} नहीं, {full!} का होना चाहिए। मैंने [पूरा order|सारा सामान] return किया था, [आधा नहीं|एक item नहीं]।",
          part=part, full=full)
    c.say("agent", "[जी, समझ <गया|गई>|अच्छा अच्छा]। तो {part} [जा चुका है|initiate हो चुका है], बाकी {rest} [अभी pending है|बचा है]।",
          part=part, rest=rest)
    c.say("customer", "नहीं, वो भी नहीं आया। [account में कुछ नहीं आया|कोई message नहीं आया], [कुछ भी नहीं|एक रुपया नहीं]।")
    c.say("agent", "{hon}, वो {date} को [गया है|initiate हुआ है], bank में कुछ working days लगते हैं। "
          "बाकी {rest!} की request मैं अभी [डाल <देता|देती> हूँ|raise कर <देता|देती> हूँ]।",
          date=Num("date", c.pick([12, 16, 19, 22, 26])), rest=rest)
    c.say("customer", "ठीक है, [लेकिन|पर] इस बार [delay नहीं होना चाहिए|जल्दी कर दीजिए]।")
    c.final(rest)


@template("refund_dispute", "bank_dispute_01", roles=("customer", "agent"), years=(2018, 2026))
def bank_dispute_01(c):
    """Two debits on a statement: the customer accepts one and disputes the other; card is replaced."""
    mine = c.money(c.amount(150, 9_000, 10), type="transaction")
    fraud = c.money(c.amount(900, 48_000, 100), type="transaction", role="final")
    fee = c.money(c.pick([150, 200, 250]), type="card_fee")
    d1, d2 = sorted(c.rng.sample(range(2, 28), 2))
    c.say("customer", "Hello, मेरे account से [एक ऐसा transaction हुआ है जो मैंने नहीं किया|पैसे कटे हैं जो मैंने नहीं निकाले]।")
    c.say("agent", "जी {hon}, verification के लिए account number के last four digits [बताइए|बता दीजिए]।")
    c.say("customer", "{last4}।", last4=Num("account", _digits(c, 4)))
    c.say("agent", "[Thank you|धन्यवाद]। {d1} को {mine} का debit [दिख रहा है|है], और {d2} को {fraud} का।",
          d1=Num("date", d1), mine=mine, d2=Num("date", d2), fraud=fraud)
    c.say("customer", "{mine:nocur} वाला [सही है|मैंने किया था]। दूसरा वाला [मैंने नहीं किया|मेरा नहीं है], बिल्कुल नहीं।", mine=mine)
    c.say("agent", "[ठीक है|अच्छा] {hon}, {fraud!} का dispute [raise कर <रहा|रही> हूँ|डाल <देता|देती> हूँ]। [Safety के लिए|सुरक्षा के लिए] card block करना होगा।",
          fraud=fraud)
    c.say("customer", "[कर दीजिए|हाँ, block कर दो]। नया card कब आएगा?")
    c.say("agent", "{days} में आ जाएगा। replacement का charge {fee} है, [लेकिन|पर] fraud case में वो [वापस हो जाएगा|reverse हो जाएगा]।",
          days=Num("duration", c.pick([5, 7, 10]), "दिन"), fee=fee)
    c.say("customer", "[ठीक है|अच्छा], [और वो पैसे|और मेरा पैसा] कब तक वापस [आएगा|मिलेगा]?")
    c.say("agent", "{hon}, जाँच में {days} तक लग सकते हैं, [उसके बाद|फिर] amount वापस credit हो जाएगा।",
          days=Num("duration", c.pick([30, 45]), "दिन"))
    c.final(fraud)


# ---------------------------------------------------------------- decimals and fractions

@template("fd_interest", "fd_rate_01", roles=("customer", "staff"), years=(2014, 2026))
def fd_rate_01(c):
    """Fixed deposit enquiry: lakh amounts said as fractions or decimals, and a decimal interest rate."""
    amount = c.money(c.amount(100_000, 2_500_000, 50_000), type="deposit")
    rate = c.pick([6.5, 6.75, 7.25, 7.5, 7.75, 8.25])
    interest = c.money(round(amount.value * rate / 100), type="interest", approx=True)
    maturity = c.money(amount.value + interest.value, type="maturity", role="final")
    c.say("customer", "{hon}, FD [करवानी है|खुलवानी है], {amount!} की। अभी rate क्या चल रहा है?", amount=amount)
    c.say("staff", "एक साल के लिए {rate} [मिल रहा है|है], senior citizen को {senior}।",
          rate=Num("percent", rate), senior=Num("percent", rate + 0.5))
    c.say("customer", "[अच्छा|ठीक], तो साल भर में कितना [बनेगा|मिलेगा]?")
    c.say("staff", "{interest} interest [बनेगा|मिलेगा], maturity पर {maturity!} [मिलेंगे|आपके account में आएँगे]।",
          interest=interest, maturity=maturity)
    c.say("customer", "और [बीच में तोड़ दी तो|अगर पहले निकालनी पड़ी तो]?")
    c.say("staff", "तो {pen} penalty [कटेगी|लगेगी], [यानी|मतलब] rate उतना कम हो जाएगा।", pen=Num("percent", c.pick([0.5, 1])))
    c.say("customer", "[ठीक है|अच्छा], form दे दीजिए।")
    c.final(maturity)
