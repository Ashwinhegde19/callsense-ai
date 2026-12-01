"""Everyday templates D: property and vehicles, shagun, mandi, gold, udhaar, kirana bill.

Prices are tied to c.year by interpolating the yearly tables below (spec/everyday_scenarios.md §10–15).
"""

import verbalise as V
from dsl import Num, template

# Wheat MSP per quintal for the crop sold in April of that year (RMS 2012-13 ... 2026-27).
WHEAT_MSP = {2012: 1285, 2013: 1350, 2014: 1400, 2015: 1450, 2016: 1525, 2017: 1625, 2018: 1735,
             2019: 1840, 2020: 1925, 2021: 1975, 2022: 2015, 2023: 2125, 2024: 2275, 2025: 2425, 2026: 2585}
# 24K gold per 10 g and silver per kg, rough yearly averages (2026 from the Nov 2026 quote).
GOLD_24K = {2012: 30500, 2013: 29600, 2014: 28000, 2015: 26300, 2016: 28600, 2017: 29700, 2018: 31400,
            2019: 35200, 2020: 48650, 2021: 48700, 2022: 52700, 2023: 60500, 2024: 77000, 2025: 105000,
            2026: 125000}
SILVER_KG = {2012: 56000, 2013: 46000, 2014: 42000, 2015: 36000, 2016: 40000, 2017: 39000, 2018: 39000,
             2019: 41000, 2020: 55000, 2021: 65000, 2022: 60000, 2023: 72000, 2024: 86000, 2025: 120000,
             2026: 160000}
# Consumer prices relative to 2024.
PRICE_SCALE = {2012: 0.55, 2016: 0.68, 2020: 0.8, 2024: 1.0, 2026: 1.06}
PROPERTY_SCALE = {2012: 0.6, 2016: 0.72, 2020: 0.8, 2024: 1.0, 2026: 1.1}


def _interp(year: int, table: dict) -> float:
    ys = sorted(table)
    if year <= ys[0]:
        return table[ys[0]]
    for a, b in zip(ys, ys[1:]):
        if a <= year <= b:
            return table[a] + (table[b] - table[a]) * (year - a) / (b - a)
    return table[ys[-1]]


def _r(v: float, step: int) -> int:
    """Round to a multiple of step (never below step)."""
    return max(step, int(round(v / step)) * step)


def _farmer_addr(c) -> str:
    """How a trader addresses a farmer ({hon} would give "sir")."""
    p = c.speakers["farmer"]
    if p.gender == "m":
        return c.pick(["ताऊ", "बाबा", "चाचा"]) if p.age == "old" else c.pick(["भाई", "भाई साहब", "चौधरी साहब", "भाई"])
    return c.pick(["अम्मा", "ताई"]) if p.age == "old" else c.pick(["बहन जी", "बहन जी", "भाभी"])


def _sau(c, value: int, p: float = 0.6) -> str:
    """Slot option forcing the "बारह सौ" style when the value allows it (farmers and traders, DATASET_SPEC §3)."""
    return "form=hi_sau" if V.hi_sau(value, c.rng) and c.chance(p) else ""


def _rate(c, name: str, value: int) -> str:
    """Markup for a per-quintal rate slot without currency, often in the "बारह सौ" style."""
    opt = _sau(c, value)
    return "{" + name + ":nocur" + ("," + opt if opt else "") + "}"


def _parent_word(c) -> str:
    return c.pick(["पापा", "पिताजी"]) if c.speakers["parent"].gender == "m" else c.pick(["मम्मी", "माँ", "मम्मी"])


# ---------------------------------------------------------------- real_estate_vehicle

@template("real_estate_vehicle", "property_rate_01", roles=("customer", "broker"), years=(2012, 2026))
def property_rate_01(c):
    """Broker quotes a flat rate per sq ft (or a plot per gaj) and a total; budget, final, token."""
    scale = _interp(c.year, PROPERTY_SCALE)
    flat = c.chance(0.6)
    if flat:
        rate_v = _r(c.amount(7_000, 20_000, 500) * scale, 100)
        area = c.pick([650, 750, 900, 1_050, 1_200, 1_350])  # carpet area, not said aloud
        bhk = Num("count", 1 if area < 700 else 2 if area < 1_100 else 3, "BHK")
        price_v = _r(rate_v * area, 100_000)
        thing, unit, unit_word = "flat", "per_sqft", "[per square feet|per sq ft|का square feet|रुपये square feet]"
    else:
        gaj = c.pick([50, 60, 70, 75, 80, 90])
        rate_v = _r(c.amount(15_000, 60_000, 1_000) * scale, 500)
        price_v = rate_v * gaj
        thing, unit, unit_word = "plot", "per_sq_yard", "[रुपये गज|का गज|per gaj]"
    rate = c.money(rate_v, type="price", role="mentioned", unit=unit)
    price = c.money(price_v, type="price", role="offered")
    # Customer's budget sits 8-20% under the asking price; the deal closes in between.
    step = 1_000_000 if price_v >= 10_000_000 else 500_000 if price_v >= 3_000_000 else 100_000 if price_v >= 1_000_000 else 50_000
    b_hi = _r(price_v * c.pick([0.82, 0.86, 0.9]), step)
    b_lo = b_hi - step * c.pick([1, 2])
    use_budget = b_lo > 0 and c.chance(0.6)
    budget = c.money(lo=b_lo, hi=b_hi, type="budget", role="countered") if use_budget else None
    final_v = _r((price_v + b_hi) / 2, step)
    if final_v >= price_v:
        final_v = price_v - step
    final = c.money(final_v, type="price", role="final")
    broker = c.speakers["broker"]
    token_v = c.pick([51_000, 100_000, 100_000, 200_000]) if price_v < 5_000_000 else c.pick([100_000, 200_000, 500_000])
    token = c.money(token_v, type="token")
    slang_ok = token_v % 100_000 == 0 and (broker.region == "Mumbai" and c.chance(0.7) or c.chance(0.1))
    token_opt = "form=slang" if slang_ok else ""

    if flat:
        c.say("customer", "[हैलो|नमस्ते] {hon}, वो {bhk} [flat|वाले flat] [का ad देखा था|की listing देखी थी]। [Rate|भाव] क्या [चल रहा है|बोल रहे हैं]?",
              bhk=bhk)
        c.say("broker", "[हाँ जी|देखिए] {hon}, उस society में {rate:nocur} " + unit_word +
              " [चल रहा है|का rate है]। [All inclusive|सब मिला के] {price!} [पड़ेगा|बनेगा]।", rate=rate, price=price)
    else:
        c.say("customer", "{hon}, [वो|] [कॉलोनी|colony] वाले plot का [rate|भाव] [क्या है|क्या चल रहा है]?")
        c.say("broker", "{gaj} का plot है, {rate:nocur} " + unit_word + " [चल रहा है|लग रहा है]। [Total|पूरा] {price!} [बनता है|पड़ेगा]।",
              gaj=Num("count", gaj, "गज"), rate=rate, price=price)
    if budget:
        c.say("customer", "[थोड़ा ज़्यादा है|बहुत ज़्यादा है] {hon}। मेरा budget {budget} [का है|तक का है], [उससे ऊपर नहीं|उससे ज़्यादा मुश्किल है]।",
              budget=budget)
        c.say("broker", "[देखिए,|] {budget_hi:nocur} में तो [मालिक नहीं मानेगा|owner नहीं मानेगा]। [बात <करता|करती> हूँ|पूछ के <बताता|बताती> हूँ], {final!} तक [हो जाएगा|करवा <दूँगा|दूँगी>]।",
              budget_hi=c.money(b_hi, type="budget", role="mentioned"), final=final)
    else:
        c.say("customer", "{price:nocur}? [ये तो ज़्यादा है|market से ऊपर है] {hon}। [थोड़ा कम करवाइए|कुछ adjust करवाइए]।", price=price)
        c.say("broker", "[मालिक से|owner से] [बात हो गई है|पूछ लिया है], {final!} [final है|से नीचे नहीं जाएगा]।", final=final)
    c.say("customer", "[ठीक है|चलिए ठीक है], [token|बयाना] कितना देना होगा?")
    c.say("broker", "{token:" + token_opt + "} [token|बयाना] [दे दीजिए|दे दो], बाकी [registry|agreement] के [time|समय] पे। [Loan|Home loan] का [भी|] मैं [देख <लूँगा|लूँगी>|करवा <दूँगा|दूँगी>]।",
          token=token)
    if c.chance(0.5):
        ltv = c.pick([75, 80])
        dp = c.money(_r(final_v * (100 - ltv) / 100, 100_000), type="down_payment", approx=c.chance(0.4))
        c.say("customer", "Bank कितना [देगा|loan देगा]? अपनी तरफ़ से कितना [लगाना पड़ेगा|डालना होगा]?")
        c.say("broker", "Bank {ltv} तक [दे देता है|loan कर देता है], तो [आपको|अपनी तरफ़ से] {dp} [लगाने होंगे|का इंतज़ाम करना होगा]।",
              ltv=Num("percent", ltv), dp=dp)
    c.final(final)


@template("real_estate_vehicle", "used_vehicle_01", roles=("customer", "broker"), years=(2012, 2026))
def used_vehicle_01(c):
    """Second-hand car or bike at a dealer: ask, offer or budget, counter, final, RC transfer extra."""
    scale = _interp(c.year, PRICE_SCALE) * 0.4 + 0.6 * _interp(c.year, PROPERTY_SCALE)
    car = c.chance(0.55)
    if car:
        model, (lo, hi) = c.pick([("Swift", (350_000, 650_000)), ("WagonR", (250_000, 450_000)),
                                  ("i10", (250_000, 450_000)), ("Alto", (180_000, 350_000)),
                                  ("City", (450_000, 900_000)), ("Innova", (700_000, 1_400_000)),
                                  ("Creta", (800_000, 1_300_000))])
        step, rc_v = 5_000, c.pick([2_000, 2_500, 3_000, 5_000])
        vehicle = "गाड़ी"
    else:
        model, (lo, hi) = c.pick([("Splendor", (28_000, 50_000)), ("Activa", (35_000, 60_000)),
                                  ("Pulsar", (45_000, 80_000)), ("Shine", (30_000, 55_000)),
                                  ("Bullet", (90_000, 150_000))])
        step, rc_v = 1_000, c.pick([500, 800, 1_000, 1_500])
        vehicle = "[bike|गाड़ी]"
    ask_v = _r(c.amount(lo, hi, step) * scale, step * 2)
    ask = c.money(ask_v, type="price", role="offered")
    counter = c.money(min(_r(ask_v * c.pick([0.92, 0.94]), step), ask_v - step), type="price", role="countered")
    offer_v = _r(ask_v * c.pick([0.78, 0.82]), step * 5)
    if offer_v >= counter.value - step:
        offer_v = _r(ask_v * 0.75, step)
    use_budget = c.chance(0.4)
    if use_budget:
        u = 100_000 if ask_v >= 300_000 else 10_000 if ask_v >= 100_000 else 5_000
        b_hi = (offer_v // u) * u
        b_lo = b_hi - u
        bid = c.money(lo=b_lo, hi=b_hi, type="budget", role="countered") if b_lo > 0 else None
        if bid is None:
            use_budget = False
        else:
            offer_v = b_hi
    if not use_budget:
        bid = c.money(offer_v, type="price", role="countered")
    mid = _r((offer_v + counter.value) / 2, step)
    final_v = c.pick([counter.value, mid]) if offer_v < mid < counter.value else counter.value
    final = c.money(final_v, type="price", role="final")
    rc = c.money(rc_v, type="transfer_fee")
    age = Num("count", c.pick([2, 3, 4, 5, 6, 8]), "साल")

    c.say("customer", "{hon}, ये [white|सफ़ेद|silver|लाल] वाली {model} कितने की [है|दोगे]?", model=model)
    c.say("broker", "{age} पुरानी है, [single owner|पहला मालिक], [papers|कागज़] [सब clear|पूरे] हैं। {ask!} [लगेगी|की है]।",
          age=age, ask=ask)
    if use_budget:
        c.say("customer", "[थोड़ा ज़्यादा है|ज़्यादा बोल रहे हो]... मेरा budget तो {bid} [का है|तक का था]।", bid=bid)
    else:
        c.say("customer", "{ask:nocur}? [इतने की नहीं है ये|बहुत ज़्यादा है]। {bid} [दे <दूँगा|दूँगी>|लगाओ तो बात करें]।",
              ask=ask, bid=bid)
    c.say("broker", "[नहीं|अरे] {hon}, इतने में तो [मेरी खरीद भी नहीं है|मुझे भी नहीं पड़ी]। {counter} [last है|लगा दो], [चला के देख लो|mechanic को दिखा लो]।",
          counter=counter)
    if final_v == counter.value:
        c.say("customer", "[चलो ठीक है|अच्छा], {final!} [final|पक्का]। [RC transfer|Transfer] का क्या?", final=final)
        c.say("broker", "[Transfer|RC transfer] का {rc} अलग [लगेगा|देना होगा], [बाकी|] [मैं करवा <दूँगा|दूँगी>|सब मेरी ज़िम्मेदारी]।", rc=rc)
        adv = c.money(c.pick([5_000, 10_000, 11_000]) if not car else c.pick([21_000, 51_000, 100_000]), type="token")
        c.say("customer", "[ठीक है|ok], अभी {adv} [token|advance] [रख लो|दे <देता|देती> हूँ], बाकी [कल|परसों] [transfer कर <दूँगा|दूँगी>|cash ले <आऊँगा|आऊँगी>]।", adv=adv)
    else:
        c.say("customer", "{counter:nocur} [नहीं|ज़्यादा है]... {final!} [कर दो|final करो], आज ही ले <जाता|जाती> हूँ।",
              counter=counter, final=final)
        c.say("broker", "[चलो|अच्छा ठीक है], {final} [में ले जाओ|final]। पर [RC transfer|transfer] का {rc} आपको देना [होगा|पड़ेगा]।",
              final=final, rc=rc)
        c.say("customer", "[ठीक है|ok {hon}], [चलेगा|done]।")
    c.final(final)


# ---------------------------------------------------------------- shagun_wedding

SHAGUN = [101, 501, 1_100, 2_100, 5_100, 11_000, 21_000]


@template("shagun_wedding", "shagun_family_01", roles=("family", "parent"), years=(2012, 2026),
          personas={"family": {"age": "young"}, "parent": {"age": "middle"}})
def shagun_family_01(c):
    """Grown child asks a parent how much shagun to put in the envelope; extra envelope from grandmother."""
    occ, close = c.pick([(c.pick(["पड़ोस वाले", "पड़ोसी"]) + " के बेटे की शादी", 1), ("office वाले colleague की शादी", 1),
                         ("मौसी की बेटी की शादी", 3), ("चाचा के बेटे की शादी", 3), ("बुआ की बेटी की शादी", 3),
                         (c.pick(["पापा के", "मम्मी के"]) + " दोस्त की बेटी की शादी", 2)])
    i = c.pick({1: [1, 2], 2: [2, 3], 3: [3, 4]}[close])
    rng_lo, rng_hi = SHAGUN[i], SHAGUN[i + 1]
    ma = _parent_word(c)
    beta = "बेटा"
    c.say("family", "{ma}, {occ} [में|के लिए] [लिफ़ाफ़े|shagun] में कितना [डालें|रखें]? [शाम को|कल] जाना है।",
          ma=ma, occ=occ)
    c.say("parent", "[देखो {beta},|हम्म,] [ऐसे में|ऐसी शादी में] {r} [तक|के बीच] [ठीक रहता है|सही रहेगा]।",
          beta=beta, r=c.money(lo=rng_lo, hi=rng_hi, type="shagun", role="offered"))
    final_v = rng_hi
    if c.chance(0.6):
        theirs = c.money(SHAGUN[min(i + 2, len(SHAGUN) - 1)], type="shagun")
        c.say("family", "{lo:nocur}? [थोड़ा कम लगेगा|बहुत कम है] {ma}, [दीदी की शादी में|हमारे यहाँ] उन्होंने {theirs} दिया था।",
              lo=c.money(rng_lo, type="shagun"), ma=ma, theirs=theirs)
        if theirs.value == rng_hi or theirs.value > rng_hi and c.chance(0.5):
            final_v = theirs.value
            c.say("parent", "[हाँ, सही बात है|अरे हाँ, याद है]। [तो|] उतना ही {final!} [डाल दो|रख दो], [लेन-देन बराबर रहना चाहिए|बराबर का होना चाहिए]।",
                  final=c.money(final_v, type="shagun", role="final"))
        else:
            c.say("parent", "[अरे,|] [वो उनकी बात है|सबकी बराबरी नहीं होती], {final!} [डाल दो|रख दो], [ठीक है|बहुत है]।",
                  final=c.money(final_v, type="shagun", role="final"))
    else:
        c.say("family", "[ठीक है,|अच्छा,] तो {final!} [रख <देता|देती> हूँ|डाल <देता|देती> हूँ]?",
              final=c.money(final_v, type="shagun", role="final"))
        c.say("parent", "[हाँ, ठीक है|हाँ, चलेगा]। [नए नोट|कड़क नोट] [डालना|रखना], [पुराने मत डालना|मुड़े हुए नहीं]।")
    final = c.money(final_v, type="shagun", role="final")
    extra = c.money(c.pick([101, 501, 501, 1_100]), type="shagun")
    c.say("family", "[और|अच्छा,] [दादी|नानी] की तरफ़ से [अलग से देना है|अलग लिफ़ाफ़ा]?")
    c.say("parent", "हाँ, उनकी तरफ़ से {extra} [अलग लिफ़ाफ़े में|अलग से] [रख देना|डाल देना]।", extra=extra)
    total = c.money(final.value + extra.value, type="total", role="mentioned")
    c.say("family", "[ठीक है|ok], तो [total|कुल] {total} [निकालने हैं|चाहिए]। [ATM से|शाम को] निकाल <लूँगा|लूँगी>।", total=total)
    if c.chance(0.4):
        c.say("parent", "[और सुन,|हाँ, और] [शादी|function] {date} को है, [भूलना मत|याद रखना]।",
              date=Num("date", c.pick([5, 9, 12, 18, 21, 25, 28])))
    c.final(final)


@template("shagun_wedding", "shagun_caterer_01", roles=("family", "supplier"), years=(2012, 2026))
def shagun_caterer_01(c):
    """Family books a caterer for a small function: per plate × guests, bargaining or tent extra, advance."""
    scale = _interp(c.year, PRICE_SCALE)
    event = c.pick(["बेटी की सगाई", "बेटे का रोका", "घर में मुंडन", "गृह प्रवेश", "माता की चौकी", "बेटे की सगाई"])
    guests = c.pick([40, 50, 60, 70, 75, 80, 90])
    g = Num("count", guests, "लोग")
    g_obl = Num("count", guests, "लोगों")
    plate_v = _r(c.amount(350, 900, 50) * scale, 50)
    c.say("family", "[नमस्ते|हैलो] {hon}, [अगले महीने|{date} को] {event} है। [Catering का per plate क्या rate है|खाने की plate कितने की पड़ेगी]?",
          event=event, date=Num("date", c.pick([3, 7, 11, 14, 19, 24, 27])))
    bargain = c.chance(0.55)
    if not bargain:
        lo = _r(plate_v * 0.75, 100)
        hi = lo + c.pick([100, 200, 300])
        c.say("supplier", "[Veg|शाकाहारी] menu है तो {r} [per plate|रुपये plate] [चलता है|पड़ता है], [menu पे depend है|जो item रखो]।",
              r=c.money(lo=lo, hi=hi, type="per_plate", unit="per_plate"))
    if bargain:
        c.say("supplier", "[जी|हाँ जी], [menu पे depend है|जैसा menu रखो]। कितने लोग होंगे?")
    c.say("family", "[लगभग|करीब] {g} [होंगे|आएँगे]। [पनीर, दाल, रायता, मीठा|अच्छा menu] रखना है।", g=g)
    plate = c.money(plate_v, type="per_plate", role="offered", unit="per_plate")
    if bargain:
        counter_v = plate_v - c.pick([50, 100])
        final_v = c.pick([counter_v, plate_v - 50]) if plate_v - 50 > counter_v else counter_v
        counter = c.money(counter_v, type="per_plate", role="countered", unit="per_plate")
        final = c.money(final_v, type="per_plate", role="final", unit="per_plate")
        c.say("supplier", "[उस menu का|उसका] {plate:nocur} [रुपये plate|per plate] [लगेगा|पड़ेगा]।", plate=plate)
        c.say("family", "{plate:nocur} [ज़्यादा है|बहुत है] {hon}, {counter:nocur} [लगा लो|कर दो], [आगे भी काम आपको ही देंगे|सारा काम आपसे ही करवाएँगे]।",
              plate=plate, counter=counter)
        if final_v == counter_v:
            c.say("supplier", "[चलिए ठीक है|अच्छा], {final:nocur} [लगा <दूँगा|दूँगी>|कर <देता|देती> हूँ]।", final=final)
        else:
            c.say("supplier", "{counter:nocur} में [नहीं पड़ेगा|घाटा है], {final:nocur} [कर <देता|देती> हूँ|लगा <दूँगा|दूँगी>], [बस|last]।",
                  counter=counter, final=final)
        rate_v = final_v
    else:
        c.say("supplier", "तो [उसका|इस menu का] {plate:nocur} [रुपये plate|per plate] [पड़ेगा|लगेगा]।", plate=plate)
        rate_v = plate_v
    total = c.money(rate_v * guests, type="total", role="final")
    adv = c.money(_r(total.value * c.pick([0.25, 0.3, 0.5]), 1_000), type="advance")
    c.say("family", "तो {g} का total कितना [हुआ|बनेगा]?", g=g_obl)
    c.say("supplier", "{g} का {total!} [बनता है|हुआ]। {adv} advance [देना होगा|लगेगा], बाकी [function के बाद|काम होने के बाद]।",
          g=g_obl, total=total, adv=adv)
    if not bargain:
        tent = c.money(_r(c.amount(8_000, 25_000, 500) * scale, 500), type="price", role="mentioned")
        c.say("family", "[और|अच्छा,] [tent और कुर्सियों का काम|tent का काम] भी [आप कर दोगे|हो जाएगा]?")
        c.say("supplier", "हाँ, tent[, कुर्सी|, लाइट] सब मिला के {tent} अलग [लगेगा|होगा]।", tent=tent)
    c.say("family", "[ठीक है|ok {hon}], advance [कल|परसों] [भेज <देता|देती> हूँ|दे <जाऊँगा|जाऊँगी>]।")
    c.final(total)


# ---------------------------------------------------------------- mandi_farmer

@template("mandi_farmer", "mandi_wheat_01", roles=("farmer", "trader"), years=(2012, 2026),
          personas={"farmer": {"area": "rural"}, "trader": {"gender": "m"}})
def mandi_wheat_01(c):
    """Wheat at the arhtiya: MSP or a lower private bid, quintals, commission, part payment now."""
    msp_v = WHEAT_MSP[c.year]
    q = c.pick([15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80])
    qn = Num("count", q, "क्विंटल")
    addr = _farmer_addr(c)
    c.say("farmer", "[राम राम|नमस्ते|जय राम जी की] {hon}, गेहूँ की [ट्राली|ट्रॉली] <लाया|लाई> हूँ। आज [भाव|rate] क्या [चल रहा है|है]?")
    private = c.chance(0.5)
    if private:
        offer = c.money(msp_v - c.pick([60, 75, 100, 125, 150]), type="price", role="offered", unit="per_quintal")
        msp = c.money(msp_v, type="msp", role="countered", unit="per_quintal")
        mid = int(round((offer.value + msp_v) / 2 / 5) * 5)
        final_v = c.pick([msp_v, mid])
        final = c.money(final_v, type="price", role="final", unit="per_quintal")
        c.say("trader", "{addr}, [सरकारी खरीद अभी शुरू नहीं हुई|सरकारी काँटे पे बहुत भीड़ है]। मैं " + _rate(c, "offer", offer.value) + " [रुपये|का] क्विंटल [लगा <दूँगा|दूँगी>|दे <दूँगा|दूँगी>]।",
              addr=addr, offer=offer)
        c.say("farmer", "" + _rate(c, "offer", offer.value) + "? [MSP तो|सरकारी भाव तो] " + _rate(c, "msp", msp_v) + " [है|चल रहा है] {hon}, [इतने में नहीं <दूँगा|दूँगी>|इसमें तो घाटा है]।",
              offer=offer, msp=msp)
        if final_v == msp_v:
            c.say("trader", "[अच्छा चलो|ठीक है], " + _rate(c, "final", final.value) + " ही [लगा <देता|देती> हूँ|सही], पर [नमी|moisture] [ज़्यादा नहीं होनी चाहिए|देख लेंगे]। कितना माल है?",
                  final=final)
        else:
            c.say("trader", "" + _rate(c, "msp", msp_v) + " तो सरकार देती है, [पैसा महीने भर बाद आएगा|पेमेंट लेट आता है]। " + _rate(c, "final", final.value) + " [ले लो|पक्का], [पैसा हाथ के हाथ|अभी तौल करवा लो]। कितना माल है?",
                  msp=msp, final=final)
        c.say("farmer", "{qn} [होगा|है], [एकदम सूखा माल है|साफ़ माल है]।", qn=qn)
        total = c.money(final_v * q, type="total")
        c.say("trader", "{qn} का [हिसाब|total] {total!} [बनता है|बना]।", qn=qn, total=total)
        part = c.money(_r(total.value * c.pick([0.3, 0.4, 0.5]), 5_000), type="part_payment", role="final")
        c.say("farmer", "[पैसे|पेमेंट] [अभी|आज] [मिलेंगे|दोगे]? [खाद वाले का|बीज वाले का] [उधार चुकाना है|हिसाब करना है]।")
        c.say("trader", "अभी {part} [ले जाओ|नकद ले लो], बाकी {days} में [खाते में डाल <दूँगा|दूँगी>|दे <दूँगा|दूँगी>]।",
              part=part, days=Num("count", c.pick([7, 10, 15]), "दिन"))
        c.say("farmer", "[ठीक है|चलो], [पर|] बाकी [टाइम पे|समय पे] [आ जाना चाहिए|डाल देना] {hon}।")
        c.final(final)
    else:
        msp = c.money(msp_v, type="msp", role="final", unit="per_quintal")
        c.say("trader", "{addr}, [सरकारी|MSP] [भाव|rate] " + _rate(c, "msp", msp_v) + " [रुपये|का] क्विंटल है, उसी पे [तुलेगा|खरीद होगी]। कितना माल है?",
              addr=addr, msp=msp)
        c.say("farmer", "{qn} [होगा|है]। [तो|] [कितना बनेगा|कितने बनेंगे]?", qn=qn)
        total_v = msp_v * q
        pct = c.pick([2, 2.5, 2.5])
        net_v = total_v - round(total_v * pct / 100)
        total = c.money(total_v, type="total")
        net = c.money(net_v, type="payment", approx=False)
        c.say("trader", "{qn} का {total!} [बनता है|हुआ]। [आढ़त {pct} कटेगी|commission {pct} कटेगा], तो [हाथ में|आपके] {net} [आएँगे|बनेंगे]।",
              qn=qn, total=total, pct=Num("percent", pct), net=net)
        part = c.money(_r(net_v * c.pick([0.2, 0.25, 0.3]), 5_000), type="part_payment", role="final")
        rest = c.money(net_v - part.value, type="balance")
        c.say("farmer", "सरकारी [पैसा|पेमेंट] तो [देर से|लेट] आता है, अभी [कुछ|थोड़ा] [मिल जाएगा|दे दो]?")
        c.say("trader", "अभी {part} [ले जाओ|ले लो], [हिसाब में से काट लेंगे|बाद में कट जाएगा]। बाकी {rest} [खाते में आ जाएँगे|सीधे account में आएँगे]।",
              part=part, rest=rest)
        if c.chance(0.5):
            c.say("farmer", "[कब तक|कितने दिन में] [आ जाएँगे|आएगा]?")
            c.say("trader", "{days} में [आ जाने चाहिए|आ जाएगा], {addr}। [फ़िकर मत करो|चिंता मत करो]।",
                  days=Num("count", c.pick([3, 5, 7]), "दिन"), addr=addr)
        else:
            c.say("farmer", "[ठीक है|चलो ठीक है] {hon}, [तौल करवाओ|काँटे पे लगवाओ]।")
        c.final(part)


@template("mandi_farmer", "mandi_auction_01", roles=("farmer", "trader"), years=(2012, 2026),
          personas={"farmer": {"area": "rural"}})
def mandi_auction_01(c):
    """Onion / potato / mustard: today's range, farmer's ask, trader's bid, final rate, total, cash now."""
    crop = c.pick(["प्याज़", "आलू", "सरसों", "प्याज़"])
    t = (c.year - 2012) / 12
    if crop == "प्याज़":
        lo = _r(700 + (1_000 - 700) * t + c.amount(0, 2_000, 100) * (0.5 + t / 2), 100)
    elif crop == "आलू":
        lo = _r(500 + (900 - 500) * t + c.amount(0, 800, 100) * (0.5 + t / 2), 100)
    else:
        lo = _r(_interp(c.year, {2012: 3_000, 2016: 3_700, 2020: 4_500, 2024: 5_500, 2026: 6_100}) - c.amount(0, 300, 100), 100)
    hi = lo + c.pick([200, 300, 300, 500])
    q = c.pick([10, 12, 15, 20, 25, 30, 40, 50])
    qn = Num("count", q, "क्विंटल")
    addr = _farmer_addr(c)
    ask = c.money(hi + c.pick([0, 0, 50, 100]), type="price", role="offered", unit="per_quintal")
    bid_v = lo + c.pick([0, 50, 100])
    c.say("farmer", "{hon}, आज {crop} का क्या [भाव|rate] [गया|चल रहा है]?", crop=crop)
    c.say("trader", "आज {crop} {r} [के बीच|तक] [गया है|बिक रहा है], [माल देख के|quality पे] [बताएँगे|लगेगा]।",
          crop=crop, r=c.money(lo=lo, hi=hi, type="price", unit="per_quintal"))
    c.say("farmer", "[देख लो|ये देखो], [एकदम बढ़िया|बिलकुल सूखा] माल है, {qn} <लाया|लाई> हूँ। " + _rate(c, "ask", ask.value) + " [रुपये|का] क्विंटल [से कम नहीं|चाहिए]।",
          qn=qn, ask=ask)
    accept = c.chance(0.4)
    bid = c.money(bid_v, type="price", role="final" if accept else "countered", unit="per_quintal")
    c.say("trader", "" + _rate(c, "ask", ask.value) + " [नहीं होगा|नहीं बनता] {addr}, [छोटा माल मिला हुआ है|थोड़ी मिट्टी है]। " + _rate(c, "bid", bid_v) + " [लगा <देता|देती> हूँ|दे <दूँगा|दूँगी>]।",
          ask=ask, addr=addr, bid=bid)
    if accept:
        final = bid
        c.say("farmer", "[चलो ठीक है|अच्छा], " + _rate(c, "final", final.value) + " [ही सही|लगा दो], [पर पैसा आज चाहिए|पर पैसा अभी]।", final=final)
        total_v = final.value * q
        approx = c.chance(0.5)
        total = c.money(_r(total_v, 1_000) if approx else total_v, type="total", approx=approx)
        part = c.money(_r(total_v * c.pick([0.4, 0.5, 0.6]), 1_000), type="part_payment", role="final")
        c.say("trader", "{qn} का {total!} [बनता है|हुआ]। अभी {part} [नकद ले लो|ले जाओ], बाकी {date} तक [दे <दूँगा|दूँगी>|खाते में डाल <दूँगा|दूँगी>]।",
              qn=qn, total=total, part=part, date=Num("date", c.pick([5, 10, 15, 20, 25])))
        c.say("farmer", "[ठीक है|चलो] {hon}, [पर|] [टाइम पे|पक्का] [दे देना|डाल देना]।")
        c.final(part)
    else:
        final = c.money(min(bid_v + c.pick([50, 100]), ask.value - 50), type="price", role="final", unit="per_quintal")
        c.say("farmer", "[नहीं|अरे] {hon}, " + _rate(c, "final", final.value) + " [कर दो|लगाओ], नहीं तो [दूसरे आढ़ती के पास|बगल वाली दुकान पे] [जा <रहा|रही> हूँ|ले <जाता|जाती> हूँ]।",
              final=final)
        total = c.money(final.value * q, type="total")
        c.say("trader", "[अच्छा चलो|ठीक है], " + _rate(c, "final", final.value) + " [पक्का|लगा दिया]। {qn} का {total!} [बनता है|हुआ]।",
              final=final, qn=qn, total=total)
        c.say("farmer", "पैसे कब [दोगे|मिलेंगे]?")
        c.say("trader", "{days} में [पूरा हिसाब कर <दूँगा|दूँगी>|पेमेंट हो जाएगा], [चिंता मत करो|फ़िकर नहीं] {addr}।",
              days=Num("count", c.pick([2, 3, 7, 15]), "दिन"), addr=addr)
        c.final(final)


# ---------------------------------------------------------------- gold_price

@template("gold_price", "gold_buy_01", roles=("customer", "shopkeeper"), years=(2018, 2026))
def gold_buy_01(c):
    """Jeweller quotes 22K rate per 10 g, making % and GST; customer bargains on making."""
    rate24 = _interp(c.year, GOLD_24K) * c.amount(97, 103) / 100
    rate22 = _r(rate24 * 0.916, 100)
    item, grams, of, want = c.pick([("chain", c.pick([8, 10, 12, 15, 20]), "की", "[चाहिए|बनवानी है]"),
                                    ("अंगूठी", c.pick([4, 5, 6]), "की", "[चाहिए|बनवानी है]"),
                                    ("झुमके", c.pick([6, 8, 10]), "के", "[चाहिए|बनवाने हैं]"),
                                    ("कंगन", c.pick([20, 25, 30]), "के", "[चाहिए|बनवाने हैं]")])
    mk = c.pick([10, 12, 14, 15, 18])
    mk_final = mk - c.pick([2, 3])
    metal_v = rate22 * grams // 10
    making = c.money(round(metal_v * mk / 100), type="making_charge")

    def bill(m):
        return metal_v + round(metal_v * m / 100) + round((metal_v + round(metal_v * m / 100)) * 0.03)

    total_v = bill(mk)
    approx = c.chance(0.45)
    total = c.money(_r(total_v, 1_000) if approx else total_v, type="total", role="offered", approx=approx)
    new_v = bill(mk_final)
    new_v -= new_v % 100
    final = c.money(new_v, type="total", role="final")
    rate = c.money(rate22, type="price", unit="per_10g")
    c.say("customer", "{hon}, आज [gold का|सोने का] [rate|भाव] क्या है?")
    if c.chance(0.5):
        c.say("shopkeeper", "{k} का [आज|] {rate:nocur} [रुपये|का] {ten} [चल रहा है|है]।",
              k=Num("count", 22, "carat"), rate=rate, ten=Num("count", 10, "ग्राम"))
    else:
        c.say("shopkeeper", "{k} [आज|] {rate:nocur} [का तोला|रुपये तोला] [चल रहा है|है] {hon}।",
              k=Num("count", 22, "carat"), rate=rate)
    c.say("customer", "[मुझे|] {g} " + of + " {item} " + want + "। making कितना [लगेगा|लोगे]?",
          g=Num("count", grams, "ग्राम"), item=item)
    c.say("shopkeeper", "making {mk} [लगेगा|है], [ऊपर से|और] GST {gst} [अलग|]।",
          mk=Num("percent", mk), gst=Num("percent", 3))
    c.say("customer", "[तो|अच्छा,] total कितना [बनेगा|हुआ]?")
    c.say("shopkeeper", "[सोना|gold] {metal} का, making {making}, GST [मिला के|लगा के] [total|कुल] {total!} [बनेगा|हुआ]।",
          metal=c.money(metal_v, type="metal_value"), making=making, total=total)
    c.say("customer", "{mk:nocur} [बहुत है|ज़्यादा है] {hon}, making {mk2} कर दो, [हमेशा यहीं से लेते हैं|पुराने customer हैं]।",
          mk=Num("percent", mk), mk2=Num("percent", mk_final))
    c.say("shopkeeper", "[चलो|ठीक है], आपके लिए {mk2} [लगा <देता|देती> हूँ|कर <देता|देती> हूँ]। [Round off कर के|सब मिला के] {final!} [दे दीजिए|हो गया]।",
          mk2=Num("percent", mk_final), final=final)
    c.say("customer", "[ठीक है|ok], [card से|UPI से|cash] [दे <देता|देती> हूँ|कर <देता|देती> हूँ]।")
    c.final(final)


@template("gold_price", "gold_exchange_01", roles=("customer", "shopkeeper"), years=(2012, 2026))
def gold_exchange_01(c):
    """Old gold exchange: today's rate, value of old jewellery after purity, new piece, difference to pay."""
    rate24 = _r(_interp(c.year, GOLD_24K) * c.amount(97, 103) / 100, 100)
    grams = c.pick([8, 10, 12, 15, 18, 20, 25])
    carat = c.pick([18, 20, 22, 22])
    ded = c.pick([2, 3, 5])
    old_v = _r(rate24 / 10 * grams * carat / 24 * (100 - ded) / 100, 100)
    old = c.money(old_v, type="exchange_value", role="offered")
    new_v = _r(old_v * c.pick([1.3, 1.5, 1.8, 2.2]), 1_000)
    new = c.money(new_v, type="price")
    diff = c.money(new_v - old_v, type="payment", role="final")
    rate = c.money(rate24, type="price", unit="per_10g")
    thing, change, age = c.pick([
        ("पुराने कंगन", "[बदलवाने हैं|exchange करने हैं]", "[माँ के ज़माने के हैं|बहुत पुराने हैं]"),
        ("पुरानी चेन", "[बदलवानी है|exchange करनी है]", "[माँ के ज़माने की है|बहुत पुरानी है]"),
        ("पुराना सोना", "[बदलवाना है|exchange करना है]", "[माँ के ज़माने का है|बहुत पुराना है]")])
    c.say("customer", "{hon}, {thing} " + change + "। [आज क्या भाव लगाओगे|आज का rate क्या है]?", thing=thing)
    c.say("shopkeeper", "आज [{k24}|पक्के सोने] का भाव {rate:nocur} [का तोला|रुपये तोला] [चल रहा है|है]। [दिखाइए|लाइए], [test कर लेते हैं|मशीन पे check कर लेते हैं]।",
          k24=Num("count", 24, "carat"), rate=rate)
    c.say("customer", "[ये लीजिए|ये देखिए], " + age + "।")
    c.say("shopkeeper", "{g} है, {k} [निकला है|का है]। [घिसाई|मिलावट] का {ded} [कटेगा|काटेंगे], तो पुराने का {old!} [बनता है|मिलेगा]।",
          g=Num("count", grams, "ग्राम"), k=Num("count", carat, "carat"), ded=Num("percent", ded), old=old)
    if c.chance(0.5):
        expect = c.money(_r(old_v * c.pick([1.15, 1.2, 1.25]), 5_000), type="exchange_value", role="countered", approx=True)
        c.say("customer", "[बस?|इतना ही?] [मुझे लगा था|मैंने तो सोचा था] {expect} [तक|] [मिलेगा|बनेगा]।", expect=expect)
        c.say("shopkeeper", "[नहीं|देखिए] {hon}, [पुराने में टाँका होता है|purity कम है], [इससे ज़्यादा नहीं होगा|यही सही rate है]।")
    else:
        silver = c.money(_r(_interp(c.year, SILVER_KG) * c.amount(97, 103) / 100, 500), type="price", unit="per_kg")
        c.say("customer", "[अच्छा,|ठीक है,] और [चाँदी का|silver का] क्या भाव है आज?")
        c.say("shopkeeper", "[चाँदी|silver] {silver:nocur} [रुपये किलो|का किलो] [चल रही है|है]।", silver=silver)
    c.say("customer", "[अच्छा,|ठीक है,] वो नया [set|हार] कितने का है?")
    c.say("shopkeeper", "[वो|नया set] {new} का है, पुराना [कट के|घटा के] {diff!} देने होंगे।", new=new, diff=diff)
    c.say("customer", "[ठीक है|चलिए], {diff:nocur} [card से|UPI से] [कर <देता|देती> हूँ|दे <देता|देती> हूँ]। [बिल|पक्का bill] [दे देना|बना देना]।",
          diff=diff)
    c.final(diff)


# ---------------------------------------------------------------- udhaar_supplier

@template("udhaar_supplier", "udhaar_distributor_01", roles=("supplier", "shopkeeper"), years=(2012, 2026))
def udhaar_distributor_01(c):
    """Distributor salesman collects the old balance; part payment, sometimes a new order; running balance."""
    scale = _interp(c.year, PRICE_SCALE)
    old_v = _r(c.amount(4_000, 30_000, 50) * scale, 50)
    old = c.money(old_v, type="balance")
    days = Num("count", c.pick([15, 20, 25, 30, 40]), "दिन")
    c.say("supplier", "[नमस्ते|राम राम] {hon}, [माल लेकर|order लेने] <आया|आई> हूँ। पिछला [हिसाब|बाकी] {old!} [बाकी है|pending है], {days} हो गए।",
          old=old, days=days)
    if c.chance(0.5):
        c.say("shopkeeper", "[हाँ पता है|हाँ {hon}], [इस हफ़्ते|अभी] [बिक्री|sale] [ठंडी|कम] है। [आज का माल कितने का है?|आज क्या लाए हो?]")
        new = c.money(_r(c.amount(2_000, 12_000, 10) * scale, 10), type="price")
        total = c.money(old_v + new.value, type="total")
        c.say("supplier", "आज का [bill|माल] {new} का है। पुराना [मिला के|जोड़ के] total {total!} [हो गया|बनता है]।",
              new=new, total=total)
        paid = c.money(_r(total.value * c.pick([0.4, 0.5, 0.6]), 1_000), type="part_payment", role="final")
        c.say("shopkeeper", "अभी {paid} [ले लो|रख लो], बाकी [अगले हफ़्ते|{date} को] [दे <दूँगा|दूँगी>|कर <दूँगा|दूँगी>]।",
              paid=paid, date=Num("date", c.pick([5, 7, 10, 15])))
        bal = c.money(total.value - paid.value, type="balance", role="mentioned")
        c.final(paid)
    else:
        offer = c.money(_r(old_v * c.pick([0.25, 0.3]), 500), type="part_payment", role="offered")
        ask = c.money(_r(old_v * c.pick([0.6, 0.7]), 500), type="part_payment", role="countered")
        c.say("shopkeeper", "[हाँ पता है|हाँ {hon}], [इस हफ़्ते|अभी] [बिक्री|sale] [ठंडी|कम] है। अभी {offer} [ले जाओ|रख लो], बाकी [अगले चक्कर में|अगली बार] [दे <दूँगा|दूँगी>|कर <दूँगा|दूँगी>]।",
              offer=offer)
        c.say("supplier", "{hon}, [इतने से क्या होगा|ये तो बहुत कम है], कम से कम {ask} [कर दो|दे दो], [company से|ऊपर से] [बहुत pressure है|रोज़ फ़ोन आता है]।",
              ask=ask)
        final_v = c.pick([ask.value, _r((offer.value + ask.value) / 2, 500)])
        paid = c.money(final_v, type="part_payment", role="final")
        if final_v == ask.value:
            c.say("shopkeeper", "[चलो ठीक है|अच्छा {hon}], {paid} [ले लो|दे <देता|देती> हूँ], [UPI कर <देता|देती> हूँ|cash ले लो]।", paid=paid)
        else:
            c.say("shopkeeper", "{ask:nocur} [नहीं है अभी|नहीं हो पाएगा]... {paid} [ले लो|हैं अभी], [बस|इतना ही है]।", ask=ask, paid=paid)
        bal = c.money(old_v - final_v, type="balance", role="mentioned")
        c.final(paid)
    c.say("supplier", "[ठीक है|ok], तो [बाकी|balance] {bal!} [रह गया|बचा]। [मैं|] [लिख <लेता|लेती> हूँ|note कर <लेता|लेती> हूँ], [अगली बार clear कर देना|अगली बार पूरा चाहिए]।",
          bal=bal)
    c.say("shopkeeper", "[हाँ हाँ|पक्का], [हो जाएगा|कर <दूँगा|दूँगी>]।")


@template("udhaar_supplier", "udhaar_khata_01", roles=("customer", "shopkeeper"), years=(2012, 2026))
def udhaar_khata_01(c):
    """Neighbour buys on the khata; shopkeeper reminds the old balance; part payment and running balance."""
    scale = _interp(c.year, PRICE_SCALE)
    old_v = _r(c.amount(800, 6_000, 10) * scale, 10)
    new_v = _r(c.amount(150, 1_200, 10) * scale, 10)
    old = c.money(old_v, type="balance")
    new = c.money(new_v, type="price")
    total = c.money(old_v + new_v, type="total")
    c.say("customer", "{hon}, [आटा, दाल और तेल|ये सामान] [दे दो|पैक कर दो], [खाते में लिख लेना|हिसाब में लिख दो]।")
    c.say("shopkeeper", "{hon}, पहले वाला ही {old!} [हो गया है|बाकी है], {m} से [नहीं आया|पड़ा है]।",
          old=old, m=Num("count", c.pick([2, 3]), "महीने") if c.chance(0.5) else Num("count", 1.5, "महीने"))
    c.say("customer", "[हाँ, पता है|हाँ हाँ], [salary|पगार] {date} को [आएगी|आने वाली है]। आज का कितना हुआ?",
          date=Num("date", c.pick([1, 5, 7, 10])))
    c.say("shopkeeper", "[आज का|ये सामान] {new} का है, तो total {total!} [हो जाएगा|बनेगा]।", new=new, total=total)
    if c.chance(0.6):
        paid = c.money(_r(total.value * c.pick([0.3, 0.4, 0.5]), 100), type="part_payment", role="final")
        bal = c.money(total.value - paid.value, type="balance")
        c.say("customer", "अभी {paid} [ले लो|दे <देता|देती> हूँ], बाकी [salary आने पे|अगले हफ़्ते]।", paid=paid)
        c.say("shopkeeper", "[ठीक है|चलो], तो {bal} [बाकी रहे|रह गए]। [पर|और] [अगली बार|इस बार] [पूरा|हिसाब] [clear कर देना|साफ़ कर देना]।",
              bal=bal)
        c.say("customer", "[पक्का|हाँ {hon}], {date} तक [पूरा कर <दूँगा|दूँगी>|हिसाब साफ़]।", date=Num("date", c.pick([10, 12, 15])))
        c.final(paid)
    else:
        c.say("customer", "अभी [पैसे नहीं हैं|हाथ तंग है] {hon}, [salary आते ही|पगार मिलते ही] [पूरा दे <दूँगा|दूँगी>|सब clear]।")
        limit = c.money(_r(total.value * 1.2, 1_000), type="credit_limit")
        c.say("shopkeeper", "[देखो|ठीक है], [लिख <रहा|रही> हूँ|लिख दिया], पर {limit} से ऊपर [उधार नहीं दे <पाऊँगा|पाऊँगी>|नहीं चलेगा]।", limit=limit)
        c.say("customer", "[हाँ हाँ|ठीक है], [समझ <गया|गई>|पता है]।")
        c.final(total)


# ---------------------------------------------------------------- vegetables_kirana

KIRANA_ITEMS = [
    # name, quantity noun, unit label, unit phrase, 2024 price range, quantities
    ("अंडे", "दर्जन", "per_dozen", "[रुपये दर्जन|का दर्जन]", (78, 96), [1, 2, 1.5]),
    ("केले", "दर्जन", "per_dozen", "[रुपये दर्जन|का दर्जन]", (40, 70), [1, 2]),
    ("चीनी", "किलो", "per_kg", "[रुपये किलो|का किलो]", (42, 48), [1, 2, 5]),
    ("चावल", "किलो", "per_kg", "[रुपये किलो|का किलो]", (50, 80), [2, 5]),
    ("प्याज़", "किलो", "per_kg", "[रुपये किलो|का किलो]", (30, 50), [1, 2, 3]),
    ("आलू", "किलो", "per_kg", "[रुपये किलो|का किलो]", (25, 40), [2, 3, 5]),
    ("सरसों का तेल", "पैकेट", "per_piece", "[रुपये पैकेट|का पैकेट]", (150, 190), [1, 2]),
    ("दूध", "पैकेट", "per_piece", "[रुपये पैकेट|का पैकेट]", (28, 34), [2, 3, 4]),
]


@template("vegetables_kirana", "veg_kirana_02", roles=("customer", "shopkeeper"), years=(2012, 2026))
def veg_kirana_02(c):
    """Kirana: several items, one per-unit price questioned, total, rounding off, UPI or cash and no change."""
    scale = _interp(c.year, PRICE_SCALE)
    items = c.rng.sample(KIRANA_ITEMS, 3)
    prices, qtys = [], []
    for name, noun, unit, phrase, (lo, hi), qs in items:
        p = max(5, _r(c.amount(lo, hi) * scale, 2))
        prices.append(p)
        qtys.append(c.pick(qs))
    total_v = sum(round(p * q) for p, q in zip(prices, qtys))
    n = [Num("count", q, it[1]) for q, it in zip(qtys, items)]
    c.say("customer", "{hon}, {n0} {i0}, {n1} {i1} और {n2} {i2} [दे दो|दे देना]।",
          n0=n[0], i0=items[0][0], n1=n[1], i1=items[1][0], n2=n[2], i2=items[2][0])
    p1 = c.money(prices[0], type="price", role="mentioned", unit=items[0][2])
    c.say("shopkeeper", "[हाँ जी|अभी लो], [और कुछ?|और?]")
    c.say("customer", "[बस|बस इतना ही]। [और|अच्छा,] {i0} [कैसे दिए|किस भाव दिए]?", i0=items[0][0])
    c.say("shopkeeper", "{p1:nocur} " + items[0][3] + "।", p1=p1)
    total = c.money(total_v, type="total", role="offered")
    if c.chance(0.5) and prices[0] > 15:
        prev = c.money(prices[0] - c.pick([4, 6, 10]), type="price", unit=items[0][2])
        c.say("customer", "[पिछले हफ़्ते तो|कल तक तो] {prev:nocur} था!", prev=prev)
        c.say("shopkeeper", "[मंडी में ही|ऊपर से ही] [महँगा हो गया है|rate बढ़ गया है] {hon}, [क्या करें|हम क्या करें]। [सब मिला के|कुल] {total!} [हुए|बने]।",
              total=total)
    else:
        c.say("customer", "[अच्छा,|ठीक है,] [सब मिला के कितना हुआ?|total कितना हुआ?]")
        c.say("shopkeeper", "[सब मिला के|कुल] {total!} [हुए|बने]।", total=total)
    drop_v = total_v % 10 or (total_v % 50 if c.chance(0.5) else 0)
    if drop_v and c.chance(0.6):
        drop = c.money(drop_v, type="discount", role="offered")
        rounded = c.money(total_v - drop_v, type="total", role="final")
        c.say("customer", "{drop:cur} छोड़ दो {hon}, {rounded} [ले लो|लगा लो]।", drop=drop, rounded=rounded)
        c.say("shopkeeper", "[अच्छा ठीक है|चलो], [ले आओ|दे दो]। [UPI करोगे या cash?|cash या UPI?]")
        c.say("customer", "[UPI कर <देता|देती> हूँ|scanner दिखाओ]... [भेज दिए|हो गया], [check कर लो|देख लो]।")
        c.final(rounded)
        return
    c.final(total)
    notes = [v for v in (100, 200, 500, 2_000) if v > total_v and (v != 2_000 or 2016 < c.year < 2024)]
    if not notes:
        c.say("customer", "[UPI चलेगा?|Paytm ले लोगे?]")
        c.say("shopkeeper", "[हाँ हाँ|हाँ जी], [scanner वहाँ लगा है|QR ये रहा]।")
        return
    note_v = notes[0]
    note = c.money(note_v, type="paid")
    c.say("customer", "{note:nocur} का नोट है।", note=note)
    if c.chance(0.5):
        c.say("shopkeeper", "[अरे,|] छुट्टा नहीं है {hon}। [UPI कर दो ना|PhonePe कर दो]?")
        c.say("customer", "[ठीक है|ok], [scanner दिखाओ|QR कहाँ है]... {total} [भेज दिए|कर दिए]।", total=total)
    else:
        change = c.money(note_v - total_v, type="change")
        c.say("shopkeeper", "[रुको|रुकिए]... [ये लो|लो जी], {change} [वापस|]।", change=change)
