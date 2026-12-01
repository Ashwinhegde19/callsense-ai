# Everyday (non-banking) money talk in India — scenario spec for synthetic Hinglish speech

Purpose: ground a synthetic Hindi-English (Hinglish) speech dataset for testing ASR on spoken monetary amounts.
Research date: 2026-12-01. All figures below come from sources listed at the end; anything not from a source is
tagged **(my inference)**. Prices drift a lot over 2010–2026, so every range carries an approximate year.

How sources were read: pages marked **[F]** in the Sources list were fetched and read directly; pages marked **[S]**
were read through search-result extracts (title + quoted passages), not opened in full. Treat [S]-only claims as
slightly weaker.

---

## 0. Cross-cutting patterns (apply to all scenarios)

**Number words that matter for ASR**
- Fractional multipliers used in speech: *sawa* = 1.25×, *dedh* = 1.5, *dhai* = 2.5, *paune* = 0.75 less than the next
  whole (paune teen = 2.75). Examples: *dhai sau* = 250, *sawa lakh* = 1,25,000. [awalenglish / indiatyping / UNC Hindi grammar, S]
- Market Hindi uses weights like *aadha kilo*, *dhai sau graam* (250 g), *do sau graam*, and *darjan* (dozen). [transparent.com, preply, trykaiwa F]
- Vendors drop the unit and just say the number + "ka/ke": *tamatar chaalis ke* (tomatoes 40), *darjan ka dedh sau* (150 per dozen). [trykaiwa F]
- Large amounts use lakh/crore; news and listings write them as ₹1,08,200, "₹1.5 lakh/kg", "₹36.5 lakh", "₹25,280 crore". [many news sources]
- Hindi speakers mix in English words heavily even in "Hindi-only" tasks (≈18% English words in one study), but I
  found **no study specifically on whether people switch to English for numbers**. [arXiv 1406.4824, S] → see Gaps.
- **(my inference)** Expect: small amounts in Hindi (*pachaas*, *saath*), round larger amounts in mixed form
  ("ek lakh twenty thousand", "do hazaar five hundred"), app/receipt amounts read in English ("three forty nine").

**Bargaining script (common across markets)**
1. Ask: *yeh kitne ka hai? / kitne ka diya? / kitna hua?* [hindipod101 F, preply S, MSU Basic Hindi S]
2. Complain: *bahut mehnga hai*, *bahut zyada hai*. [hindipod101 F, outlooktraveller S]
3. Ask for reduction: *kam karo na*, *thoda kam kar dijiye*, *keemat kam karenge?* [trykaiwa F, hindipod101 F]
4. Counter with a number: *ek sau rupaye!* (offer 100 on a 120 item). [hindipod101 F]
5. Anchor on history: *pichhli baar to sau ke mile the* (last time I got it for 100). [trykaiwa F]
6. Volume lever: *zyada loonga to kam karo* / vendor: *dono lo to saath mein sasta kar deta hoon*. [trykaiwa F]
7. Vendor concession for regulars: *chalo tumhare liye ek-tees kar deta hoon* (130), *tumhare liye nabbe* (90). [trykaiwa F]
8. Walk-away: walking off slowly usually makes the seller give in. [hindipod101 F]

**Rounding and change (*chhutta*)**
- Buyer rounds down the total: *paanch rupaye chhod do, saath de do* (total 65 → pay 60). [trykaiwa F]
- *Chhutte paise hain?* — "Do you have change?"; carry ₹10/₹20/₹50 notes. [trykaiwa F]
- Auto drivers sometimes claim "no change" so fare gets rounded up; rounding up by ₹10–20 is appreciated. [indiasomeday F]
- Historic coin-shortage practice: shopkeepers/toll booths gave toffees for ₹1–2 of change (Bengaluru article, 2015;
  RBI 2012 survey: 44% in 12 cities got candy instead of coins); UPI exact payments are credited with ending this,
  though candy-sales decline predates UPI. [citizenmatters F; zeenews / zeebiz / deccanherald S]
- Corrections and repetition: the trykaiwa dialogue has price restatements after bargaining (30 → 25 for onions,
  100 → 90 for apples) and a running total (*pachaasi rupaye*). **(my inference)** Natural speech will contain
  "nahi nahi, pachaas nahi, pachpan", re-confirmation ("pachpan na? haan pachpan") and total read-back.

---

## 1. Kirana / grocery and vegetable market (sabzi mandi)

- **Who:** customer ↔ sabziwala / kirana owner (in person, or phone order for home delivery).
- **Purpose:** buy daily produce; settle bill; occasionally put on *udhaar* (see §15).
- **Flow:** greet → ask price per kg / dozen → complain → counter → vendor concession → weigh → item-by-item
  total → rounding / change / UPI. [trykaiwa F; hindipod101 F]
- **Amounts:** per-kg, per-dozen, per-piece prices; item subtotals; bill total; change returned.
- **Price ranges (with year):**
  | Item | Price | Year / place | Source |
  |---|---|---|---|
  | Potato | ₹25–30/kg (dialogue) | teaching dialogue, 2026 | trykaiwa F |
  | Tomato | ₹35–40/kg normal (dialogue); spike ₹120–150/kg | spike Jul 2023, Delhi | trykaiwa F; Business Standard / Lokmat S |
  | Tomato (govt subsidised) | ₹90 → ₹80 → ₹70/kg | Jul 2023 | Tribune / Deccan Herald S |
  | Tomato | near ₹90/kg | Q3 2013 Delhi | Business Standard S |
  | Onion | ~₹100/kg peak | Oct 2013 parts of N India | Business Standard S |
  | Onion | ₹78/kg Delhi | Oct 2013 | Business Standard S |
  | Onion | ₹80/kg retail, ₹48–52 wholesale | Aug 2015 Delhi | Business Insider S |
  | Onion | ~₹40/kg | Jun 2023 Bengaluru/Noida | GoodReturns S |
  | Apple | ₹90–100/kg (dialogue) | 2026 | trykaiwa F |
  | Mango | ₹100–150/dozen (dialogue; ₹130 after bargaining) | 2026 | trykaiwa F |
  | Banana | ₹40–50/dozen normal, ₹70 festive | 2024 | Daily Pioneer S |
  | Banana | ₹80/dozen Mumbai; ~₹100/dozen Delhi | 2022 | Lokmat / Business Standard S |
  | Eggs | ₹7.50–8/piece, ₹90–96/dozen retail; ₹6.15–6.30 wholesale | Dec 2024 (Nagpur area) | Hitavada F |
  | Eggs | ₹54/dozen Hyderabad | Mar 2023 | CEIC S |
- **Phrases:** see §0; units *kilo, aadha kilo, paav* (I did not find a source using *paav*/quarter-kg — gap), *darjan,
  aadha darjan*, *graam*. *Kitne ka diya?* (how much did you sell for).
- **Bargaining/rounding:** small absolute concessions (₹5–10 per kg; ₹20 per dozen in the mango example); rounding
  total down by ₹5. [trykaiwa F]

## 2. Auto-rickshaw / taxi / app cab

- **Who:** passenger ↔ driver (street hail or stand); passenger ↔ app customer care (disputes).
- **Purpose:** agree fare (meter vs fixed), argue extras, pay.
- **Flow:** destination → "meter se chaloge?" / driver quotes fixed price → negotiate → (meter "broken" claim) →
  ride → extra demand at end ("traffic", "return empty") → pay/round. [indiasomeday F; thelogicalindian F]
- **Amounts:** minimum fare, per-km rate, quoted lump sum, "meter + X", night surcharge, waiting charge, tip/round-up.
- **Price ranges:**
  - Delhi auto: ₹25 → ₹30 for first 1.5 km; ₹9.5 → ₹11/km after (notified Jan 2023). Non-AC taxi ₹40 minimum,
    ₹17/km; AC taxi ₹16 → ₹20/km; 25% night surcharge. [ThePrint / Business Today / Statesman S]
  - Delhi (older, undated tourism page): ₹10 first km, ₹4.50/km after. [delhitourism S] — likely ~2010-era.
  - Mumbai (from 1 Sep 2026): auto minimum ₹26 → ₹27 (first 1.5 km), ₹18.22/km; taxi minimum ₹31 → ₹33,
    ₹21.90/km; 25% night surcharge midnight–5 am; AC taxi +10%. [Time Out Mumbai F]
  - Bengaluru (Karnataka order, ~2024): auto ₹30 first 2 km + ₹15/km; cabs ₹100 for first 4 km + ₹24/km (vehicles
    <₹10 lakh), ₹115 + ₹28/km, ₹130 + ₹32/km. Airport → Indiranagar app quotes ₹759–914. [Deccan Herald / inkl S]
  - Generic guide (2025): meter minimum ₹30–50, ₹15–25/km; ~₹100–150 for 5 km un-metered. [indiasomeday F]
  - Extra demands: "₹30 extra" for traffic (Bengaluru 2015) [thelogicalindian F]; people "adjust" ₹20–50 extra;
    app rider paid ₹360 fare + ₹50 + another ₹50 (Hyderabad). [Business Today / Asianet S]
- **Phrases:** *meter se chaloge?*, *kitna loge?*, *meter kharab hai* (claim), *tees rupaye extra*, *chhutta nahi hai*.
  (The specific phrase "meter se chalo" was not found in a source — **my inference** that it is common.)
- **Bargaining/rounding:** stands give more negotiating leverage than hailing; round-up ₹10–20. [indiasomeday F]

## 3. Food delivery and e-commerce (COD, returns, refunds)

- **Who:** customer ↔ delivery agent (COD cash/UPI at door); customer ↔ customer-care (refund/cancellation).
- **Purpose:** pay COD amount, get change, dispute charges, chase refund.
- **Flow (COD, my inference):** agent states amount ("₹649 hua sir") → customer asks change for ₹500/₹2000-type
  note or pays UPI → agent confirms. **Flow (refund):** order ID → item missing / cancellation → agent offers
  partial refund / wallet credit → customer insists on original payment mode.
- **Amounts:** order total, platform fee, delivery fee, cancellation fee, refund amount, COD handling fee.
- **Figures:**
  - COD ≈ 60–65% of Indian e-commerce orders (ET Prime 2024 via Razorpay); Meesho COD 88.7% (FY23) → ~63% (Q1 FY27);
    Diwali 2025 prepaid 46% → 52%. [Razorpay S; ClickPost S]
  - Flipkart once charged a flat ₹5 COD handling fee (date unclear); govt probe into COD fees Oct 2025. [inkl/Livemint S; Odisha Bytes S]
  - RTO: 25–30% of COD orders vs 2–3% prepaid (Razorpay estimate). [Razorpay S]
  - Platform fee: Swiggy ₹14.99 → ₹17.58 (Mar 2026); Zomato ₹14.90 + GST; earlier tests at ₹6 and ₹10. [Business Today / 5paisa / Outlook Business S]
  - Complaints of 100% cancellation fees; refunds should go to original payment mode under CPA 2019 / E-commerce
    Rules 2020 (per a consumer-rights wiki). [consumercomplaints.in S; righttoinformation.wiki S]
- **Phrases (my inference):** "COD hai, change rakhna", "refund kab aayega", "wallet mein nahi, account mein chahiye",
  "₹17 platform fee kyun laga".

## 4. Rent, deposit, brokerage, maintenance

- **Who:** tenant ↔ landlord / broker; tenant ↔ landlord at move-out (deposit refund).
- **Purpose:** negotiate rent and deposit; brokerage; maintenance; deductions at exit.
- **Flow:** broker quotes rent + deposit + maintenance → tenant negotiates deposit ("deposits are usually negotiated
  on the spot") → brokerage ~1 month → agreement → at exit, landlord lists deductions (painting, cleaning) → dispute.
  [NoBroker forum / Kots S; Business Today S]
- **Amounts / ranges:**
  - Deposit: Bengaluru 6–10 months' rent (example ₹3 lakh on ₹65,000 rent); Mumbai 2–6 months (sources conflict);
    Delhi 2–3 months (one source says 3–6). Model Tenancy Act 2021 recommends 2 months cap. [housing.com / Deccan Herald / NoBroker / Better India S]
  - Brokerage: ~1 month's rent (Kots: 1–2 months). [NoBroker forum, Kots S]
  - Maintenance: ₹499–6,500/month (NoBroker), examples ₹7,000–10,000/month in Bengaluru flats. [NoBroker S]
  - Deduction disputes: ₹1 lakh deposit, ₹19,604 returned (₹80,396 deducted; Bengaluru 2026); ₹51,000 painting
    deduction; ₹82k cut from ₹1.5 lakh including "₹2,000 for lift use" (2025); painting a 3BHK "around 30k" (commenter).
    [Business Today, Free Press Journal, Deccan Herald S]
  - Rent stamp duty (Karnataka, ≤11 months): 0.5% × (annual rent + deposit), capped ₹500. [NoBroker S]
- **Phrases (my inference):** "rent pachchees hazaar, deposit dus mahine ka", "dhai lakh deposit", "brokerage ek mahine
  ka", "maintenance alag se", "painting ke pachaas hazaar kaat liye".

## 5. Domestic help, driver, daily-wage labour

- **Who:** employer ↔ maid / cook / driver; contractor ↔ mistri / helper (labour chowk).
- **Purpose:** agree monthly salary per task / per house, annual hike, advance, daily rate.
- **Amounts / ranges:**
  - Maid avg ~₹6,000 (Delhi), ₹7,000 (Mumbai); cook >₹8,500 Mumbai (Quartz, ~2016 data). Drivers ₹9,500 (Ahmedabad)
    to ₹13,000 (Mumbai) in the same era. [qz.com S; IndiaTV S]
  - Bengaluru per-task (Blind posts, ~2023–24): maid ₹4,500–5,000; cook ₹4,000–10,000; car cleaner ₹600–2,000. [teamblind S]
  - r/india Aug 2024: full-day maid at ₹7,000/month, no holidays. [reddit mirror S]
  - Gurgaon society fixed ₹1,000/month for washing utensils twice a day (viral post). [Free Press Journal S]
  - Full-time agency maid Gurgaon ₹14,000–18,000 (2025, commercial); metros part-time ₹2,500–6,000, full-day
    ₹12,000–25,000 (platform blog, commercial). [dev.to / snabbit S]
  - 2024: household-worker min salary +7.6%, cooks +11% (WorkIndia data). [Daily Excelsior S]
  - Statutory min wages (unskilled, 2024; planner site): Delhi ₹17,494/month, Mumbai ₹14,160, Bengaluru ₹14,400. [vyaktigatvikas S]
  - Daily wage: rural male mason ~₹592/day, general construction ~₹411/day (Labour Bureau 2023); central min wage
    (Area A, Apr 2024) ₹862 unskilled/semi-skilled, ₹1,028 highly skilled; skilled mason ₹900–1,100 Mumbai, ₹400–600
    tier-3 (commercial est. 2026). [officechai / CEIC / infralens S]
  - MGNREGA 2025-26: ₹241 (lowest) to ₹400/day (Haryana); Kerala ₹346 → ₹369. [Onmanorama S]
- **Phrases (my inference):** "bartan-jhaadu ke chaar hazaar", "is saal paanch sau badha do", "advance do hazaar chahiye",
  "dihaadi saat sau".

## 6. Mobile recharge and DTH

- **Who:** customer ↔ recharge shop; customer ↔ telecom/DTH care.
- **Amounts:** plan prices (odd-ending: 189, 299, 349), validity days, data per day.
- **Figures (hike effective 3 Jul 2024):** Jio cheapest monthly ₹155 → ₹189; Jio 1.5GB/day ₹239 → ₹299; 2GB/day
  ₹299 → ₹349; Airtel 1GB/day ₹265 → ₹299; 1.5GB/day ₹299 → ₹349 (sources conflict on Airtel). Jio postpaid
  ₹299 → ₹349, ₹399 → ₹449. [Telangana Today / Business Today / Smartprix S]
- DTH: Tata Play from ~₹60/month; Hindi packs ₹67–199; 200+ channel pack ₹289 (2026 list); NTO 3.0 raised bouquet-channel
  cap ₹12 → ₹19. [Cashify S; MySmartPrice S]
- **ASR note (my inference):** plan prices are read digit-group style in English ("two ninety-nine", "three forty-nine")
  as often as Hindi ("teen sau unchaas"); good test of 2-9-9 vs 2-99 vs 299.

## 7. Electricity / water / gas bills

- **Electricity (Delhi):** free up to 200 units/month since 2019; 50% subsidy for 201–400 (continued 2025–26).
  TPDDL slabs (2023, forum): ₹3/unit (0–200), ₹4.5 (201–400), ₹6.5 (401–800), ₹7 (801–1200), ₹8 (>1200). [Scroll / housing.com / NoBroker forum S]
- **LPG 14.2 kg (Delhi):** ₹410.50 (Mar 2014, subsidised); ₹466.5 (Sep 2016); ₹819 (Mar 2021); ₹853 (Apr 2025);
  ₹913 (Mar 2026); ₹942 later in 2026. [Lokmat / Statesman / IOCL / goodreturns S]
- **Water:** no source found → Gap.
- **Phrases (my inference):** "do sau unit tak free hai", "is baar bill aath sau tirpan aaya", "cylinder nau sau
  bayaalees ka ho gaya".

## 8. School / college / tuition fees

- **Figures:** DPS Dwarka annual fee ₹93,400 (2020) → ₹1,89,096 (2025-26); hikes of ₹7,000 and ₹9,000 per month reported.
  Delhi fee-regulation Act (Dec 2025) caps registration ₹25, admission ₹200, caution money ₹500. [careers360 / capitalfm S]
- Coaching: NSS CMS 2025 avg household spend ₹2,409/student/year all-India, ₹5,643 Delhi (averages, likely include
  non-takers). Class 10 coaching ₹5,000–15,000/month (listing site); ₹12,000–20,000 for metro tutoring (vendor).
  Home tuition listings from ~₹1,000/month. [careers360 / collegedunia / supertutor / IndiaMART S]
- **Phrases (my inference):** "quarterly fee saadhe aathaarah hazaar", "admission ke do sau", "tuition ke teen hazaar
  mahina".

## 9. Hospital / clinic / pharmacy

- **Figures (NSS 75th round, Jul 2017–Jun 2018):** avg hospitalisation ₹20,135 (rural ₹16,676, urban ₹26,475);
  government ~₹4,452 vs private ~₹31,845; out-of-pocket ₹15,937 rural, ₹22,031 urban. [MoSPI PIB / Down to Earth / Business Standard S]
- Advance deposits: Pune case of ₹10 lakh advance demand (2025) led PMC to bar advances for emergencies; Bhopal
  hospitals demanding deposits despite cashless insurance. [Medical Dialogues / Free Press Journal S]
- Jan Aushadhi generics 50–80% cheaper; 18,646 kendras (Feb 2026). [PIB / IBEF S]
- Clinic consultation fee and chemist discounts: no source found → Gap.
- **Phrases (my inference):** "pehle pachaas hazaar advance jama karo", "bill ek lakh bees hazaar bana", "dawai ka
  bill aath sau saath, das percent discount".

## 10. Real estate (per sq ft, lakh / crore)

- **Figures (2024):** Bengaluru ~₹10,377/sq ft (Q1 2024, up from ₹8,748), other tracker ₹7,536; MMR ~₹20,361 (Q1)
  vs ₹12,600 (other tracker); Pune ~₹9,448 vs ₹7,108. [Business Insider / NoBroker report S] — trackers disagree.
- **Phrases (my inference):** "rate saadhe nau hazaar per square feet", "total ek crore das lakh, all-inclusive",
  "thoda adjust karo, ek crore kar do". Typical flat totals then span ₹50 lakh–₹2 crore (my inference from per-sq-ft × 1,000–1,500 sq ft).

## 11. Weddings, events and gifts (shagun)

- **Shagun amounts:** odd amounts ending in 1 (₹51, ₹101, ₹501, ₹1,001), extra ₹1 = blessing / "continuation";
  also ₹1,100, ₹2,100, ₹5,100, ₹11,000, ₹21,000. Guidance: acquaintance ₹101–501 or ₹1,100–2,100; friend ₹2,100–5,100;
  close friend ₹5,100–11,000; extended family ₹5,100–21,000; close family ₹21,000+. [folksee F; nyota / azafashions / IndiaTV S]
- **Event budgets:** avg wedding ₹36.5 lakh (2024, WedMeGood), destination ₹51.1 lakh; ₹39.5 lakh / ₹58 lakh (2025);
  WeddingWire ₹29.6 lakh (2024); ₹28 lakh (2023); venue ~₹6 lakh (2024). [Outlook Money / ETV Bharat / Business Today / IBEF S]
- **Phrases (my inference):** "gyaarah sau daal do lifafe mein", "ek sau ek ka shagun", "caterer ne per plate
  saadhe aath sau bola".

## 12. Agriculture / mandi / MSP

- **Who:** farmer ↔ arhtiya (commission agent) / trader; farmer ↔ procurement office.
- **Flow:** produce arrives → open auction (bidding per quintal) → arhtiya deducts commission → payment (earlier by
  cheque in 2–3 days; now DBT, sometimes delayed). [Free Press Journal / Down to Earth / Business Standard S]
- **Amounts:** rate per quintal, quintals sold, commission (2.5% in Punjab for wheat/paddy; 2–7% elsewhere),
  market fee, total payout.
- **Figures:** Wheat MSP ₹2,275 (2024-25) → ₹2,425 (2025-26) → ₹2,585 (2026-27)/quintal; paddy common ₹2,300 (2024-25)
  → ₹2,369 (2025-26), Grade A ₹2,389. [ThePrint / RBI / desagri / Tribune S]
  Lasalgaon onion: ₹1,000–1,300/q (spring trough), ₹1,650–1,800 (Feb 2024), ₹3,351–4,525 (Oct 2024), ~₹5,000–5,800 (Nov 2024);
  ₹5,100–5,500 peaks reported. [Hitavada / FPJ / NaPanta S]
- **Phrases (my inference):** "pyaaz chhattees sau quintal gaya", "dhaai pratishat aadhat kat gayi", "MSP chaubees sau
  pachchees".

## 13. Gold / silver

- **Figures (24K per 10 g, annual approx):** ~₹26,300 (2015); ~₹48,650 (2020); ~₹76,000–78,000 (2024);
  ₹1.04–1.33 lakh (2025, sources differ by method); ₹1,24,960 (27 Nov 2026, Kotak Neo); 22K ₹11,456/g same date.
  [Bankbazaar / Paytm / IIFL / Business Today / Kotak Neo S]
- Silver: ₹86,055/kg (1 Jan 2025) → ₹1.08 lakh (mid-2025) → ₹1.5 lakh (Sep 2025) → ₹1.63 lakh (Oct 2025); a
  ~₹2 lakh/kg Delhi record reported (date unconfirmed). Older: ₹47,600–68,400/kg (2020–21). [Business Today / FPJ / Deccan Herald / Business Standard S]
- Jewellery bill = metal value + making charges + GST (+ wastage); buyers check hallmark/HUID. [Kotak Neo / Paytm S]
- **Phrases (my inference):** "aaj ka bhaav ek lakh chaubees hazaar nau sau saath", "making charge baarah percent",
  "chaandi dedh lakh kilo".

## 14. Vehicle purchase / second-hand

- Used two-wheelers: OLX listing averages ~₹47,000 (scooters), ~₹48,500 (Splendor Plus); new Activa 6G ₹72,223
  ex-showroom (2022). Negotiation is normal; levers are mileage, mechanic check, documents, walk-away. [OLX blog / Autocar S]
- Used cars: avg selling price ₹4.50 lakh (2021) → ₹5.66 lakh (2024) → ₹5.47 lakh (2025); 56% of Spinny buyers finance. [Team-BHP / Cars24 / Autocar S]
- **Phrases (my inference):** "last kitna loge?", "paune chhe lakh final", "RC transfer ka alag".

## 15. Small-business supplier calls / udhaar

- **Who:** kirana ↔ distributor salesman; kirana ↔ customer on credit (khata).
- **Credit norms:** distributor → retailer 7–15 days typical; stretched to 30–40 days in slow demand (Nov 2022);
  brand → distributor 15–30 days. [Business Standard / Bloomberg Quint / Kirana Club S]
- Customer credit: 25–40% of kirana transactions on credit (OkCredit estimate); one Delhi shopkeeper logs ~25 credit
  purchases/day and avoided reminding customers for fear of losing them; apps now send automated reminders with UPI
  links. [OkCredit S; Business Today F]
- Khatabook-style reminders: scheduled SMS a day before the collection date; SMS/WhatsApp/email. [Khatabook blog/help S]
- **Phrases (my inference):** "pichhla baaki saadhe teen hazaar hai", "agle hafte de dunga", "aadha abhi, aadha
  Monday", "khaate mein likh lo".

## 16. Government schemes with fixed amounts

- PM-Kisan: ₹6,000/year in 3 instalments of ₹2,000 (Apr–Jul, Aug–Nov, Dec–Mar); since Dec 2018. [india.gov.in / Angel One S]
- Ladli Behna (MP): ₹1,250 → ₹1,500/month (late 2025). Majhi Ladki Bahin (MH): ₹1,500/month, ₹2,100 promised (not approved as of Mar 2025). [ThePrint / FPJ S]
- MGNREGA daily wage (see §5).
- **Phrases (my inference):** "do hazaar ki kisht aayi kya?", "pandrah sau aaye khaate mein".

---

## Summary table

| # | Scenario | Amount types | Typical range (year) | Bargaining? |
|---|---|---|---|---|
| 1 | Vegetables / kirana | per kg, per dozen, per piece, bill total, change | ₹25–150/kg; ₹40–150/dozen; eggs ₹7–8/pc (2023–24); spikes to ₹150/kg | Yes, ₹5–20 steps, round down |
| 2 | Auto / taxi / cab | min fare, per km, lump sum, extras, round-up | min ₹26–50; ₹11–25/km; ₹100–150 per 5 km; airport cab ₹750–920 (2023–26) | Yes (non-meter); "+₹20–50 extra" |
| 3 | Food delivery / COD | order total, platform fee, cancellation fee, refund | platform fee ₹6–17.58 (2023–26); order totals (gap) | No; disputes |
| 4 | Rent / deposit / brokerage | monthly rent, deposit (months × rent), brokerage, maintenance, deductions | deposit 2–10 months; maintenance ₹500–10,000; deposits ₹1–3 lakh | Yes, deposit |
| 5 | Domestic help / labour | monthly per task, annual hike, daily wage | ₹1,000–25,000/month; ₹241–1,100/day (2016–26) | Some |
| 6 | Recharge / DTH | plan price, validity | ₹189–449 (2024); DTH ₹60–289 | No |
| 7 | Utility bills | units, per-unit rate, bill total, cylinder price | ₹3–8/unit; LPG ₹410 (2014) → ₹942 (2026) | No |
| 8 | Education fees | monthly/quarterly/annual fee, admission charges | tuition ₹1,000–20,000/month; school ₹93k–1.89 lakh/yr (2020–25) | Rare |
| 9 | Hospital / pharmacy | advance deposit, bill total, discount | ₹4,452 govt vs ₹31,845 private per stay (2017–18); advances up to ₹10 lakh | Some (bill) |
| 10 | Real estate | per sq ft, total in lakh/crore | ₹7,000–20,000/sq ft (2024) | Yes |
| 11 | Wedding / shagun | odd gift amounts, event budgets | ₹101–21,000+ gifts; ₹28–58 lakh weddings (2023–25) | No (gifts) |
| 12 | Mandi / MSP | per quintal, quintals, commission % | ₹1,000–5,800/q onion; wheat MSP ₹2,275–2,585 | Auction |
| 13 | Gold / silver | per 10 g, per g, per kg, making %, GST | gold ₹26k (2015) → ₹1.25 lakh (2026)/10 g; silver ₹47k–2 lakh/kg | Making charges |
| 14 | Vehicles | listing price, final price | bikes ₹40–75k; used cars ~₹4.5–5.7 lakh avg (2021–25) | Yes |
| 15 | Supplier / udhaar | outstanding balance, part-payment, credit days | 7–40 days credit; balances (gap) | Payment timing |
| 16 | Govt schemes | fixed instalments | ₹1,250 / ₹1,500 / ₹2,000 / ₹6,000 | No |

---

## Sources

Fetched and read directly [F]:
- https://trykaiwa.com/blog/hindi-shopping-market-realistic
- https://www.hindipod101.com/lesson/survival-phrases-21-bargaining-in-india
- https://indiasomeday.com/en/auto-rickshaw-guide-for-foreigners-in-india/
- https://www.timeout.com/mumbai/news/mumbai-auto-and-taxi-fares-rise-from-september-1-check-the-new-rates-090126
- https://www.folksee.com/blog/indian-wedding-gift-ideas-cash
- https://www.businesstoday.in/latest/trends/how-kirana-store-owners-are-getting-neighbourhood-buyers-to-pay-back-dues/story/419521.html
- https://flourishventures.com/research/digitizing-the-corner-shop/india-spotlight/ (little usable content)
- https://thelogicalindian.com/?p=63822
- https://citizenmatters.in/is-candy-a-form-of-indian-currency/
- https://www.thehitavada.com/Encyc/2024/12/21/Egg-prices-touch-all-time-high-of-Rs-8-piece.html

Read through search-result extracts [S]:
- Vocabulary / numbers: https://preply.com/en/blog/grocery-shopping-in-hindi ; https://blogs.transparent.com/hindi/shopping-fruits-vegetables/ ;
  https://openbooks.lib.msu.edu/basichindi/chapter/title/ ; https://www.awalenglish.com/adha-dedh-sawa-fraction-words-in-english/ ;
  https://indiatyping.com/index.php/typing-tips/hindi-counting ; https://taj.oasis.unc.edu/Hindi.Less.14/grammar04.html ;
  https://arxiv.org/pdf/1406.4824 ; https://aclanthology.org/2020.calcs-1.5 ; https://www.outlooktraveller.com/ampstories/destinations/india/10-must-know-phrases-for-your-first-india-trip
- Change / candy: https://zeenews.india.com/economy/no-more-toffees-instead-of-chhuttas-upi-attributed-for-killing-candy-business-in-india-2521672.html ;
  https://www.zeebiz.com/india/news-upi-alone-is-not-behind-the-fall-in-candy-sales-in-india-205446 ; https://www.deccanherald.com/india/karnataka/chocolate-overcome-shortage-coins-2340164
- Vegetables: https://www.business-standard.com/india-news/tomatoes-to-cumin-soaring-prices-put-pressure-on-kitchen-bills-123070400277_1.html ;
  https://www.lokmattimes.com/politics/tomato-soars-to-rs-150kg-in-delhi-household-budgets-take-a-hit/amp ; https://tribuneindia.com/news/govt-cuts-price-of-subsidised-tomato-to-rs-70-per-kg-527133 ;
  https://www.deccanherald.com/india/kg-22-1243197.html ; https://www.goodreturns.in/news/tomato-prices-surge-past-rs-100-per-kg-in-several-indian-cities-1287204.html ;
  https://www.zeebiz.com/economy-infra/news-after-wild-swings-in-tomato-prices-onion-rates-soar-onion-price-news-249795 ;
  https://www.business-standard.com/article/markets/onion-keeps-upward-march-unabated-113102300846_1.html ; https://www.businessinsider.in/fears-of-onion-prices-shooting-up-to-rs-100/kg-linger/amp_articleshow/48619146.cms ;
  https://www.dailypioneer.com/2024/page1/rising-food-prices-cast-a-pall-over-festive-celebrations.html ; https://www.lokmattimes.com/maharashtra/banana-prices-rise-to-a-record-rs-80-dozen-in-mumbai-a475 ;
  https://business-standard.com/amp/article/current-affairs/a-dozen-bananas-likely-to-cost-rs-100-in-delhi-owing-to-heavy-rain-export-122072200251_1.html ; https://www.ceicdata.com/en/india/retail-price-department-of-agriculture-and-cooperation-food-by-cities-eggs
- Transport: https://theprint.in/india/delhi-government-raises-auto-taxi-fares-rs-11-per-km-for-autos-rs-20-for-ac-taxis-beyond-initial-charges/1309382 ;
  https://www.businesstoday.in/latest/story/auto-and-taxi-fares-hiked-in-delhi-check-new-rates-359828-2023-01-11 ; https://www.delhitourism.gov.in/delhitourism/itinerary/autos.jsp ;
  https://www.deccanherald.com/india/karnataka/bengaluru/app-based-rides-30-60-costlier-lately-say-bengalureans-3169977 ; https://www.inkl.com/news/karnataka-government-announces-new-uniform-fare-structure-for-cabs-in-bengaluru ;
  https://www.deccanherald.com/india/karnataka/bengaluru/airport-pickup-rules-ease-yet-high-fares-pinch-travellers-3903750 ; https://businesstoday.in/latest/trends/story/ac-and-polite-drivers-viral-post-slams-bengalurus-autos-and-cabs-after-eye-opening-experience-in-hyderabad-471859-2025-04-13 ;
  https://newsable.asianetnews.com/india/hyderabad-commuters-alarming-stories-of-aggressive-dishonest-auto-cab-drivers-articleshow-943p542
- E-commerce / delivery: https://razorpay.com/blog/cash-on-delivery/ ; https://www.clickpost.ai/blog/cash-on-delivery-statistics-india ; https://www.inkl.com/news/online-shopping-via-flipkart-now-pay-extra-for-cash-on-delivery-orders ;
  https://odishabytes.com/govt-cracks-down-on-hidden-cod-fees-orders-probe-into-amazon-flipkart/ ; https://www.thenewsminute.com/atom/flipkart-introduces-part-payment-cod-orders-reduce-returns-128799 ;
  https://www.businesstoday.in/technology/story/swiggy-hikes-platform-fee-to-rs-1758-per-order-follows-zomatos-recent-increase-522031-2026-03-24 ; https://www.outlookbusiness.com/corporate/swiggy-zomato-increase-platform-fee-to-rs-6-per-order-reports ;
  https://www.consumercomplaints.in/swiggy-unjust-100-cancellation-fee-charged-without-intimation-requesting-refund-complaint-details-c3527336 ; https://righttoinformation.wiki/citizen-help/food-delivery-refund-rights-india
- Rent: https://www.nobroker.in/forum/what-are-the-hidden-cost-while-renting-a-house/ ; https://www.kots.world/blog/what-no-one-tells-you-about-shifting-renting-to-bangalore-for-work ;
  https://housing.com/rent/19009141-1357-sqft-3-bhk-apartment-on-rent-in-hoodi-bengaluru ; https://www.deccanherald.com/business/understanding-security-deposits-in-metro-cities-3373815 ;
  https://housing.com/news/is-10-months-security-deposit-for-rentals-illegal/ ; https://www.thebetterindia.com/112721/11-month-deposit-bengaluru-activist-fighting-fix-citys-rent-woes/ ;
  https://www.businesstoday.in/latest/trends/story/rs1-lakh-deposit-rs19604-returned-bengaluru-tenant-alleges-massive-deduction-by-landlord-542774-2026-07-14 ;
  https://www.freepressjournal.in/viral/bengaluru-tenant-alleges-owner-cut-51000-security-deposit-to-repaint-flat-reddit-post-sparks-debate ;
  https://www.businesstoday.in/latest/trends/story/rs-2000-for-lift-use-bengaluru-man-shares-landlord-nightmare-after-rs-82k-slashed-from-rs-15-lakh-deposit-for-bizarre-reasons-480406-2025-06-14
- Domestic help / labour: https://qz.com/india/675217/the-shocking-way-india-is-underpaying-its-maids-nannies-and-cooks-in-six-charts ; https://www.indiatvnews.com/news/india-maids-worst-paid-in-india-among-domestic-help-drivers-top-list-survey-327495 ;
  https://www.teamblind.com/post/domestic-help-in-india-is-so-underrated-bmzhce45 ; https://cal1.lr.ggtyler.dev/r/india/comments/1eh9oau/the_unacceptable_salary_of_maids_in_india/lfxvfkh ;
  https://www.freepressjournal.in/amp/viral/realtor-gaurav-gupta-reveals-house-help-in-gurgaon-receive-fixed-rates-of-1000-per-month-for-cleaning-utensils ; https://www.dailyexcelsior.com/?p=2032935 ;
  https://dev.to/lifegracious/what-the-cost-of-hiring-a-full-time-maid-in-2025-3dhf ; https://snabbit.com/blog/house-help-salary-in-india ; https://vyaktigatvikas.com/tools/domestic-help-salary-planner ;
  https://deccanherald.com/india/domestic-workers-have-to-work-in-6-households-to-make-minimum-wage-survey-shows-1171621.html ; https://officechai.com/learn/highest-paid-blue-collar-workers-in-india/ ;
  https://www.ceicdata.com/en/india/minimum-daily-wage-rate-chief-labour-commissioner-central-construction-and-maintenance-of-roads-and-buildings ; https://infralens.in/prices/labour ;
  https://www.onmanorama.com/news/india/2025/03/29/mgnrega-wages-revision-kerala-rate.html
- Recharge / DTH: https://telanganatoday.com/jio-and-airtel-announce-tariff-hikes-check-new-prices-for-prepaid-and-postpaid-plans ; https://www.businesstoday.in/technology/news/story/reliance-jio-airtel-price-hike-prepaid-postpaid-users-face-higher-tariffs-as-new-rates-take-effect-435514-2024-07-03 ;
  https://smartprix.com/bytes/airtel-hikes-prepaid-and-postpaid-tariffs-cheapest-daily-data-plan-starts-at-299 ; https://www.pratidintime.com/assambusinessnews/jio-and-airtel-announce-significant-tariff-hikes-check-here ;
  https://cashify.in/tata-play-recharge-plans ; https://www.mysmartprice.com/gear/?p=180082
- Utilities: https://housing.com/news/electricity-rates-in-delhi/ ; https://scroll.in/latest/932495/scroll_in ; https://nobroker.in/forum/what-is-per-unit-cost-of-electricity-in-delhi ;
  https://iocl.com/indane-14Kg-nonsubsid-previous-price ; https://www.lokmattimes.com/national/domestic-cylinder-price-has-doubled-in-last-8-years-a494/amp ; https://www.thestatesman.com/india/despite-subsidy-lpg-cost-rose-2-5-times-8-years-1503088301.html ;
  https://www.goodreturns.in/lpg-price-in-delhi-s10.html
- Education: https://news.careers360.com/delhi-hc-asks-parents-to-deposit-dps-dwarka-hiked-fees-directs-school-to-allow-students-in-classes ; https://capitalfm.africa/rising-school-fees-push-indian-families-to-the-brink/ ;
  https://news.careers360.com/delhi-private-school-fees-hike-act-bill-notify-15-pc-parents-approval-audit-proof-30-days-protest-capital-expenditure-assembly ;
  https://news.careers360.com/cms-education-survey-2025-four-in-ten-delhi-school-students-take-tuition-spend-twice-the-national-average ; https://collegedunia.com/coaching/10th-exam-cbse-institutes ;
  https://supertutor.in/parents/coaching-costs/ ; https://m.indiamart.com/impcat/tutition-centers.html
- Health: https://pib.gov.in/PressReleasePage.aspx?PRID=1593246 ; https://www.downtoearth.org.in/health/private-hospitals-grow-more-expensive-even-as-insurance-coverage-remain-low-nsso-72434 ;
  https://business-standard.com/amp/article/pti-stories/avg-medical-expenditure-at-pvt-hospitals-seven-times-higher-than-govt-ones-report-119112300878_1.html ;
  https://medicaldialogues.in/news/health/hospital-diagnostics/not-to-demand-advance-payment-for-emergency-treatment-pmc-tells-hospitals-146330 ;
  https://www.freepressjournal.in/bhopal/cashless-on-paper-cash-on-the-table-bhopal-private-hospitals-openly-flouting-cashless-insurance-rules-by-demanding-upfront-payments ;
  https://www.ibef.org/news/government-expands-access-to-affordable-generic-medicines-through-18-646-jan-aushadhi-kendras-minister-of-state-for-chemicals-and-fertilizers-ms-anupriya-patel
- Real estate: https://www.businessinsider.in/india/news/average-housing-prices-up-10-in-jan-mar-across-the-top-eight-cities/articleshow/110181627.cms ; https://www.nobroker.in/forum/wp-content/uploads/2025/03/NoBroker-Real-Estate-Buy_Sell-Report.pdf
- Weddings / gifts: https://www.indiatvnews.com/lifestyle/news/know-7-reasons-why-indians-add-one-rupee-coin-in-money-gifting-2024-04-03-924551 ; https://nyota-web.pages.dev/blog/how-much-shagun-wedding/ ;
  https://www.azafashions.com/blog/cultural-significance-of-wedding-gifts-in-indian-traditions/ ; https://www.outlookmoney.com/spend/average-weddings-budget-hits-rs-37-lakh-in-2024-destination-weddings-top-rs-50-lakh ;
  https://www.etvbharat.com/en/lifestyle/yearender-2025-top-wedding-trends-india-enn25120302279 ; https://www.businesstoday.in/india/story/average-cost-of-hosting-wedding-in-india-surges-12-to-rs-28-lakhs-in-2023-432917-2024-06-11 ;
  https://www.weddingwire.in/wedding-tips/annual-wedding-industry-report--c11025 ; https://ibef.org/news/40-of-couples-spend-over-rs-7-5-lakh-us-8-750-on-wedding-venues-online-survey
- Agriculture: https://theprint.in/india/cabinet-hikes-wheat-msp-by-rs-150-to-rs-2425-quintal-for-2025-26/2314290 ; https://website.rbi.org.in/documents/d/rbi/24t_hbs-2024-25_29082025 ;
  https://desagri.gov.in/wp-content/uploads/2025/12/MSP-Statement_English_As-on-12.12.2025.pdf ; https://www.tribuneindia.com/news/india/govt-raises-wheat-msp-by-6-59-to-rs-2585-per-quintal-for-2026-27 ;
  https://thehitavada.com/Encyc/2024/2/21/Onion-prices-fall-by-Rs-150-per-quintal-at-Lasalgaon-mandi.html ; https://napanta.com/commodity-agri-market/maharashtra/onion/lasalgaon ;
  https://www.freepressjournal.in/pune/nashik-onion-prices-hit-5100-but-limited-stocks-restrict-farmers-gains ; https://www.downtoearth.org.in/news/direct-cash-transfer-smooth-in-punjab-but-is-it-a-hit-with-farmers-76866 ;
  https://www.business-standard.com/article/pti-stories/farmers-arthiyas-rue-delay-in-wheat-payment-in-pb-116050201009_1.html ; https://www.inkl.com/news/commission-agents-in-punjab-vexed-over-flat-rate-prices ;
  https://www.freepressjournal.in/indore/open-raw-mango-auctions-on-sweet-note-at-agricultural-produce-market-committee-in-aalirajpur ; https://indianpotato.com/transaction-costs-potato-trading-digital-auctions/
- Gold / silver: https://www.bankbazaar.com/gold-rate/gold-rate-trend-india.html ; https://paytm.com/blog/investment/gold-price-history-in-india/ ; https://www.iifl.com/blogs/gold-loans/gold-price-10-year-trend-india ;
  https://www.adityabirlacapital.com/abc-of-money/gold-price-history-in-india ; https://www.kotakneo.com/gold-rates/ ; https://paytm.com/tools/gold-rates/22k-gold-rates-india/ ;
  https://www.businesstoday.in/personal-finance/news/story/silver-prices-india-cross-110000-per-kg-tariff-threats-rupee-weakness-484280-2025-07-11 ;
  https://www.freepressjournal.in/business/silver-hits-15-lakh-per-kg-for-first-time-gold-surges-1500-to-record-119500-per-10-grams ; https://www.tribuneindia.com/news/business/silver-surges-rs-6000-to-record-rs-1-63-lakh/amp ;
  https://www.business-standard.com/article/markets/gold-prices-jump-to-rs-47-410-per-10-gram-silver-at-rs-47-600-per-kg-120061800146_1.html
- Vehicles: https://www.olx.in/blog/bikes/how-to-evaluate-price-second-hand-bike ; https://olx.in/blog/bikes/used-honda-activa-buying-guide ; https://www.autocarindia.com/bike-news/used-honda-activa-why-should-you-buy-one-423906 ;
  https://www.team-bhp.com/news/indias-used-car-market-shifts-gears-tier-2-cities-drive-62-demand ; https://autocarindia.com/industry/renault-kwid-maruti-swift-hyundai-grand-i10-were-most-popular-used-cars-in-2024-spinny-434071
- Kirana / supplier credit: https://okcredit.in/assets/OkCredit_Annual_Report_2021.pdf ; https://statista.com/statistics/1226143/india-number-of-credit-bills-per-active-kirana-store ;
  https://www.business-standard.com/amp/article/economy-policy/as-rural-demand-weakens-fmcg-distributors-offer-more-credit-to-retailers-122110201397_1.html ;
  https://www.bloombergquint.com/amp/business/consumer-goods-makers-dump-stock-as-lockdowns-ease ; https://kirana.club/resources/gt-credit-risk-collections ; https://kotakneo.com/investing-guide/insights/fmcg-distributor-disruption-quick-commerce/ ;
  https://khatabook.com/blog/use-khatabook-for-faster-returns ; https://sites.google.com/khatabook.com/bizahelpportal/auto-reminder
- Schemes: https://services.india.gov.in/service/detail/pm-kisan-samman-nidhi ; https://www.angelone.in/knowledge-center/savings-schemes/how-often-is-pm-kisan-samman-nidhi-money-released ;
  https://ladakh.gov.in/scheme/pradhan-mantri-kisan-samman-nidhi-pm-kisan/ ; https://theprint.in/india/mp-govt-increases-ladli-behna-scheme-monthly-aid-to-rs-1500-from-rs-1250/2781063 ;
  https://www.freepressjournal.in/bhopal/mp-news-cabinet-hikes-ladli-behna-amount-to-1500-to-be-credited-this-month

---

## Gaps / uncertain

1. **Numbers in Hinglish speech:** no source found on when speakers say amounts in English vs Hindi (e.g. "two
   ninety-nine" vs "do sau ninyaanve"). All such claims above are my inference. Worth a small listening study on
   YouTube market vlogs before fixing dataset ratios.
2. **Real dialogue transcripts:** only one realistic market dialogue (trykaiwa, a language-learning blog) and one
   auto-dispute narrative were read in full. Reddit/Quora threads were not opened directly (only via news coverage or
   search extracts). YouTube bargaining videos were not checked.
3. **Phrases not sourced:** *meter se chalo*, *paav* (quarter kg), *dihaadi*, *aadhat*, *khaate mein likh lo*, *boli*
   (auction call) — common in my judgement but no source read confirms them.
4. **Missing price data:** water bills, clinic consultation fees, chemist discounts, typical food-order totals,
   typical udhaar balances, second-hand bike final negotiated prices, per-plate catering rates.
5. **Conflicting figures:** gold 2025 (₹1.04–1.33 lakh depending on average vs year-end), Mumbai deposit norms
   (2–10 months), property per-sq-ft (trackers differ by up to 40%), Airtel 2024 plan mapping, Delhi govt-hospital
   cost per stay (₹4,072–4,837).
6. **Commercial sources:** domestic-help agency/platform rates, tutoring vendors, OkCredit/Khatabook, and COD share
   estimates come from firms with a stake; treat as indicative.
7. **Regional languages:** sources were almost all Hindi/English; no Tamil/Telugu/Kannada/Marathi/Bengali money
   vocabulary was gathered beyond Hindi.
8. **Some figures date to late 2026** (Mumbai fares, gold rate on 27 Nov 2026, Swiggy fee Mar 2026) — fine for
   "current" prompts but pair them with older ranges when generating historic or rural variants.
