"""Reference templates: EMI reminder and vegetable bargaining. Other template files follow this style."""

from dsl import Num, template


@template("emi_reminder", "emi_reminder_01", roles=("agent", "customer"), years=(2014, 2026))
def emi_reminder_01(c):
    """Bank agent reminds about a bounced EMI; customer asks the total and promises a date."""
    emi = c.money(c.amount(2_500, 28_000, 10), type="emi")
    bounce = c.money(c.pick([500, 590, 600, 750]), type="bounce_charge")
    late_fee = c.pick([0, 200, 250, 300, 450])
    late = c.money(late_fee, type="penal_interest") if late_fee else None
    total = c.money(emi.value + bounce.value + late_fee, type="total_due", role="final")
    bank = c.pick(["HDFC", "ICICI", "Bajaj Finance", "Axis Bank", "SBI", "Tata Capital"])
    c.say("agent", "[नमस्ते|Hello|Good morning] {hon}, मैं {bank} से बोल <रहा|रही> हूँ। क्या मेरी बात {name} जी से हो रही है?",
          bank=bank, name=c.name("customer"))
    c.say("customer", "[हाँ जी|हाँ, बोलिए|जी, बोलो], क्या हुआ?")
    c.say("agent", "{hon}, आपकी [loan|personal loan|two-wheeler loan] की इस महीने की EMI {emi!} [bounce हो गई है|clear नहीं हुई है|pending है]।",
          emi=emi)
    c.say("customer", "[अरे,|ओह,|] account में [balance कम था|पैसे कम थे] शायद। अब कितना देना होगा?")
    if late:
        c.say("agent", "EMI के साथ {bounce} bounce charge और {late} [late fee|penalty] लगी है, total {total!} [बनता है|होता है]।",
              bounce=bounce, late=late, total=total)
    else:
        c.say("agent", "EMI के ऊपर {bounce} [bounce charge|cheque return charge] [GST मिलाकर|] है, तो total {total!} [बनता है|हुआ]।",
              bounce=bounce, total=total)
    c.say("customer", "[ठीक है|ok], मैं {date} तक [payment कर <दूँगा|दूँगी>|डाल <दूँगा|दूँगी>|जमा कर <दूँगा|दूँगी>]।",
          date=Num("date", c.pick([5, 7, 10, 12, 15])))
    c.say("agent", "[ठीक है {hon}|Ok {hon}], मैं promise-to-pay [note कर <रहा|रही> हूँ|डाल <देता|देती> हूँ]। [Thank you|धन्यवाद]।")
    c.final(total)


@template("emi_reminder", "emi_reminder_02", roles=("recovery_agent", "customer"), years=(2016, 2026))
def emi_reminder_02(c):
    """Collections call: two EMIs overdue, customer offers a part payment, agent negotiates up."""
    emi = c.amount(3_000, 15_000, 100)
    overdue = c.money(emi * 2, type="overdue_total")
    offer = c.money(round(emi * c.pick([0.5, 0.6, 0.75]), -2), type="part_payment", role="offered")
    counter = c.money(emi, type="part_payment", role="countered")
    agreed = c.money(c.pick([counter.value, round((offer.value + counter.value) / 2, -2)]),
                     type="part_payment", role="final")
    c.say("recovery_agent", "{hon}, आपकी दो EMI [overdue हैं|नहीं आई हैं], total {overdue!} बाकी है। कब तक clear करेंगे?",
          overdue=overdue)
    c.say("customer", "[देखिए|{hon}], अभी [हालत ठीक नहीं है|salary नहीं आई है]। अभी {offer} दे <सकता|सकती> हूँ, बाकी अगले महीने।",
          offer=offer)
    c.say("recovery_agent", "इतने से नहीं होगा {hon}, कम से कम एक EMI तो डालिए, {counter}।", counter=counter)
    if agreed.value == counter.value:
        c.say("customer", "[अच्छा ठीक है|ठीक है, कोशिश <करता|करती> हूँ], {agreed!} कर <दूँगा|दूँगी> {date} को।",
              agreed=agreed, date=Num("date", c.pick([3, 5, 8, 10])))
    else:
        c.say("customer", "{counter:nocur} [नहीं हो पाएगा|मुश्किल है]... {agreed!} कर <देता|देती> हूँ, final।",
              counter=counter, agreed=agreed)
        c.say("recovery_agent", "[ठीक है|चलिए ठीक है], {agreed} आज ही [UPI|payment link] से कर दीजिए, बाकी {days} में।",
              agreed=agreed, days=Num("count", c.pick([10, 15, 20]), "दिन"))
    c.final(agreed)


@template("vegetables_kirana", "veg_bargain_01", roles=("customer", "shopkeeper"), years=(2012, 2026))
def veg_bargain_01(c):
    """Vegetable cart: price per kg, bargaining, total and change."""
    veg = c.pick(["टमाटर", "प्याज़", "आलू", "भिंडी", "शिमला मिर्च", "गोभी", "मटर"])
    base = {"आलू": (20, 40), "प्याज़": (25, 60), "टमाटर": (30, 80), "भिंडी": (40, 80),
            "शिमला मिर्च": (60, 120), "गोभी": (30, 60), "मटर": (60, 120)}[veg]
    # Prices rose over the years; scale the 2024 range down for older years.
    scale = 0.55 + 0.45 * (c.year - 2012) / 14
    ask = c.money(round(c.amount(*base) * scale / 5) * 5, type="price", role="offered", unit="per_kg")
    counter = c.money(ask.value - c.pick([5, 10]), type="price", role="countered", unit="per_kg")
    kg = c.pick([1, 2, 3])
    final_rate = c.pick([counter.value, ask.value - 5 if ask.value - 5 > counter.value else counter.value])
    final = c.money(final_rate, type="price", role="final", unit="per_kg")
    total = c.money(final_rate * kg, type="total")
    note = next(n for n in (50, 100, 200, 500) if n > total.value)
    paid = c.money(note, type="paid")
    change = c.money(note - total.value, type="change")
    c.say("customer", "{hon}, {veg} कैसे [दिए|दे रहे हो]?", veg=veg)
    c.say("shopkeeper", "{ask!:nocur} [रुपये किलो|का किलो|रुपये किलो], [एकदम ताज़ा है|आज ही आया है]।", ask=ask)
    c.say("customer", "{ask:nocur}? [बहुत ज़्यादा है|इतना महँगा]! {counter:nocur} लगा लो।", ask=ask, counter=counter)
    if final.value == counter.value:
        c.say("shopkeeper", "[चलो ठीक है|अच्छा ले लो], {final:nocur} [में ले लो|लगा <दूँगा|दूँगी>]। कितना दूँ?", final=final)
    else:
        c.say("shopkeeper", "{counter:nocur} [नहीं पड़ता|में नहीं होगा], {final:nocur} [ले लो|दे दो], [last|बस]।",
              counter=counter, final=final)
    c.say("customer", "{kg} दे दो।", kg=Num("count", kg, "किलो"))
    c.say("shopkeeper", "[ये लो|लो जी], {total!} हुए।", total=total)
    c.say("customer", "{paid:nocur} [का नोट है|ले लो], [छुट्टा है?|खुले हैं?]", paid=paid)
    c.say("shopkeeper", "[हाँ,|] {change} [वापस|लो]।", change=change)
    c.final(total)
