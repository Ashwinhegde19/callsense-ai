# Banking, lending and fintech money talk in India: scenario spec for synthetic Hinglish calls

Purpose: ground a synthetic Hindi-English (Hinglish) phone-call dataset for testing ASR and monetary-amount
extraction. Research date: 2026-12-01. Every figure comes from a source in the Sources list. Anything not from a
source is tagged **(my inference)**. Fees and rules change often, so each range carries a year where known.

How sources were read: **[F]** = page fetched and read; **[S]** = read only through search-result extracts
(title plus quoted passages). Treat [S]-only claims as weaker. Source IDs (e.g. F7, S12) point to the Sources list.

Phrase lists: lines in *italics with a source tag* are attested in a source. Untagged example lines are
**(my inference)**, written to match the attested vocabulary. Real call transcripts were not available (see Gaps).

---

## 0. Cross-cutting features (apply to every scenario)

**Indian number system and spoken amounts**
- Lakh = 1,00,000; crore = 1,00,00,000; arab = 100 crore. Digits group 3 then 2 from the right (₹1,50,000 =
  "1.5 lakh"). Hindi: *hazaar*, *lakh*, *karod*, *arab*. [F28]
- Fraction multipliers in speech: *sawa* (+¼, *sawa lakh* = 1,25,000), *dedh* (1.5), *dhai* (2.5, *dhai sau* = 250),
  *saadhe* (+½, *saadhe teen* = 3.5), *paune* (−¼, *paune aath* = 7.75). [S30]
- Forum users write amounts as "2.30 lakh", "1.1 lakh", "70K", "16.5k", "48600rs", "₹1,64,000" in the same thread.
  [F15, F16, F18] **(my inference)** Spoken equivalents will mix "do point three lakh", "sattar hazaar",
  "seventy K", "solah hazaar paanch sau" and "sixteen point five".
- English stays English inside Hindi sentences for finance terms: EMI, NEFT, UPI, statement, due date. [F27]
  Example utterance: *"Credit card ka statement aaya kya? EMI due date kab hai?"* [F27]
- Percentages and rates are said alongside rupee amounts (interest "3.75% per month", processing fee "up to 2%",
  settlement "30%"). [F7, F13, F16]

**Recurring India-specific terms (the vocabulary the dataset must cover)**
| Term | Meaning | Source |
|---|---|---|
| EMI, *kisht/kist* | monthly instalment | F14 (Hindi), F27 |
| minimum amount due / MAD | smallest card payment that avoids late fee | F5, F6 |
| total amount due / statement balance | full card bill | F5, F7 |
| late payment charges | slab fee on card | F7 |
| NACH / ECS / auto-debit bounce, *EMI bounce* | failed mandate debit | F13, F14 |
| bounce charge, *bounce shulk*, *jurmana*, *dand shulk*, penalty | fee per bounce | F13, F14 |
| penal charges / penal interest | overdue charge | F13, S11 |
| foreclosure / pre-closure / part-prepayment charge | early-repayment fee | F13, S16 |
| processing fee | upfront loan fee | F13, F24 |
| *baqaya / bakaya* | outstanding | F14 |
| DPD (days past due), NPA | delinquency stage | F5, F15, F16 |
| OTS / one-time settlement, "settled" vs "closed", NOC | settlement vocabulary | F15, F16, S9 |
| CIBIL | credit score | F15, F16 |
| UTR number, reversal, chargeback | UPI / bank dispute | F18, S19 |
| T+1, T+5 | reversal deadlines | F8 |
| LTV, per-gram rate, auction | gold loan | F11, F12 |
| chit value, *bid*, dividend, foreman commission | chit funds | F22 |
| 1930, cybercrime.gov.in | fraud helpline / portal | F18, F19, S21 |

**Where amounts go wrong in calls (general pattern)**
- Several amounts of the same kind appear in one call: total due vs minimum due vs late fee; outstanding vs
  settlement offer vs partial "token" payment; loan sanctioned vs amount credited after deductions vs amount to
  repay. [F5, F16, F24] **(my inference)** These are the main confusion points for amount extraction. Label each
  amount with its role, not just its value.
- Charges are quoted "plus GST" (18%), so the spoken amount and the debited amount differ. [F7, F13, F14, F24]

---

## 1. EMI reminder and loan collection (bank / NBFC personal, consumer, vehicle loans)

- **Who:** tele-caller or collection agent (bank staff or third-party agency), AI voice bot (newer), borrower;
  sometimes a field recovery agent or a family member of the borrower. [F2, F17, S27]
- **Purpose:** remind before or on the due date; recover an overdue EMI and charges after a bounce; push a
  "promise to pay" (PTP) date; later, offer restructuring or settlement.
- **Typical flow (my inference, built on the rules below):** identify self and lender → confirm borrower →
  state overdue EMI and charges → ask reason (job loss, medical, salary delay) → ask for full or partial payment
  today → negotiate amount and date → share payment link / UPI → read back amount and date → warn of
  consequences (CIBIL, further charges).
- **What agents may and may not say (RBI):**
  - No intimidation or harassment, verbal or physical; no threatening or anonymous calls; no false or misleading
    representations; no persistent calling; no calls before 8 am or after 7 pm (RBI notification, 12 Aug 2022).
    [F1, F2]
  - No public humiliation; no intrusion into the privacy of family, referees and friends; no inappropriate
    messages on mobile or social media. [F2]
  - Banks must tell the borrower which agency is assigned; agents must carry an authorisation letter and the
    bank's notice. [F2]
  - New "Conduct of REs in Recovery of Loans" rules effective 1 Jan 2027: calls and visits 8 am–7 pm unless the
    borrower asks otherwise; no repeated calls, calls from unknown numbers, or contacting family, friends or
    colleagues; one day's notice before first visit; agent carries ID, authorisation letter (with grievance
    officer contact) and notice; calls recorded and borrower told; records kept at least 6 months; avoid contact
    during bereavement, medical emergency or weddings. [F3, F4]
  - Device-lock for loans that financed the device: restriction after 30 days overdue, full after 60; restore
    within 1 hour of payment, else ₹250 per hour compensation (capped by loan amount). [F3]
  - Microfinance loans have their own rule: calling before 9 am or after 6 pm counts as harsh practice. [F23]
- **Amounts and realistic ranges:**
  | Amount | Range / example | Source |
  |---|---|---|
  | EMI bounce charge (bank PL) | ₹500 per bounce (ICICI, plus GST) | F13 |
  | EMI bounce charge (housing finance) | ₹750 first, ₹1,000 second bounce on same instrument (+GST) | F14 |
  | Bounce charge, illustrative | ₹500–₹1,500 per bounce (developer guide, not RBI) | S11 |
  | Penal interest on overdue EMI | 5% p.a. (ICICI) | F13 |
  | Non-maintenance of payment mode | ₹800 (ICICI) | F13 |
  | RBI cap on penal charges | none set; no penal charge on penal charge (Aug 2023 circular) | S11 |
  | AI bot partial-payment ask | "minimum 30%" of dues | S27 |
  | Unsecured debt piling up | e.g. 18 lakh across cards + personal loans (one family, forum) | F17 |
- **Phrases / vocabulary:**
  - Hindi press terms: *EMI bounce*, *bounce shulk*, *jurmana*, *baqaya rehta hai*, *missed bhugtan*,
    *recovery agent*, *dhamki*, *gaali-galauj*, *utpeedan*, *muavza*. [F4, F14]
  - Forum/borrower register: "recovery agent", "agency", "DPD", "NPA", "settlement", "CIBIL". [F15, F16, F17]
  - Example lines **(my inference)**: "Sir, aapki March ki EMI 12,450 rupaye bounce ho gayi hai, saath mein
    5 sau bounce charge plus GST lag gaya hai." / "Aaj kitna kar paoge? Kam se kam aadha toh kar do." /
    "Main 20 tareekh ko salary aate hi poora kar dunga." / "Total kitna ho gaya ab, charges milake?"
- **Where amounts are corrected, negotiated, repeated or confused:**
  - Borrower asks for "total with charges" vs agent quoting EMI only **(my inference)**.
  - Partial-payment percentage (30%) converted to rupees on the call. [S27]
  - Multiple EMIs overdue: "do EMI plus charges". **(my inference)**
  - Third parties: agent tells relatives or contacts the borrower named them as references, which is now
    barred. [F26, F3, F4]

---

## 2. Credit card dues, minimum due, late fee, settlement

- **Who:** card issuer tele-caller, collection agency agent, borrower (cardholder).
- **Purpose:** remind of statement and due date; collect minimum due; after default, push partial payments,
  then one-time settlement (OTS).
- **Flow (early stage, my inference):** statement generated → reminder call quoting total due, minimum due and due
  date → after due date, call quoting late fee and interest → offer EMI conversion.
- **Flow (late stage, from forum accounts):** recovery agency offers OTS amount → borrower counters lower →
  agent refuses / says "bank policy" → borrower waits weeks → new offer → borrower insists on a settlement letter
  from the bank before paying → pays (sometimes in 2 instalments) → asks for NOC. [F15, F16]
- **Rules that shape what is said (RBI card directions 2022):**
  - Minimum due must avoid negative amortisation. RBI's own example: ₹10,000 balance at 2% monthly interest,
    minimum due ₹250 (₹200 interest + ₹50 charges). [F5]
  - Late fee only after the account is past due for more than 3 days; late fee only on the amount past due, not the
    total amount due; unpaid charges cannot be capitalised (no interest on them). [F5]
  - Bill must allow at least a fortnight to pay; disputed bills explained within 30 days. [F5]
  - Closure within 7 working days or ₹500 per day penalty; unsolicited card billed = reversal plus penalty of twice
    the amount. [F5]
- **Amounts and realistic ranges:**
  | Amount | Range / example | Source |
  |---|---|---|
  | Minimum due | 5% of outstanding, floor ₹200 (HDFC, SBI Card, ICICI, Axis, Kotak); floor ₹100 (IDFC FIRST); HSBC up to 10% for high balances; Amex 2–5% | F6 |
  | Minimum due also includes | EMIs due + past dues + fees/charges | F6 |
  | Revolving interest | 3.0–3.75% per month (36–46% p.a.); HDFC 3.75%/month from Aug 2024 | F6, F7 |
  | HDFC late fee slabs (Aug 2024) | ≤₹100 nil; 101–500 → ₹100; 501–1,000 → ₹500; 1,001–5,000 → ₹600; 5,001–10,000 → ₹750; 10,001–25,000 → ₹900; 25,001–50,000 → ₹1,100; >50,000 → ₹1,300 (+GST) | F7 |
  | Other card fees | 1% on rent/third-party education payments capped at ₹3,000; 3.5% forex markup; EMI processing up to ₹299; ₹50 redemption fee | F7 |
  | Worked "min-due trap" | ₹1,00,000 at 5% min → ₹5,000 first min due, ~₹3,185 interest; ~₹55,000 paid in a year for ~₹19,000 principal reduction | F6 |
  | Settlement offer vs outstanding | ₹1 lakh offered on ₹2.30 lakh (≈43%); borrower counter ₹40–50k; later "can do 70k" | F15 |
  | Reported settlements (one user) | ₹1.1 lakh → ₹9,000; ₹1.7 lakh → ₹20,000 in 2 instalments; ₹1.4 lakh → ₹18,500 in 2 instalments; ICICI ₹3.9 lakh → ₹1.5 lakh offer | F15 |
  | Personal-loan settlements (one user) | average 30–35%, min 20%, max 35% across 12 lenders | F15 |
  | Agent "pay first, settle later" | ₹16,500 × 2 months on ₹1,64,000 outstanding (₹1,50,000 limit), rest "settled at 30%" | F16 |
  | Forum claims on % | "10–15%" possible; "upto 50%" settlement; one user "heard" ICICI needs ≥50% | F15, F16, F17 |
- **Phrases / vocabulary:** "minimum due", "total due", "late fee", "OTS", "settlement letter", "NOC", "DPD",
  "NPA", "settled status", "CIBIL". Attested Hinglish: *"Kitni dpd par settlement hua"* [F15].
  Counter-offer script from a forum comment (paraphrased): can't do 1 lakh, will pay 70K right now, otherwise the
  money goes to other loans. [F15]
  Example lines **(my inference)**: "Total outstanding do lakh tees hazaar hai, minimum due sirf gyaarah hazaar
  paanch sau hai." / "Ek lakh mein close kar dete hain, last offer hai." / "Pachaas hazaar se zyada nahi ho
  payega." / "Letter mail pe bhejiye, phir payment karunga."
- **Where amounts are corrected, negotiated, repeated or confused:**
  - Total due vs minimum due vs late fee in one sentence. [F5, F6, F7]
  - Outstanding "including penalties/charges" vs principal. [F15, F16]
  - Settlement in percent vs rupees; offer, counter, revised offer, instalment split. [F15, F16]
  - Commenters warn a partial payment may be absorbed by penalty interest rather than reduce principal. [F16]
    (Forum opinion, not verified.)

---

## 3. Personal loan offers and servicing (banks / NBFCs)

- **Who:** bank / NBFC tele-sales or DSA agent, existing customer; or servicing agent for foreclosure queries.
- **Purpose:** pre-approved loan pitch; quote EMI, rate, fee; foreclosure / part-payment quote.
- **Flow (my inference):** "pre-approved offer of ₹X lakh" → rate and tenure → EMI quote → processing fee →
  documents / KYC → disbursal amount after fee. Servicing: customer asks foreclosure amount → agent quotes principal
  outstanding + foreclosure % + GST.
- **Amounts and realistic ranges:**
  | Amount | Range / example | Source |
  |---|---|---|
  | Processing fee | up to 2% of loan (ICICI); SBI Xpress Credit 1.5%, min ₹1,000, max ₹15,000 (+GST) | F13, S17 |
  | Interest rate | SBI ~10–15.3% p.a. depending on source/date; banks typically 10–20% | S17, F25 |
  | Foreclosure | 3% of principal outstanding, nil after 24 EMIs (ICICI); 2–6% elsewhere; +18% GST | F13, S16 |
  | RBI 2026 rule | no foreclosure/prepayment charge on floating-rate loans to individuals for non-business use, sanctioned/renewed from 1 Jan 2026 | S16 |
  | Part-payment minimum | 1 EMI (ICICI loans from 1 Jan 2026) | F13 |
  | Cancellation | nil within 15-day cooling-off, else ₹2,500 (ICICI) | F13 |
  | Misc. | cheque/mode swap ₹500; NOC duplicate ₹250; cash at branch ₹100 (ICICI) | F13 |
- **Phrases:** "pre-approved", "processing fee", "foreclosure", "part payment", "lock-in", "EMI", "tenure".
  Example lines **(my inference)**: "Aapke liye teen lakh ka pre-approved offer hai, 10.99 percent pe." /
  "Processing fee kitni kategi? Haath mein kitna aayega?" / "Foreclosure ka amount bata do, principal plus
  charges."
- **Where amounts get confused:** sanctioned amount vs amount credited after fee; rate per annum vs flat;
  foreclosure % "plus GST". [F13] **(my inference)** Agents often say "starting from" rate, customer later hears a
  higher number.

---

## 4. Instant loan apps (digital lending) and their recovery calls

- **Who:** app's tele-caller / recovery agent (often VoIP numbers), borrower, borrower's contacts. [F24, F26, S8]
- **Purpose:** collect a short loan (7–30 days), extension, or penalties; in illegal apps, extortion.
- **Flow (from reports):** small loan credited minus upfront fees → due in a week → calls start near or after due
  date → daily penalty grows → abusive calls, calls to contacts, fake legal notices, morphed photos in illegal
  apps. [F24, F25, F26, S8]
- **Rules:** RBI Digital Lending Directions, 8 May 2025: digitally signed Key Fact Statement with APR and all fees;
  cooling-off window set by lender's board, minimum 1 day (sources conflict on 1 vs 3 days); exit by repaying
  principal + proportionate APR. [S7]
- **Amounts and realistic ranges:**
  | Amount | Range / example | Source |
  |---|---|---|
  | Loan size | ₹1,500; ₹4,000; ₹10,000; ₹10,500; ₹50,000 (Kissht, 1-year) | F24, F26, S8 |
  | Amount owed | ₹1,500 → ₹2,152 in a week (+43%); ₹4,000 → ₹9,050 after moratorium | F24 |
  | Upfront deduction | ₹10,500 loan disbursed as ₹8,022 | F24 |
  | Typical terms (2020) | 7 days to 1 month; interest 25–40%; processing fee 15–20% + 18% GST | F24 |
  | Late penalty | 1% of loan per day; one borrower's overdue charges reached ₹9,792 | F24 |
  | Effective annual rate (unregulated) | ~200–700% | F25 |
  | Harassment stats (expert panel, 10,000 distressed borrowers) | 72% harassed, 67% repeated calls from many numbers, 8% threatened with legal action | F25 |
- **Phrases / vocabulary:** "loan app", "processing fee", "due date", "extension", "legal notice", "contacts",
  "reference". Example lines **(my inference)**: "Paanch hazaar liya tha, account mein teen hazaar saat sau hi
  aaye." / "Aaj ke din tak 9,050 dena hai, warna roz ka 1 percent." / "Maine kisi ko guarantor nahi banaya."
- **Where amounts get confused:** loan amount vs credited amount vs repayment; daily penalty accumulation;
  extension fee vs principal. [F24] **(my inference)** Strong case for "amount A but amount B received" pairs.

---

## 5. Insurance premium calls (genuine) and insurance "refund / bonus" scams

**5a. Genuine renewal / premium reminder**
- **Who:** insurer or agent / bancassurance caller, policyholder.
- **Purpose:** renewal premium reminder, lapse warning, revival.
- **Amounts:** ₹1 crore term cover for a 30-year-old non-smoker ≈ ₹9,800–₹14,000 a year (cover to age 60–65),
  ≈ ₹874/month; smokers pay 60–100% more. [S22] Grace period mostly 30 days (yearly/half-yearly/quarterly) and
  15 days (monthly); some sources say flat 30. [S23]
- Example lines **(my inference)**: "Aapka annual premium 11,600 rupaye 15 tareekh ko due hai, grace period 30 din
  ka hai." / "Monthly mode mein 874 aata hai."

**5b. Fake "insurance refund / bonus / IRDAI" scam**
- **Who:** scammers posing as insurer HQ, "manager", IRDAI or finance-ministry officials; usually elderly or
  long-term policyholders. [F19, S20]
- **Flow (Ahmedabad case, Aug 2025):** caller cites the victim's real policies → claims an agent filed a claim
  for 80% of policy value → "manager" says she paid ₹10.8 lakh premiums and ₹8.7 lakh interest accrued, promises
  ₹19.5 lakh → asks ₹99,227 "processing charges" (paid via QR and transfer) → asks ₹4.4 lakh "GST, refundable"
  → raises payout to ₹24.9 lakh → asks ₹5.1 lakh deposit in an "insurance e-account" → victim reports;
  total lost ≈ ₹5.4 lakh. [F19]
- **Other reported amounts:** ₹28.8 lakh (Navi Mumbai, fake IRDAI, 2023); refund "₹24.8 lakh approved" needing
  ₹6 lakh tax; ₹90 lakh maturity bonus for ₹1.5 lakh processing fee (Delhi). [S20]
- **Phrases:** "processing charges", "GST refundable", "policy value", "maturity bonus", "e-account",
  "acknowledgement number". [F19] IRDAI does not sell policies or ask for money to release bonuses. [S20]
- **Where amounts shift:** the promised payout changes mid-scam (19.5 → 24.9 lakh); fees escalate in steps and
  are paid in parts. [F19] Good template for multi-amount, escalating calls.

---

## 6. UPI payment failures, wrong transfers, refunds, chargebacks

- **Who:** customer ↔ UPI app support / bank customer care / branch; sometimes customer ↔ wrong recipient;
  merchant ↔ customer.
- **Purpose:** money debited but not credited; wrong VPA / account; merchant refund not received.
- **Rules / timelines (RBI TAT, 2019):** UPI P2P debited but beneficiary not credited → auto-reversal by T+1,
  ₹100/day compensation after; UPI merchant debited without confirmation → T+5, ₹100/day after; IMPS → T+1;
  compensation credited automatically. [F8] NPCI circular: chargeback reason code for "debited but confirmation
  not received at merchant"; no compensation for wrong credits or fraud. [S19]
- **Wrong transfer process:** bank cannot reverse a completed credit without the recipient's consent; bank raises
  request → recipient's bank puts lien, recipient asked to confirm (one user said 7 days) → reversal; NPCI portal
  "Incorrectly transferred to another account" with UTR; 1930 / cybercrime.gov.in if fraud. [F18, S18]
- **Amounts and realistic ranges:**
  | Amount | Range / example | Source |
  |---|---|---|
  | P2P UPI limit | ₹1 lakh per transaction | S24 |
  | Higher-limit categories | ₹5 lakh for tax, hospitals, education (verified merchants), some capital-market/insurance | S24 |
  | Wrong transfer (forum) | ₹48,600 sent to wrong UPI by a shop owner (returned); ~₹3,000 (₹300 kept by recipient) | F18 |
  | Debited, not received (forum titles) | ₹6,300 hotel payment; ₹904 credit-line payment took 3 months | S18 |
  | Compensation | ₹100 per day of delay | F8 |
- **Phrases:** "UTR number", "reversal", "dispute raise karo", "refund", "pending", "auto-reverse". Attested:
  *"galti se transfer ho gaye hai"* (forum advice on message to send recipient). [F18] Bank staff reply quoted
  by a recipient: bank "cannot do reversal" for UPI. [F18]
  Example lines **(my inference)**: "Paise kat gaye par merchant ko nahi mile, 6,300 ka transaction tha." /
  "Aapka amount T plus one mein reverse ho jayega, nahi hua toh sau rupaye per day milega."
- **Where amounts get confused:** two near-identical transactions (retry after failure → double debit); partial
  return by recipient; customer reads UTR digits that sound like amounts. **(my inference)**

---

## 7. Bank customer care: balance, charges, failed ATM withdrawal

- **Who:** customer ↔ bank IVR / call-centre agent / branch staff.
- **Purpose:** balance and mini statement; disputed charges (ATM, minimum balance, SMS); failed ATM withdrawal.
- **Rules / amounts:**
  | Amount | Range / example | Source |
  |---|---|---|
  | ATM charge beyond free limit | max ₹23 per transaction from 1 May 2025 (was ₹21), plus taxes | S12 |
  | Free ATM transactions | 5 at own bank; other banks 3 (metro) / 5 (non-metro) per month | S12 |
  | Non-financial ATM txn charge (examples) | ₹10 (Kotak), ₹11 (PNB) | S12 |
  | ATM debited, cash not dispensed | reversal within T+5; ₹100/day after | F8 |
  | Ombudsman compensation (2026 scheme) | up to ₹30 lakh loss + up to ₹3 lakh for time/harassment (was ₹20 lakh / ₹1 lakh) | S25 |
- **Phrases:** *"Mera account balance check karo na, aur last 5 transactions bhi batao"* [F27];
  *"NEFT kaise karte hain?"* [F27]. Example lines **(my inference)**: "ATM se das hazaar nikale, cash nahi aaya
  par account se kat gaya." / "Yeh 23 rupaye plus GST kaunsa charge hai?" / "Complaint number note kijiye."
- **Where amounts get confused:** withdrawal amount vs charge vs balance read in the same call; IVR reading
  balances with paise ("ek lakh do hazaar teen sau chaar rupaye pachaas paise"). **(my inference)**

---

## 8. KYC / OTP fraud, digital arrest and other impersonation scams

**8a. KYC update / account-blocked OTP scam**
- **Flow:** caller posing as bank says KYC is pending, account will be frozen → sends link or app → victim enters
  details / installs remote-access app → caller asks for the OTP → money moved within minutes. [F20, S21]
- **Amounts:** ~₹21 lakh in FDs liquidated during one call; >₹2 lakh after a WhatsApp video call (2024);
  ₹3.1 lakh (Mangaluru, 2023); ₹47.5 lakh case later restored. [F20, S21]
- RBI: never share login, KYC copies, card info, PIN, OTP with unknown persons. [S21]

**8b. Digital arrest**
- **Flow:** caller impersonates CBI / police / RBI / customs; alleges parcel with drugs, money laundering,
  pornography case → keeps victim on video / WhatsApp call → demands transfer for "verification", promised back
  in 24 hours → repeated demands. [F10, S26] Hyderabad student, Nov 2026: 41 transactions over 4 days,
  ₹3.51 lakh. [F10] Other reported losses: ₹45 lakh (84-year-old, Pune), ₹94 lakh (Trichy, 3 instalments),
  ₹31 crore (Bengaluru techie). [S26]
- **Scale:** losses ₹91.14 crore (2022, 39,925 cases), ₹339 crore (2023, 60,676), ₹1,935.51 crore (2024,
  1.23 lakh complaints), ₹210.21 crore (Jan–Feb 2025). [F9] **(my inference, from F9 totals)** average per
  complaint ≈ ₹1.6 lakh in 2024. Total cyber-fraud loss 2024: ₹22,845 crore. [S26]
- **Phrases:** "verification", "RBI account", "safe custody", "money laundering", "case close". [S26]

**8c. Other amount-bearing scams**
| Scam | Amounts | Source |
|---|---|---|
| OLX "army officer" buyer: QR / UPI PIN to "receive" money, then "double amount" QR | several thousand to lakhs; ₹90,000 (Hyderabad), ₹50,000 (Mumbai) | F21, S28 |
| Advance-fee loan: pay fee before disbursal | ₹23,814 fee for ₹5 lakh loan (Pune, 2025); fake Mudra letter ₹2,550 for ₹5 lakh | S29 |
| Income-tax refund SMS / call | refund bait ₹34,251 (2018 SMS); ₹1.5 lakh lost (2026) | S31 |
| Fake GST official / refund pending due to GST | ₹20,000 cash (fake raid); ₹5 lakh extortion; ₹72,300 "GST charges"; ₹4.51 lakh | S32 |
- **Where amounts shift:** the "double the amount" refund trick in OLX scams; split transfers; "refundable" fees
  stacked on each other. [F21, F19] Victims re-state amounts paid so far ("ab tak 3.9 lakh de chuki hoon").
  **(my inference)**
- **Reporting:** 1930 / cybercrime.gov.in. [F18, F19]

---

## 9. Gold loans

- **Who:** gold-loan NBFC / bank branch staff or call centre, borrower; collections for overdue interest;
  auction notice calls.
- **Purpose:** loan amount on pledged gold, interest payment / renewal, top-up, release of gold, overdue and
  auction.
- **Rules (RBI gold & silver collateral directions, 2025; compliance by 1 Apr 2026):** LTV 85% for loans up to
  ₹2.5 lakh, 80% for ₹2.5–5 lakh, 75% above ₹5 lakh; bullet-repayment loans max 12 months, renewable;
  auction after notice, reserve price ≥90% of current value; gold returned same day or within 7 working days of
  full repayment, else ₹5,000 per day compensation; caps of 1 kg gold ornaments, 50 g gold coins per borrower.
  [F11] Loans up to ₹2.5 lakh need no credit appraisal. [S13]
- **Amounts and realistic ranges:**
  | Amount | Range / example | Source |
  |---|---|---|
  | Interest (Manappuram, Oct 2026) | 9.90–12% if paid monthly; 17–20% bi-monthly; 22–24% quarterly; base 24%; annualised 26.82% | F12 |
  | Minimum loan by scheme | ₹10,000 (DS); ₹1.95 lakh (SA+1); ₹5 lakh (MT+5) | F12 |
  | Fees | processing ₹25 + tax; insurance ₹25; postage ₹30; penal 2% p.a. | F12 |
  | Gold price context | ~₹7,300–7,500/gram cited mid-2026 (blog, unverified) | S14 |
- **Phrases (my inference):** "per gram rate", "kitna gram hai", "22 carat", "interest bhar do warna rate badh
  jayega", "renewal", "auction notice", "gold release". Example: "Aapke 40 gram pe 2 lakh 10 hazaar mil sakte
  hain." / "Teen mahine ka interest 12,600 baaki hai."
- **Where amounts get confused:** rate depends on payment frequency, so the same loan has 2–3 quoted rates
  [F12]; grams vs rupees; per-gram rate vs total loan. **(my inference)**

---

## 10. Microfinance group loans and chit funds

**10a. Microfinance (JLG / SHG)**
- **Who:** MFI field / collection officer, women borrowers in a group or "centre", group leader; phone calls for
  missed instalments. [S15]
- **Rules:** collateral-free loan to household with annual income up to ₹3,00,000; total monthly repayments
  across all loans ≤50% of monthly household income; no prepayment penalty; late penalty only on overdue amount;
  pricing factsheet; calls before 9 am or after 6 pm are "harsh". [F23] Karnataka 2025 law against coercive
  micro-loan recovery: up to 10 years jail and ₹5 lakh fine; agents reportedly told not to collect after 6 pm.
  [S33]
- **Amounts and realistic ranges:**
  | Amount | Range / example | Source |
  |---|---|---|
  | Average disbursed per account | ₹50,131 (FY25); ₹51,691 (Q3 FY25); ₹54,956 (Q1 FY26) | S34 |
  | Interest | 22–25% p.a. (HDFC JLG) | S15 |
  | Repayment frequency | weekly, fortnightly or monthly; tenure up to 36 months (IndusInd) | S15 |
  | Instalment, illustrative | ₹50,000 / 24 months at 24% ≈ ₹2,640 monthly, ₹1,215 fortnightly, ₹606 weekly | S15 (search tool's arithmetic, my check needed) |
- Example lines **(my inference)**: "Is hafte ki kisht chha sau chha rupaye, kal centre meeting mein laana." /
  "Do hafte ki baaki hai, barah sau baara."

**10b. Chit funds**
- **Who:** foreman / company staff, subscribers; calls about auction results, instalment due, prize money.
- **Mechanics:** fixed monthly subscription; monthly reverse auction; winner takes chit value minus bid
  (discount); max bid 40% of chit value; foreman commission 5%; remaining discount shared as dividend; prized
  subscriber must give surety for future instalments. [F22, S35]
- **Amounts:** Margadarsi chit values ₹50,000 to ₹1 crore; groups of 25/30/40/50 months and members. [F22]
  Worked example (₹10 lakh, 50 months): instalment ₹20,000; bid 20% = ₹2 lakh; commission ₹50,000; prize
  ₹8 lakh; dividend ≈ ₹3,000 each. [F22, arithmetic from the stated rules]
- **Phrases (my inference):** "chit uthana", "bid kitne pe gaya", "dividend kitna aaya", "is mahine ka net
  instalment". Amounts get confused between gross instalment and net-of-dividend instalment.

---

## 11. Salary, payroll and PF queries

- **Who:** employee ↔ HR / payroll; employee ↔ bank (salary credit); employee ↔ EPFO helpline.
- **Purpose:** salary not credited / delayed; deductions; PF deducted but not deposited.
- **Facts:** employee and employer each contribute 12% of basic pay; employer must deposit within 15 days of the
  month's salary; Form 12 shows deducted vs remitted; EPF grievance portal; helpline 14470 (weaker source). [S36]
- **Amounts (my inference):** gross vs net salary, PF (12% of basic), TDS, reimbursement, arrears, bonus.
  Example: "Basic 25,000 hai toh PF 3,000 katna chahiye, payslip mein 1,800 dikha raha hai."
- **Gap:** no first-hand call data found; scenario is mostly inference.

---

## 12. Tax and GST calls

- Genuine calls are rare in the sources; the main pattern is impersonation: income-tax refund SMS / calls with a
  link (department warns it never asks OTP / bank details), and fake GST officers (fake raids, "pending GST
  charges" to release refunds, fake summons; CBIC asks people to verify the DIN). [S31, S32]
- **Amounts:** see table in §8c. Insurance-scam variant also uses "GST" as a refundable fee (₹4.4 lakh). [F19]
- **Phrases (my inference):** "refund pending hai", "GST charges pehle bharne honge", "DIN number".

---

## Summary table

| # | Scenario | Speakers | Amount types | Typical ranges (source) | Negotiation / correction hotspots |
|---|---|---|---|---|---|
| 1 | EMI reminder / collection | agent / bot, borrower | EMI, bounce charge, penal interest, partial payment, PTP | bounce ₹500–₹1,000 (+GST); penal 5% p.a.; partial "min 30%" (F13, F14, S27) | total with charges vs EMI; partial % → ₹ |
| 2 | Credit card dues / settlement | issuer / agency, cardholder | total due, min due, late fee, interest, OTS offer | min due 5% floor ₹200; late fee ₹100–₹1,300; interest 3–3.75%/month; OTS 10–50% of outstanding (F6, F7, F15) | offer → counter → revised; instalment split |
| 3 | Personal loan offer / servicing | tele-sales, customer | loan amount, rate, EMI, processing fee, foreclosure | fee ≤2% (₹1k–15k at SBI); rate ~10–20%; foreclosure 2–6% (F13, S16, S17) | sanctioned vs credited; "+GST" |
| 4 | Instant loan apps | app agent, borrower, contacts | loan, credited amount, repayment, daily penalty | ₹1,500–₹50,000; +43% in 7 days; 1%/day; 200–700% APR (F24, F25) | three-amount triples |
| 5 | Insurance premium / refund scam | insurer / scammer, policyholder | premium, payout, processing fee, "GST" | ₹1 cr term ≈ ₹10–14k/yr; scam fees ₹99k–₹5 lakh, payouts ₹19.5–24.9 lakh (S22, F19) | escalating, shifting payout |
| 6 | UPI failures / wrong transfer | customer, app / bank, recipient | txn amount, refund, compensation | P2P ≤₹1 lakh; examples ₹904–₹48,600; ₹100/day (S24, F18, F8) | retry double debit; partial return |
| 7 | Bank care / ATM | customer, IVR / agent | balance, ATM amount, charge, compensation | ₹23/txn beyond free; T+5, ₹100/day (S12, F8) | balance vs charge vs withdrawal |
| 8 | KYC / OTP / digital arrest / other scams | scammer, victim | transfers, "verification" sums, fees | ₹50k–₹94 lakh per victim; ₹3.51 lakh over 41 txns (F10, F19, F20, S26) | split transfers, running totals |
| 9 | Gold loan | branch / call centre, borrower | loan, per-gram, interest, renewal, auction | LTV 75–85%; 9.9–24% p.a.; fees ₹25 (F11, F12) | rate varies with payment frequency |
| 10a | Microfinance | field officer, women borrowers | weekly / monthly instalment, overdue | avg loan ₹50–55k; 22–25% p.a. (S34, S15) | weekly vs monthly amounts |
| 10b | Chit fund | foreman, subscriber | instalment, bid, prize, dividend | chit ₹50k–₹1 cr; bid ≤40%; commission 5% (F22) | gross vs net instalment |
| 11 | Salary / PF | employee, HR / EPFO | gross, net, PF, TDS | PF 12% of basic (S36) | expected vs shown deduction |
| 12 | Tax / GST | (mostly scammers) | refund, "GST charges" | ₹34k–₹1.5 lakh; ₹72,300 (S31, S32) | refundable-fee stacking |

---

## Sources

**[F] fetched and read**
- F1 ThePrint, RBI directs recovery agents, no calls before 8am/after 7pm (Aug 2022): https://theprint.in/economy/rbi-directs-loan-recovery-agents-not-to-intimidate-borrowers-no-calling-before-8am-after-7pm/1080375
- F2 Business Standard, Dealing with recovery agents: know your rights (Jan 2025): https://www.business-standard.com/finance/personal-finance/dealing-with-recovery-agents-know-your-rights-study-rbi-guidelines-125011601464_1.html
- F3 Free Press Journal, RBI new loan recovery rules from 2027: https://freepressjournal.in/business/rbi-new-loan-recovery-rules-from-2027-banks-cannot-harass-borrowers-emi-calls-restricted-to-8-am7-pm
- F4 Aaj Tak (Hindi), RBI loan recovery rules Jan 2027 (Aug 2026): https://aajtak.in/business/utility/story/rbi-loan-recovery-rules-emi-default-call-timing-id-compensation-january-2027-dskc-2617350-2026-08-07
- F5 RBI Master Direction, Credit Card and Debit Card Issuance and Conduct (2022): https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx?id=12300
- F6 Cardtrail, Minimum due on credit card India: https://www.cardtrail.in/glossary/glossary-minimum-due-india/
- F7 Economic Times, HDFC credit card charges from 1 Aug 2024: https://economictimes.indiatimes.com/wealth/spend/revisions-to-9-hdfc-bank-credit-card-terms-effective-august-1-late-payment-fees-fuel-transactions-bill-payments-others/printarticle/111315484.cms
- F8 RBI Master Direction, TAT and compensation for failed transactions (2019): https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx?id=11693
- F9 Inc42, Indians lost ₹1,935 Cr to digital arrest scams in 2024: https://inc42.com/buzz/indians-lost-inr-1935-cr-to-digital-arrest-scams-in-2024-govt
- F10 Times of India, Student loses ₹3.5L in digital arrest fraud (Nov 2026): https://timesofindia.indiatimes.com/city/hyderabad/student-loses-3-5l-in-digital-arrest-fraud/amp_articleshow/136268421.cms
- F11 Conventus Law (Cyril Amarchand Mangaldas), RBI directions on lending against gold and silver: https://conventuslaw.com/report/india-fig-paper-no-52-rbi-directions-on-lending-against-gold-and-silver-collateral-a-harmonised-regulatory-framework/
- F12 Manappuram Finance, gold loan interest rates: https://manappuram.com/gold-loan/gold-loan-interest-rates
- F13 ICICI Bank, personal loan service charges: https://www.icici.bank.in/personal-banking/loans/personal-loan/service-charges
- F14 PNB Housing (Hindi), EMI bounce charges: https://www.pnbhousing.com/hindi/blog/emi-bounce-charges-meaning-penalties-ways-to-avoid
- F15 Reddit r/CreditCardsIndia, ICICI card settlement ₹1 lakh on ₹2.30 lakh: https://reddit.com/r/CreditCardsIndia/comments/1vgyr87/icici_credit_card_settlement_after_3_years
- F16 Reddit r/personalfinanceindia, recovery agent asking partial payment first: https://reddit.com/r/personalfinanceindia/comments/1shsaf6/need_advice_on_credit_card_settlement_india
- F17 Reddit r/personalfinanceindia, uncle's 18 lakh debt, recovery agent visit: https://www.reddit.com/r/personalfinanceindia/comments/1lj3j0y/update_my_uncles_18_lakh_debt_nightmare_loan/
- F18 Reddit r/pune, paid 48600 to wrong UPI: https://www.reddit.com/r/pune/comments/1t82iag/i_paid_48600_to_wrong_upi_i_dont_have_contact_to/
- F19 Outlook Money, fake insurance refund scam, Ahmedabad inspector loses ₹5.4 lakh: https://www.outlookmoney.com/personal-finance/fake-insurance-refund-scam-ahmedabad-police-inspector-loses-rs-54-lakh-after-callers-promise-bigger-payout
- F20 The Quint, KYC update scam using OTP: https://www.thequint.com/news/webqoof/kyc-update-scam-using-otp
- F21 Delhi Police cyber cell, OLX fraud: https://cyber.delhipolice.gov.in/OLX.html
- F22 Margadarsi Chit Fund FAQ: https://www.margadarsi.com/faq
- F23 RBI FAQ, Regulatory Framework for Microfinance Loans: https://www.rbi.org.in/Scripts/FAQView.aspx?Id=147
- F24 The Federal, How app-based lenders are harassing borrowers (2020): https://thefederal.com/the-eighth-column/how-app-based-lenders-are-harassing-sucking-borrowers-dry
- F25 Business Today, Interest rates of 200–700%: instant loan apps (Jun 2026): https://www.businesstoday.in/personal-finance/news/story/interest-rates-of-200-700-how-indias-instant-loan-apps-are-trapping-borrowers-538752-2026-06-23
- F26 The News Minute, "They called all my contacts": instant loan apps: https://www.thenewsminute.com/amp/story/telangana/they-called-all-my-contacts-instant-loan-apps-accused-harassing-customers-125751
- F27 Exotel blog, Hinglish conversational AI benchmarks for Indian banks: https://exotel.com/blog/hinglish-conversational-ai-benchmarks-for-indian-banks
- F28 Wikipedia, Indian numbering system: https://en.wikipedia.org/wiki/Indian_numbering_system

**[S] read through search-result extracts only**
- S7 RBI Digital Lending Directions 2025 (index + law-firm summaries): https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx?id=12848 ; https://webiis08.mondaq.com/india/financial-services/1629916/rbi-digital-lending-directions-2025-an-overview
- S8 Loan-app harassment news (Hyderabad ₹4,000; Mumbai ₹10,000): https://www.thenewsminute.com/article/loan-app-torture-pics-hyderabad-woman-who-borrowed-money-morphed-agent-held-164469 ; https://www.freepressjournal.in/amp/mumbai/mumbai-online-loan-app-sends-morphed-nude-photo-to-contacts-of-beautician-who-borrowed-10-thousand-case-registered
- S9 Credit card settlement and CIBIL "settled" status: https://www.paisabazaar.com/credit-score/loan-settlement-and-your-credit-score/ ; https://moneyview.in/cibil-score/does-credit-card-settlement-affect-cibil-score
- S11 Penal charges circular Aug 2023 and NACH bounce: https://rbi.org.in/scripts/FAQView.aspx?Id=162 ; https://javajack.github.io/b2b-lending-india/02-regulatory/penal-charges-worked-examples/ ; https://www.bajajfinserv.in/fix-nach-mandate-failure-charges
- S12 ATM charges ₹23 from May 2025: https://www.business-standard.com/finance/personal-finance/atm-withdrawals-to-cost-rs-23-per-transaction-beyond-free-limit-from-may-1-125033100247_1.html ; https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12111
- S13 Gold loan LTV tiers (news): https://www.businesstoday.in/personal-finance/banking/story/rbi-hikes-ltv-ratio-to-85-for-gold-loans-under-rs-25-lakh-eases-rules-for-small-borrowers-479343-2025-06-06 ; https://taxguru.in/rbi/rbi-issues-gold-silver-loan-directions.html
- S14 Gold loan rate blog (gold price): https://loancalculate.in/gold-loan-interest-rate-calculator/
- S15 Microfinance product pages: https://www.indusind.com/in/en/personal/loans/micro-finance-loans.html ; https://www.hdfcbank.com/personal/borrow/other-loans/sustainable-livelihood-initiative/interest-rates ; https://www.finpage.in/jlg.html
- S16 Foreclosure charges / RBI 2026 prepayment directions: https://www.creditmantri.com/article-personal-loan-foreclosure-charges-fees-rules-process/ ; https://website.rbi.org.in/documents/d/rbi/circularonforeclosurecharges02072025-1-
- S17 SBI personal loan rates / fee: https://www.bankbazaar.com/sbi-personal-loan-interest-rates.html ; https://cleartax.in/s/sbi-personal-loan-interest-rate
- S18 Reddit UPI threads (titles/snippets only): https://reddit.com/r/UPI/comments/1vsrzc7/upi_payment_debited_but_receiver_hasnt_received ; https://www.reddit.com/r/UPI/comments/1trssfc/failed_904_upi_credit_line_transaction_took_3/ ; https://paytm.com/faqs/upi/how-do-i-complain-about-the-wrong-upi-transfer
- S19 NPCI TAT circular / chargeback reason code: https://www.npci.org.in/PDF/npci/imps/circular/2019/IMPS-UPI-I-OC-93-I-FY-19-20-I-Harmonisation-of-Turn-Around-Time(TAT)-and-customer-compensation-for-failed-transaction.pdf
- S20 Insurance/IRDAI impersonation cases: https://www.deccanherald.com/india/maharashtra/two-booked-for-posing-as-irdai-officials-duping-man-of-rs-288-lakh-in-navi-mumbai-2736553 ; https://www.lokmattimes.com/mumbai/mumbai-senior-citizen-loses-rs236-crore-life-savings-in-insurance-scam-a475 ; https://www.godigit.com/life/insurance-fraud-awareness
- S21 KYC scam cases / RBI caution: https://boomlive.in/decode/kyc-scams-are-zooming-how-fraudsters-hijack-bank-accounts-26386 ; https://udayavani.com/english-news/city-resident-loses-rs-3-1l-in-kyc-update-scam ; https://www.business-standard.com/article/current-affairs/reserve-bank-of-india-cautions-against-frauds-in-the-name-of-kyc-updation-121091301045_1.html
- S22 Term insurance premium ranges: https://www.thequint.com/brandstudio/1-crore-term-insurance-cost-at-25-30-35 ; https://joinditto.in/articles/term-insurance/1-crore-term-insurance-premium/
- S23 Life insurance grace period: https://www.policybazaar.com/term-insurance/term-insurance-terminology/grace-period ; https://www.canarahsbclife.com/blog/life-insurance/what-happens-when-you-stop-paying-your-life-insurance-premiums
- S24 UPI transaction limits: https://business-standard.com/finance/personal-finance/upi-users-can-now-send-rs-5-lakh-for-some-transactions-check-details-124091300283_1.html
- S25 RBI Integrated Ombudsman Scheme 2026: https://website.rbi.org.in/documents/d/rbi/reserve-bank-integrated-ombudsman-scheme-2026-160126 ; https://www.angelone.in/news/economy/rbi-rolls-out-integrated-ombudsman-scheme-2026-effective-july-1
- S26 Digital arrest cases and pattern: https://news18.com/cities/bengaluru-news/digital-arrest-for-6-months-duped-of-rs-31-crore-bengaluru-woman-techie-scammed-by-cbi-officers-ws-kl-9713603.html ; https://timesofindia.indiatimes.com/city/pune/84-year-old-retired-teacher-falls-into-digital-arrest-trap-loses-45l/articleshow/136254745.cms ; https://timesofindia.indiatimes.com/city/trichy/senior-citizen-loses-rs-94-lakh-in-digital-arrest-scam-in-trichy/articleshow/136271970.cms ; https://scroll.in/latest/1084796/scroll_in
- S27 Mint "Loan recovery: meet the bot collector" (Magzter excerpt, Dec 2025): https://www.magzter.com/nb/stories/newspaper/Mint-Chennai/LOAN-RECOVERY-MEET-THE-BOT-COLLECTOR
- S28 OLX/army QR scam cases: https://menglish.sakshi.com/news/telangana/fraud-army-officials-rob-hyderabad-fan-90k-151613 ; https://help.olx.in/hc/en-us/articles/10918757322397
- S29 Advance-fee loan scams: https://www.lokmattimes.com/pune/pune-scamster-tricks-victim-into-paying-processing-fee-for-fake-loan-case-registered-a510 ; https://www.digit.in/news/general/pay-rs-2550-and-get-rs-5-lakh-that-viral-mudra-loan-letter-is-fake-and-cost-you-life-savings.html
- S30 Hindi fraction words: https://www.awalenglish.com/awals-english-blog/adha-dedh-sawa-fraction-words-in-english/ ; https://indiatyping.com/index.php/typing-tips/hindi-counting
- S31 Income-tax refund scams: https://www.oneindia.com/india/received-income-tax-refund-messages-beware-it-may-be-fake-2822884.html ; https://www.businesstoday.in/personal-finance/tax/story/tax-refund-scam-alert-how-one-taxpayer-lost-rs-15-lakh-to-fake-refund-delay-message-517400-2026-02-21
- S32 Fake GST official cases: https://studycafe.in/fake-officials-conduct-gst-raid-dupes-rs-20000-294167.html ; https://www.vatupdate.com/2026/04/03/fake-gst-officials-arrested-in-bengaluru-and-kushinagar-for-extorting-traders-using-forged-ids/ ; https://www.deccanchronicle.com/southern-states/telangana/hyderabad-gst-practitioner-scammed-of-rs-451-lakh-in-new-year-fraud-1853106 ; https://www.freepressjournal.in/amp/business/cbic-warns-of-fake-gst-notices-summons-urges-taxpayers-to-verify-din-report-frauds
- S33 Karnataka micro-loan coercive recovery law 2025: https://www.dtnext.in/news/national/microfin-ordinance-sent-to-karnataka-guv-proposes-up-to-10-year-jail-for-violation-821732 ; https://www.casemine.com/act/in/68dbbd81d6f397433e2ca00f
- S34 MFIN Micrometer average ticket size: https://www.business-standard.com/finance/news/microfinance-loan-disbursal-falls-25-to-1-12-trillion-in-fy25-125061101033_1.html ; https://mfinindia.org/assets/upload_image/publications/MicrometerSynopsis/Micrometer%20Q1_FY_25-26_Synopsis.pdf
- S35 Chit fund mechanics (40% cap, 5% commission): https://chitfund.delhi.gov.in/chitfund/what-chit-fund-business ; https://prsindia.org/theprsblog/chit-funds-q-a
- S36 EPF contribution and delayed deposit: https://zeebiz.com/personal-finance/news-epfo-what-an-employee-can-do-if-their-employer-delays-their-pf-contributions-246100 ; https://www.angelone.in/news/epf-deducted-but-not-credited-here-s-what-you-can-do-to-protect-your-hard-earned-money

(Source IDs are not contiguous: S1–S6 and S10 were dropped because they duplicated an [F] source.)

---

## Gaps / uncertain

- **No real call transcripts.** No public Hinglish banking or collection call transcripts were found. Call flows
  are built from rules, news and forum accounts. All example dialogue lines are **(my inference)**. The one Hindi
  call-centre audio dataset seen (InfoBayAI on Hugging Face) is gated and was not inspected.
- **Code-switching of numbers.** No study found on whether speakers say amounts in Hindi or English in banking
  calls. The Exotel blog targets >95% slot accuracy for amounts but gives no data on how amounts are spoken. [F27]
- **Reddit coverage is thin.** Only 4 Reddit threads could be read in full; WebFetch is blocked on reddit.com and
  one thread hit a captcha. Settlement percentages (10–50%) are individual forum claims, not lender policy.
- **2027 recovery rules.** Details (no contact with family, device-lock compensation ₹250/hour) come from news
  reports [F3, F4], not the RBI text itself.
- **Digital lending cooling-off period.** Sources conflict on 1 day vs 3 days. [S7]
- **NACH bounce charges.** No RBI or NPCI cap found; figures are lender-specific (ICICI ₹500, PNB Housing
  ₹750/₹1,000). Bajaj Finserv's NACH page returned 403.
- **Gold loan valuation basis** (30-day average vs previous close) and the bullet-loan renewal conditions were
  not confirmed. Muthoot per-gram page returned 403.
- **Microfinance instalment amounts** are the search tool's arithmetic at an assumed 24% rate, not lender data.
  The MFIN PDF was encrypted / scanned and could not be read directly. Q2 FY26 average ticket size not found.
- **Insurance grace period** split (15 days monthly vs 30 days) is from insurer / aggregator pages; the IRDAI
  master circular was not read.
- **Chit fund foreman commission** may have been raised from 5% to 7% by a 2019 amendment (one source); Margadarsi
  FAQ still shows 5%.
- **Salary / payroll and genuine tax / GST calls**: almost no call-level evidence; scenarios 11–12 are thin.
- **Loan-app figures from 2020** (The Federal) may not reflect post-2022 regulated apps; Business Today 2026
  gives rates but no rupee examples.
- **HDFC personal loan rate and ₹6,500 fee** not confirmed; SBI rate ranges vary by source date.
- **Interest-rate and fee values drift**: re-check any figure used as a hard label in generated data.
