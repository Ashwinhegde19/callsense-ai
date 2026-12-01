# Synthetic Hinglish money-conversation dataset: specification (draft v0.1, 2026-12-01)

Merged from four research notes in `spec/` (number_expressions, finance_scenarios, everyday_scenarios,
speech_patterns). Each item carries an evidence tag: **[A]** attested in a source that was read,
**[W]** weak source (learner/vendor blog or search snippet only), **[H]** hypothesis (our inference, unverified).
Hypotheses are allowed in the data but kept at low rates and tagged in the labels, so their effect can be measured.

## 1. Purpose and size

- Test and train speech recognition and amount extraction on Indian phone conversations that mention money.
- Size: about 3,000 text conversations; about 1,000 of them rendered to audio (two voices per conversation,
  degraded copies added later). Conversations are short: 4–12 turns, 1–5 amount mentions.
- Splits are fixed before generation and never mixed:
  - **train / dev / test** by scenario *template*: about 20% of templates appear only in test.
  - Test audio uses voices, and if possible a TTS model, not used for training audio.
  - A separate **real-call set** (person-verified) is the final check and is not synthetic.

## 2. Scenarios and weights

Weights are initial targets (share of conversations). Finance is weighted higher because it is the product's main use case.

### Finance (60%)
| Scenario | Weight | Amount types | Typical ranges (year) | Hotspots |
|---|---|---|---|---|
| EMI reminder / collection | 10% | EMI, bounce charge, penal interest, partial payment, promise-to-pay | bounce ₹500–1,000 + GST [A] | EMI vs total-with-charges; partial % to ₹ |
| Credit card dues / settlement | 8% | total due, minimum due, late fee, interest, settlement offer | min due 5% (floor ₹200); late fee ₹100–1,300; settlement 10–50% of outstanding [A] | offer → counter → revised; instalments |
| Personal loan offer / servicing | 5% | loan amount, rate %, EMI, processing fee, foreclosure | fee ≤2%; foreclosure 2–6% [A] | sanctioned vs credited; "+GST" |
| Instant loan app recovery | 5% | loan, credited, repayable, daily penalty | ₹1,500–50,000; 1%/day [A] | three different amounts per loan |
| Insurance premium (and refund scam) | 5% | premium, payout, fees | ₹10–14k/yr term; scam fees ₹99k–5 lakh [A] | escalating amounts |
| UPI failure / wrong transfer / refund | 8% | transaction, refund, compensation | examples ₹904–48,600; ₹100/day [A] | double debit, partial return |
| Bank care / ATM | 5% | balance, withdrawal, charges | ₹23/txn beyond free limit [A] | balance vs charge vs withdrawal |
| KYC / OTP / digital-arrest scams | 5% | transfers, "verification" sums | ₹50k–94 lakh per victim [A] | split transfers, OTP digits next to amounts |
| Gold loan | 3% | loan, per-gram, interest | LTV 75–85%; 9.9–24% p.a. [A] | rate depends on payment frequency |
| Microfinance / chit fund | 3% | weekly/monthly instalment, bid, dividend | avg loan ₹50–55k [A] | weekly vs monthly |
| Salary / PF / tax | 3% | gross, net, PF, TDS, refund | PF 12% of basic [A] | expected vs shown |

### Everyday (40%)
| Scenario | Weight | Amount types | Typical ranges (year) | Hotspots |
|---|---|---|---|---|
| Vegetables / kirana bargaining | 6% | per kg, per dozen, total, change | ₹25–150/kg (2023–24) [A] | ₹5–20 steps, unit dropped ("chaalis ke") [A] |
| Auto / taxi / cab | 5% | fare, per km, extras | min ₹26–50; ₹11–25/km (2023–26) [A] | meter vs fixed; round-up |
| Food delivery / e-commerce COD, refunds | 4% | order total, fees, refund | platform fee ₹6–18 (2023–26) [A] | disputes |
| Rent / deposit / brokerage | 4% | rent, deposit (months × rent), maintenance, deductions | deposits ₹1–3 lakh [A] | deposit deductions |
| Domestic help / labour wages | 3% | monthly, daily wage, hike | ₹1,000–25,000/month; ₹241–1,100/day [A] | advance, deductions |
| Recharge / DTH / utility bills | 4% | plan price, bill, units | plans end in 9: ₹189–449 (2024) [A]; LPG ₹942 (2026) [A] | plan confusion |
| School / tuition / hospital fees | 4% | fee, advance, bill, discount | tuition ₹1,000–20,000/month [A] | instalments |
| Real estate / vehicles | 3% | per sq ft, total in lakh/crore | ₹7,000–20,000/sq ft (2024) [A] | per-unit vs total |
| Shagun / wedding | 2% | odd gift amounts | 101, 501, 1,100, 2,100, 5,100, 11,000 [A] | odd numbers |
| Mandi / MSP / farmer | 3% | per quintal, quantity | wheat MSP ₹2,275–2,585/quintal [A] | "X sau quintal" |
| Gold / silver price talk | 1% | per 10 g, making % | ₹1.25 lakh/10 g (2026) [A] | per-gram vs total |
| Supplier / udhaar follow-up | 1% | outstanding, part payment | (no source for balances) [H] | running balance |

Prices are tied to a year in each conversation (2012–2026), because prices changed a lot over 15 years.

## 3. How amounts are said (target shares of amount mentions)

| Form | Example | Evidence | Target share |
|---|---|---|---|
| Hindi words, standard | चार हज़ार पाँच सौ | [A] | 30% |
| Thousands said as hundreds | बारह सौ, ग्यारह सौ सत्तर, पच्चीस सौ | [A] (farmers, politicians) | 12% |
| Fraction words | डेढ़ सौ, ढाई हज़ार, सवा लाख, साढ़े तीन हज़ार, पौने दो लाख | [A] | 12% |
| English number words inside Hindi | "two thousand five hundred", "twelve hundred" | [W] (no frequency data) | 15% |
| lakh / crore with decimals | "one point five lakh", "डेढ़ लाख", "1.2 crore" | [A] written, [W] spoken | 6% |
| Ranges with shared unit | बारह-पंद्रह सौ, सौ-डेढ़ सौ, दो से तीन हज़ार | [A] | 5% |
| Approximation | करीब, लगभग, around, एक-आध | [A] karib, ek-aadh; [H] lagbhag, around | 4% |
| Slang | पेटी (1 lakh), खोखा (1 crore), छुट्टा/खुले (change) | [A] | 2% |
| Digit-pair shorthand | "छत्तीस-पचास" for 3,650 | [H] not found in any source | 2% (tagged) |
| English shorthand | "fifteen K", "2k", "bucks" | [W] written only | 2% (tagged) |
| Per-unit rates without "प्रति" | "चालीस रुपये किलो", "बारह सौ क्विंटल", "दो रुपये सैकड़ा" (2%/month) | [A] | 10% |

Distractor numbers (not money) appear in about 40% of conversations: dates ("पाँच तारीख"), times
("साढ़े तीन बजे" — same words as ₹3,500 [A]), phone/OTP/account numbers read digit by digit with
"double" for repeats [A/W], percentages ("दस percent", "फ़ीसदी"), counts and durations.

## 4. Conversation phenomena (target rates per conversation)

- **Self-correction of an amount:** 15%. Editing terms "नहीं नहीं", "sorry", "मतलब", "I mean" are [H]; disfluency structure is [A] (DISCO corpus).
- **Read-back / confirmation:** 30%. "आपने बोला 2,450, सही है?" then a repeat in another form [A] (read-back habit), wording [H].
- **Negotiation (offer → counter → final):** 20%, mainly bargaining, settlements, rent.
- **Several amounts with different roles:** 50% (e.g. EMI + bounce charge + total).
- **Repeat requests / bad line:** 15%. "फिर से बोलिए?", "आवाज़ नहीं आ रही", rising "हाँ?" [A].
- **Fillers and backchannels:** most turns. हाँ / हाँ जी / अच्छा / ठीक है / hmm; "uh" more than "um"; never turn-final [A].

## 5. Speakers

- Roles: agent, customer, shopkeeper, driver, landlord, recovery agent, scammer, family member.
- Persona attributes: age (younger speakers switch whole clauses and use more English; older speakers insert English nouns [A]),
  urban/rural, region (Bihari, Mumbai, Haryanvi, Marwari, Hyderabadi, South Indian speakers of Hindi: lexical cues only [A/W]).
- English share per turn: 15–35% tokens for urban/agent turns, lower for rural/older personas [A ranges; H targets].
  English enters as nouns (account, EMI, payment, refund, OTP) and "X karna" verbs [A].
- Honorifics: ji, sir, madam, bhaiya, didi, aunty [A].

## 6. Text and labels

- **Reference transcript:** mixed script, Hindi in Devanagari and English in Latin, matching MUCS/CoSHE [A].
  Numbers are written as spoken words (the spoken form *is* the reference); a parallel normalised field holds digits.
- **Per amount mention:** `value_inr` (or `min`/`max` for ranges), `spoken_text` span, `turn`, `speaker`,
  `type` (emi, fee, refund, price, balance…), `role` (offered, countered, final, corrected_away, mentioned),
  `unit` (total, per_kg, per_quintal, per_month, percent_per_month…), `form` (from §3), `evidence_tag`.
- **Per conversation:** scenario, template id, year, personas, `final_amount` (if the call settles on one), split.
- **Non-money numbers** are labelled too (type: date/time/phone/otp/percent/count), so extraction can be scored for false positives.

## 7. Quality gates (a conversation is kept only if it passes all)

1. **Label check:** every labelled amount is recovered from its own text by `scripts/amount_scoring.py`
   (scorer extended for ranges, slang, "सैकड़ा", English shorthand; extensions get unit tests first).
2. **Consistency check:** a second LLM pass, with no access to the labels, extracts the amounts; disagreements go to review.
3. **Realism review:** a person reads a random 5% of text conversations before any audio is made.
4. **Audio check:** after TTS, two ASR models from different developers (Tara, Nemotron) must recover
   every amount on clean audio (the project's machine-check rule); failures are listened to.
5. **Listening check:** a person listens to a random 5% of audio clips; mis-spoken clips are rejected, not edited.

## 8. Known gaps (from the research)

- No source gives how often amounts are said in English vs Hindi. The 15% English share is a guess to be checked
  against real calls or YouTube market/auto vlogs.
- No public real Hinglish customer-service call transcripts exist; most dialogue wording is our construction.
- Digit-pair shorthand, "fifteen K", "bucks", Hindi self-correction terms: unattested in speech.
- Fees and rates change often; figures are tied to a year and re-checked before use as labels.
