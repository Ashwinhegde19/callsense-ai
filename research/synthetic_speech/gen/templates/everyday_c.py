"""Everyday money talk, part C: auto/taxi, food delivery and e-commerce, rent, domestic wages,
recharge and bills, school and hospital fees (spec/everyday_scenarios.md §2-9)."""

from dsl import Num, template


def _scale(year: int, floor: float) -> float:
    """Price level of a year relative to 2026 (floor in 2012), as in examples.py."""
    return floor + (1 - floor) * (year - 2012) / 14


def _r(x: float, step: int) -> int:
    """Round to a multiple of step, never below step."""
    return max(step, int(round(x / step)) * step)


def _notes(year: int) -> list[int]:
    """Banknotes in use: ₹1,000 until Nov 2016, ₹200 from 2017, ₹2,000 2017-2023."""
    if year <= 2016:
        return [10, 20, 50, 100, 500, 1000]
    if year <= 2022:
        return [10, 20, 50, 100, 200, 500, 2000]
    return [10, 20, 50, 100, 200, 500]


def _ends_in_9(x: float) -> int:
    """Menu and plan prices end in 9: 289, 349."""
    return max(19, _r(x, 10) - 1)


def _sir(c, role: str) -> str:
    """How a customer addresses an agent or counter staff (the generic {hon} can give अम्मा जी / अंकल)."""
    return c.pick(["sir", "sir", "जी"] if c.speakers[role].gender == "m" else ["madam", "ma'am", "जी"])


def _bhaiya(c, role: str) -> str:
    """How an employer addresses a worker (dsl treats employer as a formal role, giving sir/madam)."""
    return c.pick(["भैया", "भाई साहब", "भैया जी"] if c.speakers[role].gender == "m" else ["दीदी", "बहन जी", c.name(role)])


def _say_key(c, speaker: str, markup: str, **slots) -> bool:
    """c.say, and report whether the builder added a read-back or repeat request after it."""
    before = len(c.turns)
    c.say(speaker, markup, **slots)
    return len(c.turns) - before > 1


def _phone(c) -> str:
    return str(c.pick([6, 7, 8, 9])) + "".join(str(c.amount(0, 9)) for _ in range(9))


# ---------------------------------------------------------------- auto / taxi

@template("auto_taxi", "auto_taxi_01", roles=("customer", "driver"), years=(2012, 2026),
          personas={"driver": {"gender": "m"}})
def auto_taxi_01(c):
    """Street auto: either a fixed fare (meter 'broken') bargained down, or meter plus an extra."""
    place = c.pick(["station", "bus stand", "सदर बाज़ार", "civil hospital", "metro station", "कॉलेज", "airport"])
    km = c.pick([3, 4, 5, 6, 7, 8, 10, 12])
    s = _scale(c.year, 0.5)
    rate = max(5, round(c.amount(11, 18) * s))
    minimum = max(10, round(c.pick([25, 30, 30, 35, 40]) * s))
    meter_est = _r(minimum + rate * (km - 1.5), 10)

    if c.chance(0.55):
        # Fixed fare: driver quotes high, passenger counters near the meter fare.
        ask = c.money(max(meter_est + 20, _r(meter_est * c.pick([1.3, 1.4, 1.5, 1.6]), 10)),
                      type="fare", role="offered")
        counter = c.money(meter_est - (c.pick([0, 10]) if meter_est >= 80 else 0), type="fare", role="countered")
        mid = _r((counter.value + ask.value) / 2, 10)
        fin = mid if counter.value < mid < ask.value and c.chance(0.6) else counter.value
        final = c.money(fin, type="fare", role="final")
        c.say("customer", "[{hon}|अरे {hon}], {place} [चलोगे|चलना है]? meter से [चलो|चलोगे]?", place=place)
        c.say("driver", "meter [खराब है|नहीं चल रहा|बंद है] {hon}, {ask} [लगेगा|लगेंगे]।", ask=ask)
        if c.chance(0.5):
            lo = _r(meter_est * 0.8, 10)
            usual = c.money(lo=lo, hi=lo + c.pick([10, 20, 30]), type="fare")
            if lo % 100 == 0 and c.chance(0.5):
                usual = c.money(lo=lo, hi=lo + 100 if lo >= 200 else lo + lo // 2, type="fare")
            c.say("customer", "{ask:nocur}? [इतना?|ये तो बहुत है!] मैं रोज़ {usual} में <जाता|जाती> हूँ। {counter} दे <दूँगा|दूँगी>।",
                  ask=ask, usual=usual, counter=counter)
        else:
            c.say("customer", "{ask:nocur}? [इतना तो meter में भी नहीं बनता|ये तो बहुत ज़्यादा है]! {km} ही तो है, {counter} [ले लेना|दे <दूँगा|दूँगी>]।",
                  ask=ask, km=Num("count", km, "किलोमीटर"), counter=counter)
        if fin == counter.value:
            c.say("driver", "[चलो|अच्छा] बैठो, {final:nocur} ही दे देना।", final=final)
        else:
            c.say("driver", "{counter:nocur} में नहीं [पड़ता|होगा] {hon}, [वापस खाली आना पड़ेगा|उधर traffic बहुत है]। {final!} दे देना, [बस|last]।",
                  counter=counter, final=final)
        c.say("customer", "[ठीक है|चलो ठीक है], [चलो|जल्दी चलो]।")
        c.say("driver", "[लो जी,|] [आ गया|पहुँच गए] {place}।", place=place)
        note = next(n for n in _notes(c.year) if n > fin)
        paid = c.money(note, type="paid")
        change = c.money(note - fin, type="change")
        c.say("customer", "[बस यहीं रोक दो|यहीं side में लगा दो]। ये लो, {paid:nocur} [का नोट है|हैं]।", paid=paid)
        if change.value <= 20 and change.value * 3 <= fin and c.chance(0.5):
            tip = c.money(change.value, type="tip", role="mentioned")
            c.say("driver", "{hon}, [छुट्टा नहीं है|खुले नहीं हैं]... [UPI कर दो?|<देखता|देखती> हूँ]")
            c.say("customer", "[अच्छा रहने दो|चलो कोई बात नहीं], {tip} रख लो।", tip=tip)
        else:
            c.say("driver", "[हाँ,|ये लो,] {change} [वापस|लो], [गिन लो|देख लो]।", change=change)
        c.final(final)
    else:
        # Meter plus an extra: the driver asks for something on top of the meter.
        ask = c.money(_r(c.pick([20, 30, 40, 50]) * s, 10), type="extra", role="offered")
        counter_v = ask.value - 10 if ask.value > 10 else None
        c.say("customer", "{hon}, {place} [चलोगे|चलना है]? meter से?", place=place)
        night = c.chance(0.5)
        if night:
            c.say("driver", "meter से चलेंगे, पर {time} के बाद {ask} ऊपर [लगेगा|देना पड़ेगा]।",
                  time=Num("time", c.pick([10, (10, True), 11, (11, True)])), ask=ask)
        else:
            c.say("driver", "meter से [चलेंगे|चलो], पर [वापस खाली आना है|उधर से सवारी नहीं मिलती], meter से {ask} ऊपर [देना|दे देना]।",
                  ask=ask)
        if counter_v:
            counter = c.money(counter_v, type="extra", role="countered")
            c.say("customer", "{ask:nocur} [ज़्यादा है|बहुत है], {counter:nocur} ऊपर दे <दूँगा|दूँगी>, [चलना है तो चलो।|ठीक है?]",
                  ask=ask, counter=counter)
            extra_v = c.pick([counter_v, ask.value])
            extra = c.money(extra_v, type="extra", role="final")
            if extra_v == counter_v:
                c.say("driver", "[ठीक है|चलो], बैठो।")
                c.say("customer", "[चलो|हाँ, चलो]।")
            else:
                c.say("driver", "{extra:nocur} से कम नहीं [होगा|जाएगा] {hon}, [सबका यही rate है|रात है]।", extra=extra)
                c.say("customer", "[अच्छा ठीक है|चलो ठीक है], चलो।")
        else:
            extra_v = ask.value
            c.say("customer", "[ठीक है, चलो|चलो ठीक है]।")
        meter = c.money(max(minimum, round(meter_est * c.pick([0.9, 1.0, 1.1])) + c.amount(-4, 4)), type="fare")
        total = c.money(meter.value + extra_v, type="fare", role="final")
        c.say("driver", "[लो जी|पहुँच गए], meter में {meter} आया, [ऊपर का|और] {extra:nocur} [मिलाकर|], {total!} [हुए|दे दो]।",
              meter=meter, extra=c.money(extra_v, type="extra", role="final"), total=total)
        c.say("customer", "[ये लो|लो], [गिन लो|पूरे हैं]।")
        c.final(total)


@template("auto_taxi", "auto_taxi_02", roles=("customer", "agent"), years=(2015, 2026))
def auto_taxi_02(c):
    """App cab support: charged more than the booking estimate; waiting charge reversed, night/toll stays."""
    app = c.pick(["Ola", "Uber", "Rapido"] if c.year >= 2019 else ["Ola", "Uber"])
    s = _scale(c.year, 0.65)
    est = c.money(max(60, round(c.amount(180, 650) * s)), type="fare", role="mentioned")
    waiting = c.money(c.pick([24, 30, 36, 45, 60, 75]), type="waiting_charge")
    kind = c.pick(["night charge", "toll"])
    second = c.money(round(est.value * c.pick([0.2, 0.25])) if kind == "night charge"
                     else c.pick([45, 65, 85, 110, 150]), type="night_charge" if kind == "night charge" else "toll")
    charged = c.money(est.value + waiting.value + second.value, type="fare")
    c.say("agent", "[Thank you for calling|नमस्ते] {app} [customer support|support], मैं {aname} बोल <रहा|रही> हूँ। [बताइए|How can I help you] {hon}?",
          app=app, aname=c.name("agent"))
    c.say("customer", "{sir}, कल रात की ride का [issue|problem] है। booking के time {est} दिखा रहा था, और [account से|card से] {charged!} [कट गए|cut हो गए]।",
          sir=_sir(c, "agent"), est=est, charged=charged)
    c.say("agent", "[Sorry for the inconvenience|असुविधा के लिए माफ़ी] {hon}. [Please hold|ज़रा line पर रहिए], मैं [details check कर|देख] <रहा|रही> हूँ... ride {time} की थी ना?",
          time=Num("time", c.pick([(11, True), 12, (12, True), (1, True), 2])))
    c.say("customer", "हाँ, [रात को|late] ही थी।")
    if kind == "night charge":
        c.say("agent", "उस time night charge लगता है {hon}, {second} night charge और {waiting} waiting charge [add हुआ है|लगा है], [इसलिए fare ज़्यादा आया|इसलिए amount बढ़ गया]।",
              second=second, waiting=waiting)
    else:
        c.say("agent", "route में toll था {hon}, {second} toll और {waiting} waiting charge [add हुआ है|लगा है], [इसलिए fare ज़्यादा आया|इसलिए amount बढ़ गया]।",
              second=second, waiting=waiting)
    c.say("customer", "waiting [कैसी|किस बात की]? driver खुद [late आया|देर से आया], मैं तो [पहले से नीचे|गेट पर] <खड़ा था|खड़ी थी>।")
    c.say("agent", "<समझ गया|समझ गई> {hon}. GPS में भी [driver late दिख रहा है|pickup पर देर से पहुँचा है], तो waiting charge [reverse कर <देता|देती> हूँ|मैं वापस करवा <देता|देती> हूँ]। {kind} तो [policy के हिसाब से|as per policy] लगेगा।",
          kind=kind)
    refund = c.money(waiting.value, type="refund", role="final")
    if c.chance(0.4):
        coupon = c.money(c.pick([50, 75, 100]), type="coupon")
        c.say("customer", "और {kind}? app पर पहले [क्यों नहीं दिखाया|बताया ही नहीं]!", kind=kind)
        c.say("agent", "[Ok {hon}|ठीक है {hon}], [इस बार के लिए|as a one-time courtesy] {coupon} का coupon [add कर <देता|देती> हूँ|भी दे <रहा|रही> हूँ], next ride पर use कर लीजिए।",
              coupon=coupon)
    c.say("customer", "[ठीक है|ok]. तो [total|कुल] कितना वापस आएगा?")
    noun = c.pick(["working days", "दिन"])
    c.say("agent", "{refund!} [refund होगा|वापस आएँगे] {hon}, {days} में [original payment mode|account] में आ जाएगा।",
          refund=refund, days=Num("count", c.pick([3, 5, 7]), noun))
    c.say("customer", "[ठीक है|ok], [thank you|धन्यवाद]।")
    c.final(refund)


# ---------------------------------------------------------------- food delivery / e-commerce

@template("food_ecommerce", "food_ecommerce_01", roles=("customer", "agent"), years=(2016, 2026))
def food_ecommerce_01(c):
    """Food app support: an item missing; agent refunds the item, customer wants the fees back too."""
    app = c.pick(["Swiggy", "Zomato"])
    s = _scale(c.year, 0.6)
    item, verb, (lo, hi) = c.pick([("गुलाब जामुन", "आए", (60, 120)), ("raita", "आया", (40, 80)),
                                   ("cold drink", "आई", (40, 99)), ("paneer tikka", "आया", (180, 320)),
                                   ("fries", "आए", (90, 150)), ("dal makhani", "आई", (160, 280))])
    main = _ends_in_9(c.amount(149, 449) * s)
    missing = c.money(_ends_in_9(c.amount(lo, hi) * s), type="price", role="offered")
    delivery = c.money(c.pick([20, 25, 30, 35, 40, 49]), type="delivery_fee")
    pf_v = {2023: [6], 2024: [6, 7, 10], 2025: [10, 12, 14, 15], 2026: [15, 17, 18]}.get(c.year)
    pf = c.money(c.pick(pf_v), type="platform_fee") if pf_v else None
    total = c.money(main + missing.value + delivery.value + (pf.value if pf else 0), type="order_total")
    c.say("agent", "[Hello|नमस्ते], {app} support से {aname} बोल <रहा|रही> हूँ, [बताइए|how may I help you] {hon}?",
          app=app, aname=c.name("agent"))
    c.say("customer", "{sir}, मैंने अभी [order किया था|खाना मँगवाया था], {total} का, उसमें {item} [{verb} ही नहीं|missing है]।",
          sir=_sir(c, "agent"), total=total, item=item, verb=verb)
    c.say("agent", "[Sorry {hon}|माफ़ी चाहते हैं {hon}]. [registered mobile number confirm कर दीजिए|अपना registered number बता दीजिए]?")
    c.say("customer", "[हाँ,|] {phone}।", phone=Num("phone", _phone(c)))
    c.say("agent", "Thank you. [मैं देख <रहा|रही> हूँ|हाँ, दिख रहा है]... {item} का {missing!} था, वो मैं refund [initiate कर <देता|देती> हूँ|कर <रहा|रही> हूँ]।",
          item=item, missing=missing)
    ask = c.money(missing.value + delivery.value + (pf.value if pf else 0), type="refund", role="countered")
    if pf:
        c.say("customer", "बस {missing:nocur}? [खाना भी late आया|delivery भी late थी], {delivery} delivery [का|charge] और {pf} platform fee भी [लिया था|काटा]। [पूरा|कम से कम] {ask} [वापस करो|refund करो]।",
              missing=missing, delivery=delivery, pf=pf, ask=ask)
    else:
        c.say("customer", "बस {missing:nocur}? [खाना भी late आया|delivery भी late थी], {delivery} delivery charge भी [लिया था|अलग से लिया]। [पूरा|कम से कम] {ask} [वापस करो|refund करो]।",
              missing=missing, delivery=delivery, ask=ask)
    days = Num("count", c.pick([3, 5, 7]), c.pick(["working days", "दिन"]))
    if c.chance(0.45):
        final = c.money(ask.value, type="refund", role="final")
        c.say("agent", "[ठीक है {hon}|Sure {hon}], [इस बार के लिए|as a goodwill gesture] {final!} का पूरा refund कर <देता|देती> हूँ।", final=final)
        c.say("customer", "[ठीक है|ok], [पर|] [wallet में नहीं|app wallet में मत डालना], [account में|original mode में] चाहिए।")
        c.say("agent", "जी {hon}, [original payment mode में|source account में] {days} में आ जाएगा।", days=days)
    else:
        final = c.money(missing.value, type="refund", role="final")
        coupon = c.money(c.pick([50, 75, 100, 150]), type="coupon")
        c.say("agent", "{hon}, delivery fee [refundable नहीं है|refund नहीं हो सकती], [लेकिन|पर] {coupon} का coupon [दे <सकता|सकती> हूँ|add कर <देता|देती> हूँ] next order के लिए।",
              coupon=coupon)
        c.say("customer", "[चलो ठीक है|हम्म, ठीक है], [पर|] refund [account में|original mode में] चाहिए, wallet में नहीं।")
        c.say("agent", "जी {hon}, {final!} [आपके|] [original payment mode|bank account] में {days} में आ जाएगा।", final=final, days=days)
    c.final(final)


@template("food_ecommerce", "food_ecommerce_02", roles=("customer", "delivery"), years=(2013, 2026),
          personas={"delivery": {"gender": "m"}})
def food_ecommerce_02(c):
    """E-commerce COD at the door: COD fee surprise, cash with change or UPI, delivery OTP."""
    apps = ["Flipkart", "Amazon", "Myntra"] + (["Meesho"] if c.year >= 2019 else [])
    app = c.pick(apps)
    s = _scale(c.year, 0.7)
    price = _ends_in_9(c.amount(199, 1899) * s)
    fee_v = c.pick([0, 0, 5, 10, 20, 49])
    amt = c.money(price + fee_v, type="cod_amount", role="final")
    c.say("delivery", "{hon}, {app} से parcel है, [{cname} जी?|] COD है, {amt!} [देने हैं|हुए]।",
          app=app, cname=c.name("customer"), amt=amt)
    if fee_v:
        shown = c.money(price, type="price")
        fee = c.money(fee_v, type="cod_fee")
        c.say("customer", "{amt:nocur}? app पर तो {shown} [दिखा रहा था|था]।", amt=amt, shown=shown)
        c.say("delivery", "{fee} COD [charge|fee] है {hon}, [bill पर लिखा है|slip पर देख लो]।", fee=fee)
    otp = c.year >= 2019 and c.chance(0.6)
    ask_otp = " [और|] OTP बता दीजिए [delivery confirm करने के लिए|]।" if otp else ""
    if fee_v and c.year >= 2017 and c.chance(0.45):
        c.say("customer", "[अच्छा,|] [UPI|PhonePe|GPay] [चलेगा|ले लोगे]?")
        c.say("delivery", "हाँ {hon}, [QR scan कर लो|ये QR है, scan कर लो]।")
        c.say("customer", "[भेज दिया|done], {amt} [गए|भेजे], [check करो|देख लो]।", amt=amt)
        c.say("delivery", "[हाँ आ गया|received] {hon}।" + ask_otp)
    else:
        notes = [n for n in _notes(c.year) if n >= 100]
        note = next((n for n in notes if n > amt.value), None)
        paid_v = note if note else (amt.value // 500 + 1) * 500
        paid = c.money(paid_v, type="paid")
        change = c.money(paid_v - amt.value, type="change")
        c.say("customer", "[अच्छा ठीक है,|रुको,] {paid:nocur} [दे <रहा|रही> हूँ|ले लो], [छुट्टा है?|खुले हैं?]", paid=paid)
        c.say("delivery", "[हाँ,|हैं,] {change} [वापस|लो], [गिन लो|check कर लो]।" + ask_otp, change=change)
    if otp:
        code = "".join(str(c.amount(0, 9)) for _ in range(c.pick([4, 6])))
        c.say("customer", "[हाँ,|] {otp}।", otp=Num("otp", code))
    else:
        c.say("customer", "[ठीक है|ok], [thank you|धन्यवाद]।")
    c.say("delivery", "[Thank you {hon}|धन्यवाद {hon}], rating [दे देना|ज़रूर देना]।")
    c.final(amt)


# ---------------------------------------------------------------- rent / deposit

RENT_CITIES = {  # 2026 rent range for a small flat, deposit in months (spec §4)
    "Bengaluru": ((18_000, 45_000), (6, 10)), "Mumbai": ((22_000, 60_000), (3, 6)),
    "Pune": ((14_000, 32_000), (3, 6)), "Gurgaon": ((18_000, 45_000), (2, 3)),
    "Delhi": ((14_000, 35_000), (2, 3)), "Hyderabad": ((14_000, 32_000), (2, 4)),
}


@template("rent_deposit", "rent_deposit_01", roles=("tenant", "broker"), years=(2012, 2026))
def rent_deposit_01(c):
    """Broker quotes rent and deposit (months x rent); tenant bargains rent and deposit months."""
    city = c.pick(list(RENT_CITIES))
    (lo, hi), (mlo, mhi) = RENT_CITIES[city]
    s = _scale(c.year, 0.55)
    rent_v = _r(c.amount(lo, hi) * s, 500)
    months = c.amount(mlo, mhi)
    rent = c.money(rent_v, type="rent", role="offered", unit="per_month")
    deposit = c.money(rent_v * months, type="deposit", role="offered")
    counter_v = rent_v - _r(rent_v * c.pick([0.08, 0.1, 0.15]), 500)
    counter = c.money(counter_v, type="rent", role="countered", unit="per_month")
    mid = _r((rent_v + counter_v) / 2, 500)
    fin_rent = mid if counter_v < mid < rent_v and c.chance(0.6) else counter_v
    final_rent = c.money(fin_rent, type="rent", role="final", unit="per_month")
    cmonths = months - c.pick([1, 2]) if months > mlo else None
    if cmonths is not None:
        cmonths = max(mlo, cmonths)
    fmonths = c.pick([cmonths, months - 1]) if cmonths is not None else months
    final_dep = c.money(fin_rent * fmonths, type="deposit", role="final")
    extra = c.pick(["maint", "brok", "none"])
    place = c.pick(["park के सामने वाला", "corner वाला", "main road वाला", "society वाला"])

    c.say("tenant", "[Hello|नमस्ते] {hon}, वो {place} flat [देखा था|आपने दिखाया था], उसका [final|] rent कितना है?", place=place)
    if extra == "maint":
        maint = c.money(_r(c.pick([1500, 2000, 2500, 3000, 3500]) * s, 500), type="maintenance",
                        unit="per_month", approx=True)
        c.say("broker", "rent {rent!} [है|महीना], maintenance {maint} [अलग से|extra], और deposit {months} का [लगेगा|है]।",
              rent=rent, maint=maint, months=Num("duration", months, "महीने"))
    else:
        c.say("broker", "[{city} में इस area का यही rate है,|] rent {rent!} [है|महीना], और deposit {months} का [लगेगा|है]।",
              city=city, rent=rent, months=Num("duration", months, "महीने"))
    if cmonths is not None:
        c.say("tenant", "{months} का deposit? मतलब {deposit}! [बहुत ज़्यादा है|इतना कौन देता है]। rent {counter} कर दो और deposit {cmonths} का।",
              months=Num("duration", months, "महीने"), deposit=deposit, counter=counter,
              cmonths=Num("duration", cmonths, "महीने"))
    else:
        c.say("tenant", "deposit [तो ठीक है|चलो ठीक है], मतलब {deposit}। पर rent [थोड़ा ज़्यादा है|ज़्यादा है], {counter} कर दो।",
              deposit=deposit, counter=counter)
    if fin_rent == counter_v:
        c.say("broker", "[चलिए|ठीक है], {final_rent} पर owner को मना <लूँगा|लूँगी>। deposit {fm} का, मतलब {final_dep!}।",
              final_rent=final_rent, fm=Num("duration", fmonths, "महीने"), final_dep=final_dep)
    else:
        c.say("broker", "{counter:nocur} पर owner नहीं [मानेंगे|मानेगा] {hon}। {final_rent} [तक|में] करवा <देता|देती> हूँ, deposit {fm} का, मतलब {final_dep!}।",
              counter=counter, final_rent=final_rent, fm=Num("duration", fmonths, "महीने"), final_dep=final_dep)
    if extra == "brok":
        brok = c.money(fin_rent, type="brokerage")
        c.say("tenant", "[ठीक है|चलो ठीक है]. और आपकी brokerage?")
        c.say("broker", "brokerage [महीने भर का rent|पूरे महीने का rent] होती है, {brok}।", brok=brok)
    c.say("tenant", "[ठीक है|ok], {date} [तक|को] token [दे <दूँगा|दूँगी>|भेज <दूँगा|दूँगी>], agreement [बनवा लीजिए|ready रखिए]।",
          date=Num("date", c.pick([1, 3, 5, 7, 10, 15])))
    c.final(final_rent)


@template("rent_deposit", "rent_deposit_02", roles=("tenant", "landlord"), years=(2012, 2026))
def rent_deposit_02(c):
    """Move-out: landlord deducts painting and an unpaid electricity bill from the deposit; tenant disputes."""
    s = _scale(c.year, 0.55)
    rent_v = _r(c.amount(10_000, 40_000) * s, 500)
    months = c.pick([2, 3, 3, 4, 5, 6])
    deposit = c.money(rent_v * months, type="deposit")
    paint = c.money(min(_r(c.amount(12_000, 30_000) * s, 1000), _r(deposit.value * 0.4, 1000)),
                    type="deduction", role="offered")
    elec = c.money(round(c.amount(600, 3500) * s), type="bill")
    c.say("tenant", "{hon}, मैं {date} को flat खाली कर <रहा|रही> हूँ, deposit का [हिसाब कर दीजिए|क्या करना है]।",
          date=Num("date", c.pick([1, 5, 10, 15, 25, 30])))
    c.say("landlord", "हाँ, deposit {deposit} था ना। उसमें से painting के {paint!} <काटूँगा|काटूँगी>, और बिजली का bill {elec} [बाकी है|pending है]।",
          deposit=deposit, paint=paint, elec=elec)
    c.say("tenant", "बिजली का [ठीक है|सही है], [वो काट लीजिए|वो दे <दूँगा|दूँगी>]। पर painting [तो normal wear and tear है|का तो agreement में कुछ नहीं लिखा], [वो मेरा खर्चा नहीं बनता।|उसके पैसे क्यों?]")
    if c.chance(0.6) and paint.value >= 5000:
        lo = (paint.value // 5000) * 5000
        rng_m = c.money(lo=lo, hi=lo + 5000, type="painting_cost")
        c.say("landlord", "[अरे,|देखो,] आजकल painting में {rng} लग जाता है, [पूरा मैं अपनी जेब से क्यों दूँ|मैं अपनी जेब से क्यों भरूँ]?", rng=rng_m)
        c.say("tenant", "[फिर भी|पर {hon}], [मैंने कोई damage नहीं किया|घर तो बिल्कुल साफ़ छोड़ा है], [थोड़ा तो देखिए|ये ठीक नहीं है]।")
    if c.chance(0.6):
        pf = c.money(_r(paint.value / 2, 500), type="deduction", role="final")
        c.say("landlord", "[चलो ठीक है|अच्छा], painting के {pf!} ही <काटता|काटती> हूँ, बाकी मैं देख <लूँगा|लूँगी>।", pf=pf)
    else:
        pf = c.money(paint.value, type="deduction", role="final")
        c.say("landlord", "[नहीं,|देखो,] painting के {pf} तो [लगेंगे ही|कटेंगे ही], [ये तो rule है|सब यही करते हैं]।", pf=pf)
    refund = c.money(deposit.value - elec.value - pf.value, type="refund", role="final")
    c.say("tenant", "[ठीक है|चलिए], तो [total|कुल] कितना वापस [आएगा|करेंगे]?")
    if c.chance(0.5):
        c.say("landlord", "{deposit:nocur} में से {elec:nocur} और {pf:nocur} [गए|कटे], तो {refund!} [बनते हैं|वापस]।",
              deposit=deposit, elec=elec, pf=pf, refund=refund)
    else:
        c.say("landlord", "{refund!} [बनता है|वापस होगा], [account में|UPI से] डाल <दूँगा|दूँगी>।", refund=refund)
    c.say("tenant", "[ठीक है|ok], [पर|] चाबी [देते ही|देने के बाद] [transfer|पैसे] कर दीजिए [please|]।")
    c.final(refund)


# ---------------------------------------------------------------- domestic wages

@template("domestic_wages", "domestic_wages_01", roles=("employer", "worker"), years=(2012, 2026),
          personas={"worker": {"gender": "f"}})
def domestic_wages_01(c):
    """Maid asks for a yearly hike; employer counters; then an advance or a leave deduction."""
    s = _scale(c.year, 0.5)
    job = c.pick(["झाड़ू-पोछे", "बर्तन-झाड़ू", "खाना बनाने", "बर्तन-कपड़े"])
    wage_v = _r(c.amount(3000, 9000) * s, 500)
    wage = c.money(wage_v, type="wage", unit="per_month")
    hike = c.pick([500, 1000]) if wage_v < 5000 else c.pick([1000, 1500, 2000])
    ask = c.money(wage_v + hike, type="wage", role="offered", unit="per_month")
    counter_v = wage_v + (300 if hike == 500 else hike // 2)
    counter = c.money(counter_v, type="wage", role="countered", unit="per_month")
    mid = _r((counter_v + ask.value) / 2, 100)
    fin = mid if counter_v < mid < ask.value and c.chance(0.5) else counter_v
    final = c.money(fin, type="wage", role="final", unit="per_month")

    c.say("worker", "{hon}, [आपसे|] बात करनी थी... {job} का काम करते [साल हो गया|पूरा साल हो गया]। [पैसे|पगार|तनख्वाह] बढ़ा दो, {ask} कर दो इस महीने से।",
          job=job, ask=ask)
    c.say("employer", "{ask:nocur}? अभी {wage} [दे रहे हैं ना|तो दे रहे हैं], [सीधा इतना|इतना ज़्यादा]? {counter} कर <देता|देती> हूँ।",
          ask=ask, wage=wage, counter=counter)
    if fin == counter_v:
        c.say("worker", "[ठीक है|चलो ठीक है] {hon}, {counter:nocur} ही सही।", counter=counter)
    else:
        c.say("worker", "{counter:nocur} बहुत कम है {hon}, [बाकी घरों में|सब जगह] {final} [मिलता है|दे रहे हैं], [उतना कर दो|इतना तो कर दो]।",
              counter=counter, final=final)
    c.say("employer", "[ठीक है|चलो], {final!} [from next month|अगले महीने से]। [पर time पे आना|पर छुट्टियाँ कम करना]।", final=final)
    branch = c.pick(["advance", "leave", "none"])
    if branch == "advance":
        n = c.pick([2, 4, 5])
        inst_v = _r(c.amount(500, 1500) * s, 500)
        adv = c.money(inst_v * n, type="advance")
        inst = c.money(inst_v, type="deduction", unit="per_month")
        c.say("worker", "[और|हाँ] {hon}, [गाँव जाना है|बच्चे की fees भरनी है], {adv} advance [मिल जाएगा|दे दो]?", adv=adv)
        c.say("employer", "[ठीक है|ले लेना], पर [हर महीने|salary में से] {inst} कटेंगे, {n} तक।",
              inst=inst, n=Num("duration", n, "महीने"))
        c.say("worker", "हाँ {hon}, [ठीक है|काट लेना]।")
    elif branch == "leave":
        days = c.pick([2, 3, 4, 5])
        cut = c.money(_r(wage_v / 30 * days, 10), type="deduction")
        c.say("worker", "[हाँ|जी] {hon}, [पक्का|ठीक है]।")
        c.say("employer", "[और|हाँ,] पिछले महीने {days} छुट्टी [ली थी|की थी], तो इस बार {cut} कटेंगे।",
              days=Num("count", days, "दिन"), cut=cut)
        c.say("worker", "{hon}, [बीमार <था|थी>|गाँव <गया था|गई थी>]... [ठीक है|अगली बार नहीं होगा]।")
    c.final(final)


@template("domestic_wages", "domestic_wages_02", roles=("employer", "worker"), years=(2012, 2026),
          personas={"worker": {"gender": "m"}})
def domestic_wages_02(c):
    """Daily-wage mistri: days needed, per-day rate bargained, total, advance, start time."""
    s = _scale(c.year, 0.45)
    work = c.pick(["painting", "plaster", "tile लगाने", "पुताई", "बाथरूम की मरम्मत"])
    days = c.pick([3, 4, 5, 6, 7, 8, 10])
    rate_v = _r(c.amount(700, 1100) * s, 50)
    rate = c.money(rate_v, type="wage", role="offered", unit="per_day")
    counter_v = rate_v - c.pick([50, 100, 150])
    counter = c.money(counter_v, type="wage", role="countered", unit="per_day")
    mid = _r((rate_v + counter_v) / 2, 50)
    fin = mid if counter_v < mid < rate_v and c.chance(0.5) else c.pick([counter_v, rate_v])
    final = c.money(fin, type="wage", role="final", unit="per_day")
    helper = c.money(_r(c.amount(400, 650) * s, 50), type="wage", unit="per_day") if c.chance(0.35) else None
    total_v = (fin + (helper.value if helper else 0)) * days
    total = c.money(total_v, type="total", role="final")
    adv = c.money(_r(total_v * c.pick([0.2, 0.25, 0.3]), 500), type="advance")

    c.say("employer", "[{bh}|अरे {bh}], घर में {work} का काम है, [कितने दिन लगेंगे|कितना time लगेगा]?", bh=_bhaiya(c, "worker"), work=work)
    if helper:
        c.say("worker", "[जगह देख के|देखना पड़ेगा]... {days} [तो लग जाएँगे|लगेंगे] {hon}। मेरी दिहाड़ी {rate:nocur} रुपये, और helper के {helper:nocur} [रोज़|रुपये रोज़]।",
              days=Num("count", days, "दिन"), rate=rate, helper=helper)
    else:
        c.say("worker", "{days} [तो लग जाएँगे|लगेंगे] {hon}। मेरी दिहाड़ी {rate:nocur} रुपये [रोज़ की|है]।",
              days=Num("count", days, "दिन"), rate=rate)
    c.say("employer", "{rate:nocur}? [बहुत ज़्यादा है|ये तो ज़्यादा है], [यहाँ तो सब|बाकी लोग] {counter:nocur} [में करते हैं|लेते हैं]।",
          rate=rate, counter=counter)
    if fin == counter_v:
        c.say("worker", "[चलो ठीक है|अच्छा] {hon}, {final:nocur} [ही दे देना|कर लेंगे]।", final=final)
    elif fin == rate_v:
        c.say("worker", "{counter:nocur} में नहीं [होगा|पड़ेगा] {hon}, [काम पक्का करेंगे|शिकायत का मौका नहीं देंगे]। {final:nocur} ही [लगेगा|<लूँगा|लूँगी>]।",
              counter=counter, final=final)
    else:
        c.say("worker", "{counter:nocur} [कम है|में नहीं होगा] {hon}... [चलो|ठीक है], {final:nocur} दे देना, [बस|last]।",
              counter=counter, final=final)
    c.say("employer", "[ठीक है|चलो ठीक है]. मतलब {days} का [total|कुल] {total!} [हुआ|बनेगा]।",
          days=Num("count", days, "दिन"), total=total)
    c.say("worker", "हाँ {hon}. [सामान लाने|आने-जाने] के लिए {adv} advance दे दो [आज|अभी], बाकी काम [ख़त्म होने पर|के बाद]।", adv=adv)
    c.say("employer", "[ठीक है|ok], [ले लो|UPI कर <देता|देती> हूँ]। कल सुबह {time} [तक|] आ जाना।",
          time=Num("time", c.pick([8, 9, (8, True), (9, True), 10])))
    c.say("worker", "हाँ {hon}, [time पे|] [आ <जाऊँगा|जाऊँगी>|पहुँच <जाऊँगा|जाऊँगी>]।")
    c.final(total)


# ---------------------------------------------------------------- recharge / bills

def _plans(year: int) -> list[tuple[int, int, float, bool]]:
    """(price, validity days, GB, per day?) by era; prices rose after 2019 and in Jul 2024."""
    if year >= 2024:
        return [(189, 28, 2, False), (299, 28, 1.5, True), (349, 28, 2, True), (449, 28, 3, True), (799, 84, 1.5, True)]
    if year >= 2020:
        return [(155, 28, 2, False), (239, 28, 1.5, True), (299, 28, 2, True), (666, 84, 1.5, True)]
    if year >= 2017:
        return [(149, 28, 1, True), (199, 28, 1.5, True), (399, 84, 1, True), (448, 84, 2, True)]
    return [(98, 28, 1, False), (155, 28, 2, False), (251, 28, 3, False)]


@template("recharge_bills", "recharge_bills_01", roles=("customer", "shopkeeper"), years=(2012, 2026))
def recharge_bills_01(c):
    """Recharge shop: two plans compared (days, GB), one chosen, maybe DTH too, cash or UPI."""
    ops = (["Jio", "Airtel", "Vi"] if c.year >= 2019 else ["Jio", "Airtel", "Vodafone", "Idea"]
           if c.year >= 2016 else ["Airtel", "Vodafone", "Idea", "BSNL"])
    op = c.pick(ops)
    p1, p2 = sorted(c.rng.sample(_plans(c.year), 2))

    def plan_markup(i: int, plan) -> tuple[str, dict]:
        price, d, gb, per_day = plan
        tail = "[रोज़|daily|per day]" if per_day else "total"
        slots = {f"p{i}": c.money(price, type="plan_price"), f"d{i}": Num("count", d, "दिन"),
                 f"g{i}": Num("count", gb, "GB")}
        return f"{{p{i}:nocur}} वाला {{d{i}}} का, {{g{i}}} {tail}", slots

    m1, s1 = plan_markup(1, p1)
    m2, s2 = plan_markup(2, p2)
    c.say("customer", "{hon}, {op} का recharge कर दो।", op=op)
    c.say("shopkeeper", "कौन सा? " + m1 + "; और " + m2 + "।", **s1, **s2)
    chosen_plan = c.pick([p1, p2])
    chosen = c.money(chosen_plan[0], type="plan_price", role="final")
    why = "[data ज़्यादा चलता है|video देखते हैं]" if chosen_plan == p2 else "[ज़्यादा data नहीं चाहिए|बस calling के लिए है]"
    c.say("customer", why + ", {chosen:nocur} वाला कर दो।", chosen=chosen)
    c.say("shopkeeper", "number [बोलो|बताओ]।")
    c.say("customer", "{phone}।", phone=Num("phone", _phone(c)))
    total_v = chosen.value
    if c.chance(0.35):
        dth_name = "Tata Play" if c.year >= 2022 else c.pick(["Tata Sky", "Dish TV"])
        dth = c.money(_ends_in_9(c.amount(150, 350) * _scale(c.year, 0.6)), type="plan_price")
        total_v += dth.value
        total = c.money(total_v, type="total", role="final")
        c.say("shopkeeper", "[हो गया|done], message आया?")
        c.say("customer", "हाँ आ गया। और {dth_name} का भी कर दो, [महीने वाला|monthly pack]।", dth_name=dth_name)
        c.say("shopkeeper", "[उसका|DTH का] {dth} [है|हुआ], [तो|] total {total!} [हुए|दे दो]।", dth=dth, total=total)
    else:
        total = c.money(total_v, type="total", role="final")
        c.say("shopkeeper", "[हो गया|done], message आया? {total!} [हुए|दे दो]।", total=total)
    if c.year >= 2017 and c.chance(0.4):
        c.say("customer", "[Paytm|PhonePe|UPI] [कर <देता|देती> हूँ|से भेज <रहा|रही> हूँ], QR [कहाँ है|दिखाओ]?")
        c.say("shopkeeper", "[ये रहा|वो लगा है], [scan कर लो|सामने]।")
    else:
        note = next((n for n in _notes(c.year) if n > total_v), (total_v // 500 + 1) * 500)
        paid = c.money(note, type="paid")
        change = c.money(note - total_v, type="change")
        c.say("customer", "ये लो, {paid:nocur} [का नोट है|हैं]।", paid=paid)
        c.say("shopkeeper", "[ये लो,|हाँ,] {change} [वापस|लो]।", change=change)
    c.final(total)


LPG_DELHI = {  # 14.2 kg cylinder at the door (rough; spec §7: ₹410 2014 subsidised ... ₹942 2026)
    2012: 410, 2013: 412, 2014: 414, 2015: 606, 2016: 548, 2017: 729, 2018: 820, 2019: 695, 2020: 644,
    2021: 819, 2022: 1053, 2023: 903, 2024: 803, 2025: 853, 2026: 942,
}


@template("recharge_bills", "recharge_bills_02", roles=("parent", "family"), years=(2012, 2026),
          personas={"parent": {"age": "middle"}, "family": {"age": "young"}})
def recharge_bills_02(c):
    """At home: parent and grown child on a high electricity bill, the due date, and the LPG cylinder price."""
    s = _scale(c.year, 0.55)
    addr = "पापा" if c.speakers["parent"].gender == "m" else "मम्मी"
    kid = c.pick(["बेटा", c.name("family")])
    bill = c.money(round(c.amount(900, 4500) * s), type="bill")
    prev = c.money(_r(bill.value * c.pick([0.5, 0.6, 0.7]), 100), type="bill", approx=True)
    lpg = c.money(LPG_DELHI[c.year] + c.amount(-8, 20), type="price")
    tip = c.money(c.pick([20, 30, 50]), type="tip")
    season = c.pick(["[AC|cooler] [पूरे दिन|रात भर] चला है", "[गर्मी में|गर्मी है,] cooler [पूरे दिन|रात भर] चलता है",
                     "[geyser|heater] [रोज़|पूरे दिन] चला है"])
    if _say_key(c, "parent", "[अरे] {kid}, बिजली का bill आया है, इस बार {bill!} आया है।", kid=kid, bill=bill):
        c.say("family", "[इतना?|बाप रे!] पिछली बार तो {prev} [ही था|था बस]!", prev=prev)
    else:
        c.say("family", "{bill:nocur}? पिछली बार तो {prev} [ही था|था बस]!", bill=bill, prev=prev)
    if c.chance(0.5):
        late = c.money(c.pick([50, 100, 150]) if c.year >= 2016 else c.pick([25, 50]), type="late_fee")
        c.say("parent", season + " तो [बढ़ेगा ही|आएगा ही]। {date} last date है, [उसके बाद|late हुआ तो] {late} late fee [लगेगी|लगेगा]।",
              date=Num("date", c.pick([5, 7, 10, 15, 20])), late=late)
    else:
        c.say("parent", season + " तो [बढ़ेगा ही|आएगा ही]। {date} [तक|से पहले] भरना है।",
              date=Num("date", c.pick([5, 7, 10, 15, 20])))
    if c.year >= 2017:
        c.say("family", "[ठीक है|ok] {addr}, मैं [app से|PhonePe से|Paytm से] [अभी भर <देता|देती> हूँ|pay कर <देता|देती> हूँ]।", addr=addr)
    else:
        c.say("family", "[ठीक है|हाँ] {addr}, कल [office जाते time|सुबह] [बिजली घर|counter] पर जमा कर <दूँगा|दूँगी>।", addr=addr)
    c.say("parent", "और cylinder भी [book कर दे|ख़त्म होने वाला है], [पता है|सुना है] अब {lpg!} का हो गया है।", lpg=lpg)
    c.say("family", "{lpg:nocur}! [सब कुछ महँगा हो गया है|हर बार बढ़ जाता है]। [book कर <देता|देती> हूँ|अभी book <करता|करती> हूँ], [कल|परसों] तक आ जाएगा।",
          lpg=lpg)
    c.say("parent", "delivery वाले को {tip} [ऊपर से|extra] [देने पड़ते हैं|देना पड़ता है], खुले [रख देना|रखना]।", tip=tip)
    c.say("family", "हाँ {addr}, रख <दूँगा|दूँगी>।", addr=addr)
    c.final(bill)


# ---------------------------------------------------------------- school / hospital fees

@template("fees_school_hospital", "fees_school_hospital_01", roles=("parent", "staff"), years=(2012, 2026))
def fees_school_hospital_01(c):
    """School fee counter: quarterly fee from the monthly tuition, then instalments or an admission-fee range."""
    s = _scale(c.year, 0.5)
    monthly_v = _r(c.amount(1500, 9000) * s, 100)
    monthly = c.money(monthly_v, type="fee", unit="per_month")
    quarterly = c.money(monthly_v * 3, type="fee", role="mentioned")
    child = c.pick(["बच्चे", "बेटी", "बेटे"])
    c.say("parent", "[नमस्ते|Good morning] {sir}, {child} की fee जमा करनी है, इस quarter की कितनी [हुई|बनती है]?", sir=_sir(c, "staff"), child=child)
    c.say("staff", "[admission number|roll number] [बताइए|बोलिए] {hon}?")
    adm_no = "".join(str(c.amount(0, 9)) for _ in range(c.pick([4, 5])))
    c.say("parent", "{num}।", num=Num("account", adm_no))
    c.say("staff", "[जी,|ok,] tuition {monthly} [per month|महीना] है, तो quarter का {quarterly!} बनता है[, transport अलग|]।",
          monthly=monthly, quarterly=quarterly)
    if c.chance(0.6):
        first_v = _r(quarterly.value * c.pick([0.4, 0.5, 0.6]), 500)
        if first_v >= quarterly.value:
            first_v = quarterly.value - 500
        first = c.money(first_v, type="instalment", role="final")
        rest = c.money(quarterly.value - first_v, type="instalment")
        fine = c.money(c.pick([10, 20, 50]), type="late_fine", unit="per_day")
        c.say("parent", "[पूरा अभी नहीं हो पाएगा|अभी इतना नहीं है], [किस्तों में|instalment में] दे <सकता|सकती> हूँ?")
        c.say("staff", "[ठीक है|हाँ], अभी {first} दे दीजिए, बाकी {rest}, {date} तक। उसके बाद {fine} रोज़ का late fine [लगेगा|लगता है]।",
              first=first, rest=rest, date=Num("date", c.pick([10, 15, 20, 25])), fine=fine)
        c.say("parent", "[ठीक है|ok], {first:nocur} [cash में|UPI से] दे <रहा|रही> हूँ, receipt दे दीजिए।", first=first)
        c.final(first)
    else:
        lo = _r(c.pick([10_000, 15_000, 20_000, 25_000]) * s, 1000)
        adm = c.money(lo=lo, hi=lo + _r(5000 * s, 1000), type="admission_fee")
        c.say("parent", "[ठीक है|ok], पूरा [जमा कर <देता|देती> हूँ|अभी दे <देता|देती> हूँ]। और [छोटे वाले|छोटी] का admission [अगले साल|next year] करवाना है, उसमें कितना लगेगा?")
        c.say("staff", "admission fee {adm} के बीच है, [class के हिसाब से|], [annual charges अलग|books-uniform अलग]।", adm=adm)
        c.say("parent", "[अच्छा|ठीक है], form कब [से मिलेंगे|आएँगे]?")
        c.say("staff", "{date} से [office में|online] मिलेंगे {hon}।", date=Num("date", c.pick([1, 5, 10, 15])))
        c.final(quarterly)


@template("fees_school_hospital", "fees_school_hospital_02", roles=("family", "staff"), years=(2012, 2026))
def fees_school_hospital_02(c):
    """Hospital discharge counter: bill, advance adjusted, insurance part, discount or round-off, discharge time."""
    s = _scale(c.year, 0.5)
    days = c.pick([2, 3, 4, 5, 6, 8])
    bill_v = round(c.amount(35_000, 280_000) * s)
    bill = c.money(bill_v, type="bill")
    adv = c.money(max(5000, _r(bill_v * c.pick([0.15, 0.2, 0.3]), 5000)), type="advance")
    insured = c.year >= 2014 and c.chance(0.55)
    cover = c.money(_r(bill_v * c.pick([0.5, 0.6, 0.7]), 50), type="insurance_cover") if insured else None
    payable_v = bill_v - adv.value - (cover.value if cover else 0)
    if payable_v < 3000:
        cover = None
        payable_v = bill_v - adv.value
    payable = c.money(payable_v, type="balance_due", role="offered")
    fin_v = (payable_v // 1000) * 1000
    if fin_v == payable_v:
        fin_v -= 500
    final = c.money(fin_v, type="balance_due", role="final")
    who = c.pick(["पापा", "मम्मी", "patient", "दादी", "भाई"])

    c.say("family", "{sir}, {who} का discharge [आज है|होना है], final bill [बन गया?|ready है?]", sir=_sir(c, "staff"), who=who)
    c.say("staff", "[जी|हाँ जी] {hon}, {days} का [stay|admission] था, [total|कुल] bill {bill} बना है।",
          days=Num("count", days, "दिन"), bill=bill)
    if c.chance(0.5):
        est = c.money(_r(bill_v * c.pick([0.5, 0.6, 0.7]), 10_000), type="estimate", approx=True)
        c.say("family", "{bill:nocur}? doctor ने तो {est} बोला था [admission के time|पहले]!", bill=bill, est=est)
        intro = "[medicines और tests|ICU charges] [बाद में जुड़े|अलग से लगे] {hon}। "
    else:
        c.say("family", "{bill:nocur}? [इतना?|बहुत ज़्यादा है!] [admission के time|पहले] advance जमा किया था, वो [minus हुआ?|कटा?]", bill=bill)
        intro = ""
    if cover:
        c.say("staff", intro + "{adv} advance [adjust|minus] हो गया, और insurance ने {cover} [approve किया है|pass किया है], [room rent capping|consumables] की वजह से [पूरा नहीं हुआ|कुछ कट गया]। बाकी {payable!} आपको देना है।",
              adv=adv, cover=cover, payable=payable)
    else:
        c.say("staff", intro + "{adv} advance [adjust|minus] करके बाकी {payable!} [बनता है|देना है]।", adv=adv, payable=payable)
    c.say("family", "[कुछ कम हो सकता है?|थोड़ा discount मिल जाएगा?] [इतने पैसे अभी नहीं हैं|बहुत खर्चा हो गया है]।")
    if not cover and c.chance(0.6):
        disc = c.money(payable_v - fin_v, type="discount")
        c.say("staff", "[accounts से बात करके|sir से पूछ के] {disc} का discount [करवा दिया है|मिल गया है], अब {final!} देना है।",
              disc=disc, final=final)
    else:
        c.say("staff", "रुकिए, <पूछता|पूछती> हूँ... [round off करके|ऊपर का छोड़ के] {final!} कर [दिया|देते हैं], इससे कम नहीं [होगा|हो पाएगा]।",
              final=final)
    c.say("family", "[ठीक है|चलिए], [card से|UPI से|cash] दे <देता|देती> हूँ। discharge [कितने बजे तक|कब तक] होगा?")
    c.say("staff", "[payment के बाद|summary बनते ही], {time} तक [हो जाएगा|discharge मिल जाएगा]।",
          time=Num("time", c.pick([(2, True), (3, True), 4, (4, True), 5, (1, True)])))
    c.final(final)
