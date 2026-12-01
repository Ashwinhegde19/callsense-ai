"""Finance templates, part B: bank care / ATM, KYC and digital-arrest scams, gold loans,
microfinance and chit funds, salary / PF / tax. Facts from spec/finance_scenarios.md §7-§11."""

from dsl import Num, template

# Gold, 24 carat, rupees per gram (rough yearly level; 2026 ≈ ₹1.25 lakh per 10 g).
GOLD_24K = {2012: 2_800, 2013: 2_900, 2014: 2_750, 2015: 2_600, 2016: 2_900, 2017: 2_900, 2018: 3_100,
            2019: 3_500, 2020: 4_800, 2021: 4_750, 2022: 5_200, 2023: 5_900, 2024: 7_200, 2025: 9_600,
            2026: 12_500}


def _digits(c, n: int) -> str:
    return "".join(str(c.rng.randint(0, 9)) for _ in range(n))


def _atm_charge(c) -> int:
    """Charge per ATM transaction beyond the free limit: ₹20, ₹21 from 2022, ₹23 from May 2025."""
    if c.year < 2022:
        return 20
    if c.year < 2025:
        return 21
    return 23 if c.year == 2026 else c.pick([21, 23])


def _instalment(loan: int, rate_pa: float, n: int, per_year: int) -> int:
    r = rate_pa / 100 / per_year
    return round(loan * r / (1 - (1 + r) ** -n))


# ---------------------------------------------------------------- bank_atm

@template("bank_atm", "bank_atm_01", roles=("agent", "customer"), years=(2020, 2026))
def bank_atm_01(c):
    """Customer care: ATM debited but cash not (fully) dispensed; reversal T+5, ₹100/day after; ATM charge query."""
    bank = c.pick(["SBI", "HDFC Bank", "Punjab National Bank", "Bank of Baroda", "Canara Bank", "ICICI Bank",
                   "Axis Bank", "Union Bank"])
    w_val = c.pick([2_000, 2_500, 3_000, 3_500, 4_000, 5_000, 6_000, 7_500, 8_000, 10_000, 15_000, 20_000])
    partial = w_val >= 4_000 and c.chance(0.35)
    w = c.money(w_val, type="withdrawal")
    got = c.money(c.pick([v for v in (1_000, 2_000, 2_500, 3_000, 5_000) if v <= w_val // 2]), type="dispensed") \
        if partial else None
    refund = c.money(w_val - got.value if partial else w_val, type="refund", role="final")
    bal = c.money(c.amount(180, 9_500), type="balance")
    comp = c.money(100, type="compensation", unit="per_day")
    charge = c.money(_atm_charge(c), type="atm_charge", unit="per_transaction")
    ask_charge = not partial and c.chance(0.6)

    c.say("agent", "[नमस्ते|Good morning|Hello], {bank} [customer care|phone banking] में आपका स्वागत है, "
          "मैं {aname} बोल <रहा|रही> हूँ। बताइए {hon}, क्या मदद कर <सकता|सकती> हूँ?",
          bank=bank, aname=c.name("agent"))
    if partial:
        c.say("customer", "{hon}, [कल शाम|आज सुबह] मैंने ATM से {w!} निकाले, machine से [सिर्फ़|बस] {got} ही निकले, "
              "और account से पूरे {w2:nocur} कट गए।", w=w, got=got, w2=w)
    else:
        c.say("customer", "{hon}, [कल शाम|आज सुबह] मैंने ATM से {w!} [withdraw किए|निकालने चाहे], cash नहीं निकला "
              "पर account से [पैसे कट गए|debit हो गया]। [SMS भी आया है|message भी आया है]।", w=w)
    if not ask_charge:
        c.say("agent", "[Sorry for the inconvenience|माफ़ कीजिए] {hon}। अपने debit card के "
              "[last four digits|आख़िरी चार नंबर] बता दीजिए।")
        c.say("customer", "[हाँ,|जी,] {digits}।", digits=Num("account", _digits(c, 4)))
    opener = "[Thank you|धन्यवाद]। हाँ," if not ask_charge else \
        "[Sorry for the inconvenience|माफ़ कीजिए] {hon}, एक minute देख <रहा|रही> हूँ... हाँ,"
    c.say("agent", opener + " {date} को {w} का debit दिख रहा है। मैंने complaint register कर दी है, "
          "{refund!} {days} में आपके account में [reverse हो जाएँगे|वापस आ जाएँगे]।",
          date=Num("date", c.pick([2, 3, 6, 9, 11, 14, 17, 21, 24, 27])), w=w, refund=refund,
          days=Num("count", 5, c.pick(["working days", "दिन"])))
    c.say("customer", "[इतने दिन?|पहले नहीं हो सकता?] [अभी|] account में सिर्फ़ {bal} [बचे हैं|पड़े हैं], "
          "[घर का खर्चा कैसे चलेगा|मुझे अभी ज़रूरत है]।", bal=bal)
    c.say("agent", "समझ <सकता|सकती> हूँ {hon}। [RBI का rule है|RBI guideline के हिसाब से], अगर time पे नहीं आया "
          "तो bank आपको [हर दिन|per day] {comp} compensation देगा।", comp=comp)
    if ask_charge:
        own = c.chance(0.5)
        c.say("customer", "[अच्छा,|ठीक है,] और [इस महीने|पिछले हफ़्ते] एक {charge} का charge भी कटा है, वो क्या है?",
              charge=charge)
        c.say("agent", "{hon}, {where} ATM पे महीने में {free} transactions free होते हैं, उसके बाद हर transaction "
              "पे {charge} plus GST लगता है। [आपके इस महीने ज़्यादा हो गए थे|आपने limit cross कर ली थी]।",
              where="अपने bank के" if own else "दूसरे bank के", free=Num("count", 5 if own else 3), charge=charge)
    c.say("customer", "[ठीक है, thank you|चलिए ठीक है, धन्यवाद|ok]।")
    c.final(refund)


@template("bank_atm", "bank_atm_02", roles=("staff", "customer"), years=(2013, 2026))
def bank_atm_02(c):
    """Customer phones the home branch about a minimum-balance penalty; reversal or zero-balance account."""
    bank = c.pick(["SBI", "Bank of India", "Punjab National Bank", "Central Bank", "HDFC Bank", "Indian Bank"])
    branch = c.pick(["Civil Lines", "Station Road", "Main Market", "Gandhi Nagar", "Sector Market", "Collectorate"])
    req_v = c.pick([1_000, 2_000, 3_000, 5_000, 10_000])
    lo, hi = {1_000: (500, 700), 2_000: (1_000, 1_500), 3_000: (1_500, 2_000), 5_000: (2_000, 3_000),
              10_000: (5_000, 7_000)}[req_v]
    base_v = c.pick({1_000: [50, 100], 2_000: [100, 150], 3_000: [100, 150, 200], 5_000: [200, 250, 300],
                     10_000: [300, 400, 500, 600]}[req_v])
    req = c.money(req_v, type="min_balance")
    rng_bal = c.money(lo=lo, hi=hi, type="balance")
    base = c.money(base_v, type="penalty")
    pen = c.money(base_v * 118 // 100, type="penalty")
    reverse = c.chance(0.55)

    c.say("staff", "[Hello|नमस्ते], {bank} {branch} branch, [बोलिए|बताइए] {hon}।", bank=bank, branch=branch)
    c.say("customer", "[नमस्ते {hon},|{hon},] मेरा इसी branch में savings account है। [कल|इस हफ़्ते] SMS आया कि "
          "account से {pen!} कट गए, [ये किस बात का है|किस चीज़ का charge है]?", pen=pen)
    if c.chance(0.5):
        c.say("staff", "account number के [last four digits|आख़िरी चार अंक] बताइए।")
        c.say("customer", "{acct}।", acct=Num("account", _digits(c, 4)))
    c.say("staff", "देखिए {hon}, ये minimum balance [charge|penalty] है। आपके account में average monthly balance "
          "{req} रखना होता है, [पिछले महीने|last month] कम था, तो {base} penalty और GST मिला के {pen} कटा।",
          req=req, base=base, pen=pen)
    c.say("customer", "[पर|लेकिन] मेरे account में तो [हमेशा|ज़्यादातर] {rng} ही रहता है, "
          "[किसी ने बताया ही नहीं|account खोलते वक्त किसी ने बताया नहीं]।", rng=rng_bal)
    if reverse:
        refund = c.money(pen.value, type="refund", role="final")
        c.say("staff", "[ठीक है|अच्छा], पहली बार है तो मैं manager से बात करके one-time reversal "
              "[करवा <देता|देती> हूँ|की request डाल <देता|देती> हूँ]। {days} में {refund!} वापस आ जाएँगे।",
              days=Num("count", c.pick([2, 3, 7]), c.pick(["दिन", "working days"])), refund=refund)
        c.say("customer", "[ठीक है|अच्छा], [धन्यवाद|thank you]। आगे से {req:nocur} से ऊपर रखने की कोशिश "
              "<करूँगा|करूँगी>।", req=req)
        c.final(refund)
    else:
        c.say("staff", "reversal तो [नहीं हो पाएगा|system से नहीं होता] {hon}। अगर balance कम ही रहता है तो account को "
              "[zero balance|BSBD] account में convert करवा लीजिए, उसमें कोई minimum balance नहीं।")
        c.say("customer", "अच्छा, उसके लिए [क्या करना होगा|क्या लाना होगा]?")
        c.say("staff", "Aadhaar और passbook लेकर branch आ जाइए, {time} से पहले, form भर देंगे।",
              time=Num("time", c.pick([2, 3, (3, True), 4])))
        c.say("customer", "[ठीक है|ok], [कल आ <जाता|जाती> हूँ|कल ही आ <जाऊँगा|जाऊँगी>]।")


# ---------------------------------------------------------------- kyc_scam

@template("kyc_scam", "kyc_scam_01", roles=("scammer", "customer"), years=(2018, 2026))
def kyc_scam_01(c):
    """Fake KYC-update call: OTP read out next to the debit amount; victim refuses, or loses one or two debits."""
    org = c.pick(["आपके bank के KYC department", "RBI KYC cell", "Digital KYC Centre", "आपके bank के head office"])
    fine = c.money(c.pick([2_500, 5_000, 10_000, 25_000]), type="penalty")
    a1 = c.pick([c.amount(45_000, 99_999), c.pick([49_999, 99_999, 50_000, 75_000, 1_25_000, 1_50_000])])
    a2 = c.pick([c.amount(40_000, 99_999), c.pick([49_999, 50_000, 95_000])])
    outcome = c.pick(["refuse", "refuse", "one", "two"])
    amt1 = c.money(a1, type="transfer", role="final" if outcome == "one" else "mentioned")
    helpline = Num("phone", "1930")

    c.say("scammer", "[Hello|हैलो], मैं {org} से बोल <रहा|रही> हूँ। आपके account का KYC [expire हो गया है|pending है], "
          "आज रात {t} तक update नहीं हुआ तो account block हो जाएगा।", org=org, t=Num("time", 12))
    c.say("customer", "[क्या?|block?] [पर|] मैंने तो [पिछले साल|कुछ महीने पहले] ही KYC [करवाया था|update किया था]।")
    c.say("scammer", "{hon}, नई RBI guideline आई है, सबको दोबारा verify करना है। block होने पर {fine} penalty "
          "लगेगा। मैं अभी online कर <देता|देती> हूँ, आपके phone पे एक OTP आएगा, बस वो बताना है।", fine=fine)
    otp = Num("otp", _digits(c, 6))
    if outcome == "refuse":
        c.say("customer", "[हाँ,|] message आया है... पर इसमें तो {amt1!} का transaction लिखा है? OTP किसलिए?",
              amt1=amt1)
        c.say("scammer", "[वो सिर्फ़ verification limit है|वो system का format है] {hon}, पैसा नहीं कटेगा। "
              "जल्दी बताइए, [session expire|time out] हो जाएगा, फिर {fine} कटेगा।", fine=fine)
        c.say("customer", "नहीं {hon}, bank वाले [कभी|] OTP नहीं माँगते। मैं खुद branch जाके "
              "[बात कर <लूँगा|लूँगी>|पता कर <लूँगा|लूँगी>]।")
        c.say("scammer", "[ठीक है, फिर|फिर] account block हो जाए तो मुझे मत बोलना।")
        c.say("customer", "[हाँ हाँ,|ठीक है,] और मैं ये number {helpline} पे report कर <रहा|रही> हूँ।",
              helpline=helpline)
        return
    c.say("customer", "[हाँ,|अच्छा,] message आया है... OTP है {otp}, और [इसमें|नीचे] {amt1!} लिखा है।",
          otp=otp, amt1=amt1)
    c.say("scammer", "[हाँ, done|Thank you {hon}], [KYC update हो गया|process हो गया]। [बस|] एक minute line पे रहिए।")
    c.say("customer", "[अरे!|ये क्या!] [SMS आया है|message आया है], {amt1} debit हो गए [मेरे account से|]!", amt1=amt1)
    c.say("scammer", "tension मत लीजिए {hon}, वो [hold|temporary] है, refund हो जाएगा। एक और OTP आएगा refund के लिए, "
          "वो बताइए।")
    if outcome == "one":
        amt2 = c.money(a2, type="transfer")
        c.say("customer", "इसमें तो फिर {amt2} लिखा है! [नहीं,|बस,] मैं कोई OTP नहीं <दूँगा|दूँगी>। "
              "मैं {helpline} पे complaint कर <रहा|रही> हूँ।", amt2=amt2, helpline=helpline)
        c.final(amt1)
    else:
        amt2 = c.money(a2, type="transfer")
        total = c.money(a1 + a2, type="total_loss", role="final")
        c.say("customer", "[ठीक है,|हाँ,] {otp2}... [अरे नहीं!|हे भगवान!] ये तो फिर से {amt2} कट गए! [total|कुल] {total!} "
              "चले गए, मैं {helpline} पे [call कर <रहा|रही> हूँ|complaint <करूँगा|करूँगी>]!",
              otp2=Num("otp", _digits(c, 6)), amt2=amt2, total=total, helpline=helpline)
        c.final(total)


@template("kyc_scam", "kyc_scam_02", roles=("scammer", "customer"), years=(2022, 2026))
def kyc_scam_02(c):
    """"Digital arrest": fake officer demands a "verification" transfer to a safe-custody account, split over days."""
    org = c.pick(["Central Narcotics Investigation Cell", "National Cyber Crime Bureau", "Federal Customs Wing",
                  "Anti Money Laundering Cell"])
    fd_v = c.pick([2_00_000, 3_00_000, 4_50_000, 5_00_000, 7_50_000, 10_00_000, 15_00_000])
    sav_v = c.amount(60_000, 2_00_000, 5_000)
    offer_v = min(c.pick([50_000, 75_000, 90_000, 1_00_000]), sav_v)
    demand_v = round((fd_v + sav_v) * c.pick([0.6, 0.8, 1.0]) / 25_000) * 25_000
    demand_v = max(demand_v, offer_v + 50_000)
    pays = c.chance(0.45)
    sav = c.money(sav_v, type="balance", approx=True)
    fd = c.money(fd_v, type="fixed_deposit")
    demand = c.money(demand_v, type="transfer", role="mentioned")
    offer = c.money(offer_v, type="transfer", role="offered")
    rest = c.money(demand_v - offer_v, type="transfer", role="mentioned")
    helpline = Num("phone", "1930")

    c.say("scammer", "[Hello|हैलो], मैं {org} से [Inspector|officer] बोल <रहा|रही> हूँ। आपके Aadhaar से "
          "[Mumbai|Delhi] [airport|customs] पे एक parcel पकड़ा गया है, उसमें [drugs|नकली passports] मिले हैं।", org=org)
    c.say("customer", "[क्या?|ये क्या बोल रहे हैं?] मैंने कोई parcel नहीं भेजा, [ज़रूर कोई गलती है।|आप कौन हैं?]")
    c.say("scammer", "आपके नाम पे money laundering का case [register है|दर्ज है]। ये digital arrest है, call cut मत "
          "कीजिए, किसी को बताना नहीं। आपके account में कितना पैसा है? सबका RBI verification होगा।")
    c.say("customer", "[मेरे|] savings account में {sav} [होगा|है], और [bank में|] एक FD है {fd} की।", sav=sav, fd=fd)
    c.say("scammer", "[Verification के लिए|case clear करने के लिए] {demand!} RBI के [safe custody account|secure account] "
          "में transfer करने होंगे, [जाँच के बाद|verification के बाद] {hours} में वापस आ जाएँगे।",
          demand=demand, hours=Num("duration", 24, "घंटे"))
    c.say("customer", "[इतना|] एक साथ [कैसे होगा?|नहीं हो पाएगा।] [UPI की limit है|daily limit है]। आज [बस|सिर्फ़] "
          "{offer} [भेज <सकता|सकती> हूँ|हो पाएँगे]।", offer=offer)
    c.say("scammer", "[ठीक है|चलिए], आज {offer:nocur} भेजिए, बाकी {rest} कल FD तोड़ के। account number note कीजिए, "
          "{acct}।", offer=offer, rest=rest, acct=Num("account", _digits(c, 11)))
    if pays:
        sent = c.money(offer_v, type="transfer", role="final")
        c.say("customer", "[ठीक है|अच्छा]... {sent} भेज दिए, [screenshot|UTR number] भेज <रहा|रही> हूँ।", sent=sent)
        c.say("scammer", "[Good|ठीक है]। कल सुबह {time} तक बाकी {rest} भी, [वरना warrant निकलेगा|नहीं तो arrest होगा]।",
              time=Num("time", c.pick([9, 10, 11])), rest=rest)
        c.final(sent)
    else:
        c.say("customer", "रुकिए... [मेरे बेटे ने|पड़ोस वालों ने] बताया था ऐसे fraud calls आते हैं। police video call पे "
              "पैसे नहीं माँगती।")
        c.say("scammer", "{hon}, call काटा तो [अभी|आज ही] arrest warrant निकल जाएगा!")
        c.say("customer", "[जो करना है कीजिए|मुझे नहीं भेजना]। मैं {helpline} पे complaint कर <रहा|रही> हूँ।",
              helpline=helpline)


# ---------------------------------------------------------------- gold_loan

def _gold_loan_rate(c, grams: int) -> tuple[int, int]:
    """Loan per gram (22 carat) and loan amount; LTV 75% before 2025, slabs 85/80/75% after (RBI 2025)."""
    value_pg = GOLD_24K[c.year] * 0.916
    for ltv in ((0.75,) if c.year < 2025 else (0.85, 0.80, 0.75)):
        rpg = round(value_pg * ltv / 10) * 10
        loan = grams * rpg
        if ltv == 0.85 and loan <= 2_50_000 or ltv == 0.80 and loan <= 5_00_000 or ltv == 0.75:
            return rpg, loan
    return rpg, loan


@template("gold_loan", "gold_loan_01", roles=("staff", "customer"), years=(2012, 2026))
def gold_loan_01(c):
    """New gold-loan enquiry: grams, per-gram rate, eligible amount, interest by payment frequency."""
    company = c.pick(["Muthoot Finance", "Manappuram", "IIFL", "SBI", "Federal Bank", "Indian Bank"])
    g = c.pick([8, 10, 12, 15, 20, 25, 30, 35, 40, 50, 60])
    rpg_v, elig_v = _gold_loan_rate(c, g)
    step = 5_000 if elig_v >= 50_000 else 1_000
    elig = c.money(max(step, elig_v // step * step), type="loan_amount", approx=True)
    cands = [v for v in (20_000, 25_000, 30_000, 40_000, 50_000, 75_000, 1_00_000, 1_25_000, 1_50_000,
                         2_00_000, 2_50_000, 3_00_000) if v <= elig_v * 0.9]
    need_v = c.pick(cands[-3:]) if cands else elig_v * 8 // 10 // 1_000 * 1_000
    r1 = c.pick([10, 11, 12])
    r3 = c.pick([22, 24])
    rpg = c.money(rpg_v, type="rate", unit="per_gram")
    need = c.money(need_v, type="loan_amount", role="final")
    int_m = c.money(round(need_v * r1 / 1200), type="interest", unit="per_month")
    grams = Num("count", g, c.pick(["ग्राम", "gram"]))

    c.say("customer", "[हैलो|नमस्ते], gold loan के बारे में [पूछना था|जानकारी चाहिए थी]।")
    c.say("staff", "[जी बताइए|हाँ जी, बोलिए] {hon}, [{company} में आपका स्वागत है।|] कितना gold है आपके पास?",
          company=company)
    c.say("customer", "[मेरे पास|] {grams} के [कंगन|चेन और अंगूठी|झुमके] हैं, {kt}।",
          grams=grams, kt=Num("count", 22, "carat"))
    c.say("staff", "आज हमारा per gram rate {rpg} है, तो {grams} पे आपको {elig} तक मिल जाएगा।",
          rpg=rpg, grams=grams, elig=elig)
    c.say("customer", "[इतना नहीं चाहिए|मुझे इतना नहीं चाहिए], {need} [चाहिए|काफ़ी है]। interest कितना लगेगा?",
          need=need)
    c.say("staff", "interest आपके payment पे depend करता है {hon}। हर महीने interest भरेंगे तो {r1} "
          "[per annum|सालाना], {q} में एक बार भरेंगे तो {r3}।",
          r1=Num("percent", r1), q=Num("duration", 3, "महीने"), r3=Num("percent", r3))
    c.say("customer", "[अच्छा,|] महीने का कितना [बनेगा|आएगा] फिर?")
    c.say("staff", "{need} पे {r1} के हिसाब से [हर महीने|monthly] {int_m!} interest [बनेगा|आएगा]।",
          need=need, r1=Num("percent", r1), int_m=int_m)
    c.say("customer", "[ठीक है|अच्छा], [कल|आज शाम] gold और Aadhaar लेकर आ <जाता|जाती> हूँ।")
    c.final(need)


@template("gold_loan", "gold_loan_02", roles=("staff", "customer"), years=(2014, 2026))
def gold_loan_02(c):
    """Overdue gold-loan interest: higher rate for missed monthly payment; renewal with part payment, or negotiation."""
    company = c.pick(["Muthoot Finance", "Manappuram", "IIFL", "Federal Bank", "Canara Bank"])
    loan_v = c.pick([50_000, 75_000, 1_00_000, 1_25_000, 1_50_000, 2_00_000, 2_50_000])
    m = c.pick([3, 4, 5, 6]) if loan_v < 1_00_000 else c.pick([2, 3, 4, 5])
    r_low = c.pick([10, 11, 12])
    r_high = c.pick([18, 20, 22, 24])
    due_v = round(loan_v * r_high * m / 1200)
    loan = c.money(loan_v, type="loan_amount")
    due = c.money(due_v, type="interest")

    c.say("staff", "[नमस्ते|Hello] {hon}, मैं {company} [gold loan branch|] से बोल <रहा|रही> हूँ। आपके {loan} वाले "
          "gold loan का {mm} से interest नहीं आया है।", company=company, loan=loan, mm=Num("duration", m, "महीने"))
    c.say("customer", "[हाँ जी,|हाँ,] [थोड़ी दिक्कत चल रही थी|काम ठीक नहीं चल रहा]। कितना हो गया?")
    c.say("staff", "{due!} interest बाकी है। आपकी monthly scheme थी, {rl} वाली, पर time पे नहीं भरा तो अब "
          "{rh} के हिसाब से लगा है।", due=due, rl=Num("percent", r_low), rh=Num("percent", r_high))
    c.say("customer", "{rh}? [ये तो बहुत है|पहले तो किसी ने बताया नहीं]!", rh=Num("percent", r_high))
    if c.chance(0.5):
        part_v = c.pick([v for v in (10_000, 15_000, 20_000, 25_000, 50_000) if v <= loan_v // 2])
        part = c.money(part_v, type="part_payment", role="offered")
        newp = c.money(loan_v - part_v, type="loan_amount")
        pay = c.money(due_v + part_v, type="payment", role="final")
        c.say("staff", "[agreement में लिखा है|scheme में ऐसा ही है] {hon}। और loan के {tenure} भी पूरे हो रहे हैं "
              "{date} को, interest भर के renewal करवा लीजिए, वरना auction notice जाएगा।",
              tenure=Num("duration", 12, "महीने"), date=Num("date", c.pick([5, 10, 15, 20, 28])))
        c.say("customer", "[अच्छा,|ठीक है,] interest के साथ {part} principal में भी जमा कर दूँ तो?", part=part)
        c.say("staff", "हाँ [बिल्कुल|हो जाएगा], फिर loan {newp} का रह जाएगा और आगे interest कम लगेगा। "
              "total आपको {pay!} जमा करने हैं।", newp=newp, pay=pay)
        c.say("customer", "[ठीक है|ok], [इस हफ़्ते|कल] branch आ के [जमा कर <दूँगा|दूँगी>|renewal करवा <लूँगा|लूँगी>]।")
        c.final(pay)
    else:
        offer_v = max(500, round(due_v * c.pick([0.3, 0.4, 0.5]) / 500) * 500)
        counter_v = min(due_v, max(offer_v + 500, round(due_v * c.pick([0.6, 0.75]) / 500) * 500))
        agreed_v = c.pick([counter_v, max(offer_v + 500, round((offer_v + counter_v) / 2 / 500) * 500)])
        offer = c.money(offer_v, type="interest", role="offered")
        counter = c.money(counter_v, type="interest", role="countered")
        agreed = c.money(min(agreed_v, counter_v), type="interest", role="final")
        c.say("staff", "[scheme में ऐसा ही लिखा है|agreement में लिखा है] {hon}, [monthly वाला rate तभी मिलता है जब हर "
              "महीने भरें|हर महीने भरते तो कम लगता]। कब तक भर रहे हैं?")
        c.say("customer", "अभी पूरा नहीं हो पाएगा {hon}, {offer} दे <सकता|सकती> हूँ [अभी|इस महीने]।", offer=offer)
        c.say("staff", "{offer:nocur} से [नहीं होगा|कुछ नहीं होगा], कम से कम {counter} डालिए, [बाकी अगले महीने|वरना "
              "notice चला जाएगा]।", offer=offer, counter=counter)
        if agreed.value == counter_v:
            c.say("customer", "[चलिए ठीक है|अच्छा ठीक है], {agreed!} {date} तक जमा कर <दूँगा|दूँगी>।",
                  agreed=agreed, date=Num("date", c.pick([5, 7, 10, 15])))
        else:
            c.say("customer", "{counter:nocur} [नहीं हो पाएगा|मुश्किल है], {agreed!} कर <देता|देती> हूँ, [पक्का|final]।",
                  counter=counter, agreed=agreed)
            c.say("staff", "[ठीक है|चलिए], {agreed} इसी हफ़्ते, बाकी अगले महीने [पक्का|ज़रूर]।", agreed=agreed)
        c.final(agreed)


# ---------------------------------------------------------------- microfinance_chit

@template("microfinance_chit", "microfinance_01", roles=("staff", "customer"), years=(2014, 2026),
          personas={"customer": {"gender": "f"}})
def microfinance_01(c):
    """MFI field officer calls a group borrower about a missed weekly/fortnightly/monthly instalment."""
    mfi = c.pick(["Asha Microfinance", "Grameen Sahyog", "Jan Shakti Microfinance", "Ujala Credit"])
    scale = 0.5 + 0.5 * (c.year - 2014) / 12
    loan_v = round(c.pick([40_000, 45_000, 50_000, 50_000, 55_000, 60_000]) * scale / 5_000) * 5_000
    freq = c.pick(["week", "week", "fortnight", "month"])
    per_year = {"week": 52, "fortnight": 26, "month": 12}[freq]
    rate = c.pick([22, 23, 24, 25])
    inst_v = _instalment(loan_v, rate, per_year * 2, per_year)
    unit = {"week": "per_week", "fortnight": "per_fortnight", "month": "per_month"}[freq]
    prev = {"week": "पिछले हफ़्ते की", "fortnight": "पिछली बार की", "month": "पिछले महीने की"}[freq]
    cur = {"week": "इस हफ़्ते की", "fortnight": "इस बार की", "month": "इस महीने की"}[freq]
    inst = c.money(inst_v, type="instalment", unit=unit)
    two = c.money(inst_v * 2, type="overdue_total")
    offer = c.money(max(100, round(inst_v * c.pick([0.5, 0.6, 0.8]) / 50) * 50), type="instalment", role="offered")
    counter = c.money(inst_v, type="instalment", role="countered", unit=unit)
    agreed = c.money(inst_v, type="instalment", role="final", unit=unit)

    c.say("staff", "[नमस्ते|राम राम|Hello] {hon}, मैं {mfi} से {sname} बोल <रहा|रही> हूँ, आपके centre का "
          "[field officer|loan officer]।", mfi=mfi, sname=c.name("staff"))
    c.say("customer", "[हाँ जी|हाँ] {hon}, बोलिए।")
    c.say("staff", "{prev} [kist|किस्त] {inst!} नहीं आई, {cur} मिला के {two} हो गई है।",
          prev=prev, inst=inst, cur=cur, two=two)
    c.say("customer", "[{hon},|] [पति का काम बंद है|मेरी तबियत ठीक नहीं थी|बच्चों की fees भरनी पड़ी], अभी {offer} "
          "ही [हैं|हो पाएँगे]।", offer=offer)
    c.say("staff", "देखिए {hon}, group meeting में सबको पूरा भरना होता है, नहीं तो बाकी members को आपका भरना पड़ेगा। "
          "कम से कम {cur} पूरी {counter} [दे दीजिए|ले आइए], पिछली वाली अगली बार।", cur=cur, counter=counter)
    if freq == "week" and c.chance(0.5):
        monthly = c.money(round(_instalment(loan_v, rate, 24, 12) / 50) * 50, type="instalment", unit="per_month",
                          approx=True)
        c.say("customer", "[अच्छा,|] हर हफ़्ते की जगह महीने का नहीं हो सकता? [कितना बनेगा|कितना आएगा]?")
        c.say("staff", "महीने का {monthly} बनेगा, पर वो अगले loan में ही हो पाएगा।", monthly=monthly)
    c.say("customer", "[ठीक है|अच्छा], कल meeting में {agreed} [ले <आऊँगा|आऊँगी>|दे <दूँगा|दूँगी>]।", agreed=agreed)
    time = Num("time", c.pick([8, 9, (9, True), 10]))
    if freq != "week" and c.chance(0.6):
        left = c.money(round(loan_v * c.pick([0.4, 0.55, 0.7]) / 1_000) * 1_000, type="outstanding", approx=True)
        c.say("staff", "[ठीक है|ok]। अभी loan का {left} बाकी है, kist time पे आएगी तो अगला loan [जल्दी|बड़ा] मिलेगा। "
              "कल {time} centre meeting है।", left=left, time=time)
    else:
        c.say("staff", "[ठीक है|ok], कल {time} centre meeting है, [time पे आ जाना|देर मत करना]।", time=time)
    c.final(agreed)


@template("microfinance_chit", "chit_fund_01", roles=("staff", "customer"), years=(2012, 2026))
def chit_fund_01(c):
    """Chit fund office: auction result with dividend and net instalment, or a member asking about lifting the chit."""
    firm = c.pick(["Sri Lakshmi Chits", "Shubh Laabh Chit Fund", "Sai Kripa Chits", "Annapurna Chit Fund"])
    n, cv_v = c.pick([(20, 1_00_000), (25, 1_00_000), (40, 2_00_000), (25, 2_50_000), (30, 3_00_000),
                      (50, 5_00_000), (50, 10_00_000)])
    sub_v = cv_v // n
    bid_v = round(cv_v * c.pick([0.08, 0.1, 0.12, 0.15, 0.2, 0.25, 0.3]) / 1_000) * 1_000
    comm_pct = 5
    div_v = round((bid_v - cv_v * comm_pct // 100) / n)
    cv = c.money(cv_v, type="chit_value")
    sub = c.money(sub_v, type="instalment", unit="per_month")
    bid = c.money(bid_v, type="bid")

    if c.chance(0.55):
        div = c.money(div_v, type="dividend")
        net = c.money(sub_v - div_v, type="instalment", role="final", unit="per_month")
        c.say("staff", "[नमस्ते|Hello] {hon}, मैं {firm} office से बोल <रहा|रही> हूँ। [कल|इस महीने] का auction हो गया।",
              firm=firm)
        c.say("customer", "[अच्छा|हाँ], [bid|chit] कितने पे गई?")
        c.say("staff", "{cv} वाली chit {bid} discount पे उठी। {pct} foreman commission काट के हर member को {div} "
              "dividend [आया|मिला]।", cv=cv, bid=bid, pct=Num("percent", comm_pct), div=div)
        c.say("customer", "तो इस महीने मुझे कितना भरना है?")
        c.say("staff", "{sub} की जगह [सिर्फ़|बस] {net!} भरना है, {date} तक।",
              sub=sub, net=net, date=Num("date", c.pick([5, 10, 15, 20])))
        c.say("customer", "[ठीक है|अच्छा], [UPI से|cash में] [भेज <दूँगा|दूँगी>|दे <दूँगा|दूँगी>]।")
        c.final(net)
    else:
        prize = c.money(cv_v - bid_v, type="prize_amount")
        need = c.money(min(cv_v - cv_v * comm_pct // 100, (cv_v - bid_v) + c.pick([5_000, 10_000, 20_000, 25_000])),
                       type="amount")
        c.say("customer", "[हैलो|नमस्ते] {hon}, मैं {firm} में member हूँ, {cv} वाली chit में। [अगले|इस बार के] auction "
              "में मुझे chit उठानी है, [बेटी की शादी है|दुकान का काम है]।", firm=firm, cv=cv)
        c.say("staff", "[ठीक है|हाँ], auction {date} को है। अगर bid {bid} पे जाती है, तो आपको {prize!} मिलेंगे।",
              date=Num("date", c.pick([5, 10, 12, 18, 25])), bid=bid, prize=prize)
        c.say("customer", "[बस|सिर्फ़] {prize:nocur}? मुझे तो {need} चाहिए थे।", prize=prize, need=need)
        c.say("staff", "फिर कम discount पे bid लगाइए, पर कोई और ज़्यादा bid लगाएगा तो chit उसको मिलेगी। "
              "max {mx} तक जा सकती है।", mx=Num("percent", c.pick([30, 40])))
        c.say("customer", "और उठाने के बाद हर महीने कितना भरना होगा?")
        c.say("staff", "पूरा {sub}, dividend तो मिलता रहेगा, पर [surety देनी पड़ेगी|guarantor देना पड़ेगा]।", sub=sub)


# ---------------------------------------------------------------- salary_pf_tax

@template("salary_pf_tax", "salary_pf_01", roles=("staff", "worker"), years=(2015, 2026))
def salary_pf_01(c):
    """Employee calls HR/accounts: short salary (PF and tax explained), PF capped at ₹15,000 wage, leave cut, or delay."""
    mode = c.pick(["explain", "pf_cap", "leave", "delayed"])
    scale = 0.65 + 0.35 * (c.year - 2015) / 11
    dept = c.pick(["packing", "production", "store", "dispatch", "maintenance"])
    pct = Num("percent", 12)
    if mode == "pf_cap":
        gross_v = round(c.amount(32_000, 60_000, 500) * scale / 100) * 100
        gross_v = max(gross_v, 31_000)
        basic_v = round(gross_v * 0.5 / 100) * 100
    else:
        gross_v = round(c.amount(13_000, 30_000, 500) * scale / 100) * 100
        basic_v = round(gross_v * c.pick([0.4, 0.5, 0.6]) / 100) * 100
    pf_v = round(min(basic_v, 15_000) * 0.12)
    pt_v = c.pick([0, 200]) if gross_v > 15_000 else 0
    net_v = gross_v - pf_v - pt_v
    gross = c.money(gross_v, type="gross_salary", unit="per_month")
    basic = c.money(basic_v, type="basic_salary", unit="per_month")
    pf = c.money(pf_v, type="pf", unit="per_month")

    c.say("worker", "[हैलो|नमस्ते] {hon}, मैं {dept} department से {wname} बोल <रहा|रही> हूँ।",
          dept=dept, wname=c.name("worker"))
    c.say("staff", "[हाँ, बोलिए|जी, बताइए|हाँ {wname}, बोलो]।", wname=c.name("worker"))
    if mode == "explain":
        credited = c.money(net_v, type="net_salary", role="final")
        c.say("worker", "[इस महीने की|] salary [कम आई है|पूरी नहीं आई], account में {credited!} ही आए हैं, "
              "मेरी तो {gross} है।", credited=credited, gross=gross)
        if pt_v:
            c.say("staff", "{gross:nocur} आपकी gross है {hon}। उसमें से basic का {pct} PF कटता है, आपकी basic {basic} है "
                  "तो PF {pf}, और {pt} professional tax, तो net {net} बनता है।", gross=gross, pct=pct, basic=basic,
                  pf=pf, pt=c.money(pt_v, type="professional_tax", unit="per_month"), net=credited)
        else:
            c.say("staff", "{gross:nocur} आपकी gross है {hon}। उसमें से PF कटता है, basic का {pct}। आपकी basic {basic} है, "
                  "तो PF {pf} कटा।", gross=gross, pct=pct, basic=basic, pf=pf)
        c.say("worker", "[अच्छा, तो|ओह,] PF वाला पैसा [बाद में मिलेगा ना?|मेरे PF account में जाएगा ना?]")
        c.say("staff", "हाँ, company भी उतना ही डालती है, [UAN पे check कर लीजिए|passbook में दिख जाएगा]।")
        c.final(credited)
    elif mode == "pf_cap":
        pf_exp = c.money(round(basic_v * 0.12), type="pf", role="mentioned", unit="per_month")
        ceiling = c.money(15_000, type="pf_wage_ceiling", unit="per_month")
        pf_final = c.money(pf_v, type="pf", role="final", unit="per_month")
        c.say("worker", "salary slip में PF {pf!} दिखा रहा है। PF तो basic का {pct} होता है ना? मेरी basic {basic} है, "
              "तो {pf_exp} कटना चाहिए।", pf=pf, pct=pct, basic=basic, pf_exp=pf_exp)
        c.say("staff", "देखिए {hon}, हमारे यहाँ PF {ceiling} की wage limit पे कटता है, उसका {pct}, यानी {pf}।",
              ceiling=ceiling, pct=pct, pf=pf_final)
        c.say("worker", "तो मेरा PF कम जमा हो रहा है?")
        c.say("staff", "rule के हिसाब से ठीक है, [take home ज़्यादा आता है|हाथ में ज़्यादा आता है]। अगर पूरी basic पे "
              "कटवाना है तो [voluntary PF|VPF] का form भर दीजिए।")
        c.say("worker", "[ठीक है|अच्छा], सोच के <बताता|बताती> हूँ।")
        c.final(pf_final)
    elif mode == "leave":
        d = c.pick([1, 2, 3])
        lc_v = round(gross_v / 30 * d)
        credited = c.money(net_v - lc_v, type="net_salary")
        expected = c.money(net_v, type="net_salary")
        lc = c.money(lc_v, type="deduction")
        arrears = c.money(lc_v, type="arrears", role="final")
        c.say("worker", "इस बार salary {credited!} आई है, PF काट के मेरी {expected} आती है।",
              credited=credited, expected=expected)
        c.say("staff", "[एक minute, देख <रहा|रही> हूँ|हाँ, register में देख <रहा|रही> हूँ]... आपकी {days} की छुट्टी "
              "बिना pay लगी है, उसका {lc} कटा है।", days=Num("count", d, "दिन"), lc=lc)
        c.say("worker", "वो तो [sick leave|medical leave] थी {hon}, मैंने [application दी थी|supervisor को बताया था]।")
        c.say("staff", "ठीक है, supervisor से confirm करके अगले महीने arrears में {arrears} डाल देंगे।", arrears=arrears)
        c.say("worker", "[ठीक है, धन्यवाद|ok, thank you]।")
        c.final(arrears)
    else:
        ot_v = 0 if pt_v else c.pick([0, c.amount(800, 3_500, 50)])
        net = c.money(net_v + ot_v, type="net_salary", role="final")
        c.say("worker", "इस महीने की salary अभी तक आई नहीं, आज {today} हो गई।", today=Num("date", c.pick([8, 10, 12])))
        c.say("staff", "हाँ, इस बार [bank की छुट्टी|accounts में देरी] की वजह से late है। {date} तक सबकी आ जाएगी।",
              date=Num("date", c.pick([14, 15, 16])))
        c.say("worker", "[कितनी आएगी इस बार?|इस बार कितनी आएगी?] {gross} में से PF काट के ना?", gross=gross)
        if ot_v:
            c.say("staff", "हाँ, PF {pf} कटा, overtime के {ot} जुड़े, तो {net!} आएगी।",
                  pf=pf, ot=c.money(ot_v, type="overtime"), net=net)
        elif pt_v:
            c.say("staff", "हाँ, PF {pf} और professional tax {pt} कटा, तो {net!} आएगी।", pf=pf, net=net,
                  pt=c.money(pt_v, type="professional_tax", unit="per_month"))
        else:
            c.say("staff", "हाँ, PF {pf} कटा, तो {net!} आएगी।", pf=pf, net=net)
        c.say("worker", "[ठीक है|अच्छा], [धन्यवाद|thank you]।")
        c.final(net)


@template("salary_pf_tax", "tax_refund_01", roles=("staff", "customer"), years=(2016, 2026))
def tax_refund_01(c):
    """Client calls the CA's office about an income-tax refund: TDS, liability, refund; processed or reduced."""
    tds_v = c.amount(18_000, 1_40_000)
    monthly = tds_v / 12
    if monthly >= 1_000:
        lo = int(monthly // 1_000) * 1_000
        hi = lo + 1_000
    else:
        lo = int(monthly // 100) * 100
        hi = lo + 100
    refund_v = round(c.amount(3_000, min(60_000, tds_v * 6 // 10)) / 10) * 10
    tds = c.money(tds_v, type="tds")
    mrange = c.money(lo=lo, hi=hi, type="tds", unit="per_month")
    refund = c.money(refund_v, type="refund")
    ded_v = c.pick([25_000, 30_000, 40_000, 50_000])
    slab = c.pick([5, 20])
    effect = round(ded_v * slab / 100 * 1.04)
    reduced = refund_v - effect > 1_000 and c.chance(0.5)
    month = c.pick(["जुलाई", "अगस्त", "जून"])

    c.say("customer", "[नमस्ते|Hello] {hon}, मैं {cname} बोल <रहा|रही> हूँ। {month} में आपने मेरा ITR file किया था, "
          "refund अभी तक नहीं आया।", cname=c.name("customer"), month=month)
    c.say("staff", "[एक minute|रुकिए], file देख <रहा|रही> हूँ... हाँ, आपकी salary से साल भर में total {tds} TDS कटा था।",
          tds=tds)
    c.say("customer", "हाँ, हर महीने {mrange} कटता था।", mrange=mrange)
    if not reduced:
        liab = c.money(tds_v - refund_v, type="tax")
        final = c.money(refund_v, type="refund", role="final")
        c.say("staff", "deductions लगा के आपकी actual tax {liab} बनी, तो {refund!} का refund claim किया है।",
              liab=liab, refund=refund)
        c.say("customer", "[तो|अच्छा,] वो [कब तक आएगा|अभी तक क्यों नहीं आया]?")
        c.say("staff", "status में processed दिख रहा है। account ending {acct} में {weeks} में {final} [आ जाएँगे|credit हो जाएगा]।",
              acct=Num("account", _digits(c, 4)), weeks=Num("count", c.pick([2, 3, 4]), "हफ़्ते"), final=final)
        c.say("customer", "[अच्छा,|ठीक है,] और late हुआ तो interest भी मिलता है ना?")
        c.say("staff", "हाँ, [थोड़ा|] interest department खुद जोड़ के देता है।")
        c.final(final)
    else:
        what = c.pick(["LIC वाला", "insurance वाला", "PPF वाला", "HRA वाला", "tuition fees वाला"])
        ded = c.money(ded_v, type="deduction")
        revised = c.money(refund_v - effect, type="refund", role="mentioned")
        c.say("staff", "deductions लगा के {refund!} का refund claim किया था।", refund=refund)
        c.say("customer", "[हाँ,|जी,] तो वो [कब तक आएगा|अभी तक क्यों नहीं आया]?")
        c.say("staff", "department ने intimation भेजा है, आपका {what} {ded} का deduction नहीं माना। तो refund अब "
              "{revised} ही आएगा।", what=what, ded=ded, revised=revised)
        c.say("customer", "{refund:nocur} से सीधा {revised:nocur}? [ऐसे कैसे|ये तो गलत है]! मेरे पास [receipt|proof] है।",
              refund=refund, revised=revised)
        c.say("staff", "तो हम rectification डाल देंगे, proof [WhatsApp|mail] कर दीजिए, फिर पूरा {refund} मिल सकता है।",
              refund=refund)
        c.say("customer", "[ठीक है|ok], [आज शाम तक|कल] भेज <देता|देती> हूँ।")
