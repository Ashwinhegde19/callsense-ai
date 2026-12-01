# How money amounts and numbers are spoken in Hindi / Hinglish

Research notes for building a synthetic Hinglish speech set that tests ASR on monetary amounts in phone calls.
Compiled 2026-12-01 from web sources (listed per section and in full at the end).

Evidence levels used below:

- **[news-quote]**: a real speaker quoted in a news report (best evidence of real speech).
- **[news]**: journalist's text or headline.
- **[ref]**: dictionary, grammar, Wikipedia, or a language-learning site.
- **[forum]**: Reddit, Quora, or other user posts (mostly written, not spoken).
- **[industry]**: a TTS/ASR vendor's docs or blog. It shows what builders assume, not measured usage.
- **[snippet]**: I saw only the search-result excerpt, not the full page.
- **my inference**: my own reasoning, not stated by a source.

No source gave frequency counts for any expression. "How common" below is therefore qualitative: how many independent sources and registers it shows up in.

---

## 1. Hindi number system as spoken

### 1.1 Units 1–99 are irregular

- Wikipedia says nearly every number 1–99 must be memorised as a separate word. They evolved directly from Sanskrit forms. [ref: Hindustani numerals]
- Each unit has several "combining" forms (allomorphs) inside compounds. For example, 1 can be ik/ikyā/gyā, 2 can be bā/bay, 3 can be te/tir/taĩ, 5 can be pac/paĩ/pand, 7 can be sat/sattā/saĩ/saṛ, 8 can be aṭṭhā/aṛ, and 9 can be un/nav. In compounds, units come before tens. [ref: avtans.com, from Snell 2003]
- The nines from 19 to 79 are "one less than the next ten", with an un- prefix: unnīs 19, untīs 29, untālīs 39, uncās 49, unsaṭh 59, unhattar 69, unāsī 79. But 89 is navāsī and 99 is ninyānve. [ref: Wikipedia; iaintfluent.com]
- Variant spellings and pronunciations listed by Wikipedia:
  - ikyāvan / ikāvan (51)
  - ikyāsī / ikāsī (81)
  - ikyānve / ikānve (91)
  - bānve / bayānve (92)
  - nabbe / navve (90)
- Other attested variants:
  - 49: "unanchaas" on Reddit [forum, snippet] and "unachas" on HindiPod101 [snippet].
  - 6: chhah, which iaintfluent says is "often pronounced 'chhay'" in everyday speech; other sites write chhe. [ref]
  - 100: "ek sau" and plain "sau" are both correct. [ref: iaintfluent]
- Near-homophones that are easy to confuse:
  - **saat** (7) vs **saath** (60). Only the aspiration of the final consonant differs. [ref: iaintfluent; hinglish-vinglish, snippet]
  - **saath** (60) also sounds like saath ("with"). [ref: hinglish-vinglish, snippet]
  - A learner reports mixing up chauntees (34) and chauvalis (44). [ref: blog.wartile.com, snippet; one anecdote]
- Shift to English numbers:
  - Hindi parenting and number sites say children often learn to count to 100 in English first, because the Hindi forms are irregular. [ref: chili-logic.com, kids.codingmarble.com, snippets]
  - Students in English-medium schools know Hindi counting less well. [ref: hindiyatra.com, hindipoem.org, snippets]
  - One learner blog claims "many Hindi speakers themselves reach for the English word past forty". [ref: iaintfluent; unverified claim, no data]
  - A TTS vendor asserts that many urban Hindi speakers say amounts and dates in English even mid-Hindi ("aapka EMI twelve thousand five hundred hai"). [industry: ciriotech]
  - **My inference:** treat 41–99 as the zone where English substitution and Hindi mispronunciation are most likely. No source measured this.

### 1.2 Large units

| Unit | Hindi | Value | Notes |
|---|---|---|---|
| sau | सौ | 100 | "ek sau das" = 110; compounds of sau work as in English without "and" [ref: 19th-c. Hindustani grammar, Wikisource] |
| hazaar | हज़ार | 1,000 | the older grammar also gives **das sau** ("ten hundred") for 1,000 [ref: Wikisource grammar] |
| lakh | लाख | 1,00,000 | pronounced /lɑːkʰ/ [ref: Wikipedia Indian numbering system] |
| crore / karod | करोड़ | 1,00,00,000 | /kə.ɾoːɽ/ [ref: Wikipedia] |
| arab | अरब | 100 crore (10⁹) | kharab = 10¹¹, nil = 10¹³ [ref: Wikipedia]. **My inference:** rare in everyday speech; "sau crore" / "hazaar crore" seem more usual in news. |
| lakh crore | लाख करोड़ | 10¹² | used for very large sums; lakh/crore terms "repeat" for bigger numbers, though inconsistently [ref: Wikipedia] |

- Grouping: three digits, then pairs, so 12,34,56,789 and 1,25,000. [ref: Wikipedia Indian numbering system]
- Formal Indian English publications use lakh/crore for rupee amounts. The RBI used the Indian system for rupees by 2024. [ref: Wikipedia]
- Example: 1,25,000 is said "ek lakh pachchees hazaar" or **"sava lakh"**. [ref: awalenglish; Vartaloop test case ₹1,25,000.50 → "एक लाख पच्चीस हज़ार रुपये पचास पैसे"]
- Example: 3,45,678 is said "teen lakh paintaalees hazaar chhah sau athhattar". [industry: ciriotech]

### 1.3 "Hundreds" for 1,100–9,900 (the *X sau* pattern)

Hindi speakers often say thousands as multiples of a hundred.

| Spoken | Value | Speaker and source |
|---|---|---|
| बारह सौ रुपये प्रति क्विंटल (barah sau rupaye prati quintal) | ₹1,200/quintal | Jharkhand farmers [news-quote: Jagran 2020] |
| ग्यारह सौ सत्तर रुपए (gyarah sau sattar rupaye) | ₹1,170 | farmer [news-quote: Jagran 2020] |
| 12-13 सौ रुपये क्विंटल (barah-terah sau rupaye quintal) | ₹1,200–1,300 | Bihar farmer [news-quote: badalav.com / Prabhat Khabar 2016] |
| 12 सौ रुपये दर | ₹1,200 | Bihar farmers [news-quote: same] |
| पंद्रह सौ रुपये (pandrah sau rupaye) | ₹1,500 | politician's speech [news-quote: Navbharat Times 2025]; video titles [snippet] |
| पच्चीस सौ रुपये (pachchees sau) | ₹2,500 | Facebook post [snippet] |
| "a thousand two hundred rupees" | ₹1,200 | Google's en-IN example of a spoken money form [industry/ref: Google Cloud STT class tokens] |

- These forms appear in farmers' quotes, a politician's speech and social-media titles. That points to a common, cross-register pattern. Jagran's own URL renders "बारह सौ" as "twelve hundred".

---

## 2. Fraction words

| Word | Devanagari | Meaning | Examples |
|---|---|---|---|
| paav / pau | पाव | ¼ | weight: paav kilo = 250 g [ref: indiatyping] |
| aadha | आधा | ½ | aadha kilo = 500 g [ref: indiatyping] |
| paune | पौने | X − ¼ | paune teen = 2.75; paune do lakh = 1,75,000; 3.75 लाख → "पौने चार लाख" [ref: indiatyping; ciriotech; Vartaloop] |
| sava | सवा | X + ¼ | sava lakh = 1,25,000; sava do lakh = 2,25,000; INR 1.25 crore → "सवा करोड़" [ref: awalenglish; Vartaloop] |
| saadhe / saade | साढ़े | X + ½ | saadhe teen hazaar = 3,500; saadhe teen lakh = 3,50,000; 10.5% → "साढ़े दस percent" [ref: awalenglish; Vartaloop] |
| dedh / derh | डेढ़ | 1.5 (fixed) | dedh sau = 150; dedh lakh = 1,50,000 [ref: lighttravelaction; Wire Hindi snippet "डेढ़ लाख रुपये कर्ज"] |
| dhaai / adhaai | ढाई | 2.5 (fixed) | dhaai sau = 250 ("मुझे ढाई सौ रुपए उधार चाहिए"); ₹2.5 lakh → "ढाई लाख रुपये" [ref: awalenglish; Vartaloop] |
| dyodha | ड्योढ़ा | 1.5 times | "लागत का कम से कम ड्योढ़ा दाम" (1.5× the cost) [news-quote: badalav.com 2016] |

### Combination rules

- **saadhe** is used with 3 and above (saadhe teen, saadhe nau). For 1.5 and 2.5 the fixed words dedh and dhaai are used. [ref: indiatyping]
  - One learner site does list "Saade Do = 2.5", so sources conflict. **My inference:** "saadhe do" is rare or nonstandard; prefer dhaai.
- The fraction scales whatever unit follows: sau, hazaar, lakh, crore, or a clock hour.
  - "dedh sau" = 150, "dhaai sau" = 250, "sava lakh" = 1,25,000, "paune do sau" = 175.
  - The last one, paune do sau, is my calculation from the rule; no source used that exact phrase.
- The same words tell time (sava teen = 3:15, paune chaar = 3:45, dedh = 1:30). [ref: indiatyping; Vartaloop "1:15 → सवा एक बजे", "18:45 → शाम पौने सात बजे"]
  - So **saadhe teen** can mean ₹3.5 (lakh/hazaar), 3:30, or 3.5 hours. Context decides. [ref: awalenglish]
- A learner site says these words are mainly spoken (markets, villages, everyday talk), not used in school maths. [ref: awalenglish]
- Fractions also appear inside ranges: "सौ-डेढ़ सौ ट्रक" (100–150 trucks) [news: badalav.com], and "डेढ़ हजार किसान" (1,500 farmers) [news-quote: same].

### Example utterances

These are my constructions, built from the attested patterns above:

- "Bhai, saadhe teen hazaar bhej do abhi."
- "Loan dedh lakh ka tha, ab paune do lakh ho gaya."
- "Sava lakh ki bike li hai."

---

## 3. English number words inside Hindi speech

- **Full English amounts in a Hindi sentence:**
  - A TTS vendor claims this is common among urban speakers: "aapka EMI twelve thousand five hundred hai". [industry: ciriotech]
  - An ASR vendor says customers say the same amount as "do sau pachaas", "two fifty" or "2-5-0". [industry: sevydevy.com]
  - Neither gives data.
- **"Twelve hundred" style:**
  - Google's en-IN spoken-money example is "a thousand two hundred rupees". [ref: Google Cloud STT]
  - Wikipedia notes that saying four-digit numbers in hundreds is common colloquial English (especially American). No source said it is specifically Indian.
  - The Hindi "barah sau" pattern (§1.3) is the Hindi parallel.
- **Decimal lakh / crore in English:**
  - "one point five lakh rupees" appears in Indian finance blogs and articles, e.g. the 80C limit. [news/ref: several pages; written]
  - "two point five lakh" also appears.
  - In Hindi, decimals turn into fractions: "dedh lakh", "dhaai lakh". [industry: ciriotech; Vartaloop]
- **K, L, Cr, LPA abbreviations:**
  - Reddit India posts write "15k per month", "12 LPA", "85 Kpm", "1.2 Cr", "15LPA base… 5L… 12L", "3.5 lpa 27k ish". [forum: r/developersIndia, r/delhi; written, snippets]
  - Companies use K in offer letters (12K = ₹12,000; 100K = 1,00,000). [ref: hrcabin.com]
  - **Not verified:** whether people *say* "fifteen K" or "twelve L-P-A" aloud. I found no source on spoken use; see Gaps.
  - **My inference:** "LPA" is said either as letters ("twelve L P A") or expanded ("twelve lakh per annum"). Both are worth including as test variants, labelled as unverified.
  - TTS normalisers expand "₹5k" to "पाँच हज़ार रुपये" [industry: Vartaloop]. So written "k" is common enough that builders handle it.
- **"Bucks":** no Indian source found; see Gaps.
- **Currency word placement:**
  - "rupaye" usually follows the number ("पाँच सौ रुपये का charge").
  - "Rs 5,000/-" is read "पाँच हज़ार रुपये". [industry: Vartaloop]
  - Paise: "₹249.50" → "do sau unchaas rupaye pachaas paise". [industry: ciriotech]

---

## 4. Shorthand, ranges, approximation, rounding

### Ranges (two numbers in sequence)

- A 19th-century grammar of Hindustani records:
  - Two (usually non-consecutive) numbers mean "about": do-tīn, do-chār = "2 or 3"; āṭh-das = "8 or 10".
  - Adding **-ek** gives approximation: do-ek, das-ek ("about ten"), sau-ek ("about a hundred"). [ref: Wikisource, *A Grammar of the Urdū or Hindūstānī Language*]
  - **My inference:** the -ek form survives in speech ("das-ek din") but I found no modern source.
- Modern attestations:
  - "12-13 सौ रुपये क्विंटल": the multiplier is shared, so this means 1,200–1,300. [news-quote, Bihar]
  - "बारह-पंद्रह सौ रुपये वाली हुडीज़" (₹1,200–1,500 hoodies). [Instagram title, snippet]
  - "बारह सौ, पंद्रह सौ रुपये में किराये का घर". [Threads title, snippet]
  - "1100-1200 रुपए क्विटल" [news, Jagran]; "8 से 9 हजार प्रति बीघा" [news-quote, badalav]; "15-20 दिन" [news-quote, Jagran]; "सौ-डेढ़ सौ" [news, badalav].
  - "2-4 din ki ayyashi" [forum, Reddit].
- TTS guidance says "2-3 din" should be read "do se teen din", not "minus". [industry: ciriotech]
  - So both "do-teen" (bare pair) and "do se teen" ("2 to 3") occur.
  - **My inference:** the bare pair is more colloquial.
- **Ambiguity risk for ASR:**
  - "barah-terah sau" means 1,200–1,300, not 12 + 1,300.
  - "do-teen sau" means 200–300.
  - Transcription targets need a range convention.

### Approximation words

- **ek-aadh / ekaadh (एक-आध):** "one or two, a few".
  - Rekhta gives "some, a few, very few". [ref]
  - WordReference lists एकआध and इक्का-दुक्का for "rare/few". [forum]
  - Used in speech: "Ek-aadh seat se adhik nahin" (BJP insider, TOI 2018); "Ek-aadh seat ke liye mara-mari nahi hoga" (Lalu Prasad, TOI 2014); actor Vikrant Massey "ek-aadh" (HT 2022). [news-quote, snippets]
- **karib (करीब):** "करीब चार क्विंटल धान" (about four quintals). [news-quote, Jagran]
- **amuman (अमूमन, usually):** "धान अमूमन 12-13 सौ रुपये क्विंटल बिक ही जाता था". [news-quote, badalav]
- **lagbhag, around, kuch, takriban:** no source read in this pass. **My inference:** all common; include with a "needs verification" tag.
- **Rounding / ballpark:**
  - Learner advice: "learn the money numbers" das, bees, pachaas, sau, paanch sau, hazaar, because they cover most transactions. [forum: r/travel, r/Hello_Hindi, 2026 snippets]
  - Learner advice: you only need 100, 150, 200…, since the rest are combinations. [ref: lighttravelaction]
  - **My inference:** amounts in casual calls cluster on round hundreds and fraction multiples (dedh, dhaai, saadhe). Weight the synthetic distribution toward those, with a tail of exact amounts (EMIs, bills, OTP-like values).

### Digit-pair shorthand ("36-50" for 3,650)

- **Not found** for money in any source.
- The closest attested pattern is phone numbers read in two-digit pairs: Google's en-IN example "zero sixty six seventy seven four fifty six seven eighty nine" → 06677 456 789. [ref: Google Cloud STT]
- "Two fifty" for 250 is cited by an ASR vendor [industry: sevydevy]. A maths site calls "two fifty" informal, i.e. wrong in formal English. [ref: vedantu, snippet]
- **My inference:** "chhattis-pachaas" for 3,650 is plausible shopkeeper speech but unverified. Mark it as a hypothesis if used.

### Idioms with numbers

- **औने-पौने दर/दाम (aune-paune):** "sold at throwaway prices". The meaning comes from context in badalav ("औने-पौने दर पर अपना सारा धान बेच दिया"). [news]

---

## 5. Slang and regional money terms

| Term | Meaning | Region / register | Currency status | Evidence |
|---|---|---|---|---|
| **peti** पेटी | ₹1 lakh | Mumbai underworld, bookies, Bollywood | well known; used jokingly ("I'm raking in petis", HT) | Frontline 2000 (bookies); TOI 2005 (bookies' code words); Wikipedia Bombay Hindi; HT book extract (from "petty cash boxes", snippet); Quora says from "suitcase" (snippet). Etymology disputed. |
| **khoka / khokha** खोका (pl. khoke) | ₹1 crore | Mumbai underworld → national politics | **current**: the 2022 Maharashtra opposition slogan "50 khoke, ekdum ok" (₹50 crore each); AAP chanted "khokha-khokha" in Delhi | Indian Express 2022; Frontline 2000; TOI 2005; Wikipedia |
| **drum** | ₹10 lakh | bookies (2000) | dated / niche | Frontline 2000 |
| **tijori** तिजोरी | ~₹50 crore | Bombay Hindi | rare | Wikipedia Bombay Hindi |
| **bada rupiya / chhota rupiya** | crore / lakh | Mumbai underworld (2007 update) | niche | TOI 2007 "Bhais speak differently now" |
| **kagaz, patte, lottery** | cash | Mumbai underworld | niche | TOI 2007 |
| **hari patti** हरी पत्ती | money (the green ₹500 note) | Bombay Hindi | dated (that note was demonetised in 2016) | Wikipedia Bombay Hindi; hetalkamdar.com |
| **chhota / bada** | fake ₹500 / fake ₹2000 note | counterfeit rackets, Prayagraj | niche criminal code | TOI 2021 (snippet) |
| **hafta** हफ्ता | protection money / bribe | Mumbai | common in crime talk | Wikipedia Bombay Hindi |
| **kharcha-paani, chai-paani** | bribe, "pocket money" | pan-Hindi | common | Wikipedia Bombay Hindi; HindiPod101 |
| **mutthi garam karna** | to bribe | pan-Hindi idiom | common | HindiPod101 |
| **chhutta / chhutte** छुट्टा | small change | pan-Hindi (Rekhta tags it "colloquial") | **very common** in transactions | Rekhta dictionary; HindiPod101 "छुट्टे रख लीजिए" = keep the change; DNA 2016 demonetisation column "chhutta dhundne nikle the" |
| **khulle (paise)** खुले | change, "loose" money | pan-Hindi | common | Sublearn (snippet); search summary |
| **chillar / reizgari** चिल्लर / रेज़गारी | coins, small change | pan-Hindi | common (chillar); reizgari more formal or dated | Amarkosh, Rekhta (snippet) |
| **chavanni** चवन्नी | 25 paise (= 4 annas) | pan-Hindi | coin withdrawn Aug 2011; word survives in idioms | Wikipedia Slang terms for money; HT; CoinsWeekly 2014 |
| **athanni** अठन्नी | 50 paise (= 8 annas) | pan-Hindi | coin still legal (2014) but rarely seen | same |
| **panji, dassi, bissi** | 5, 10, 20 paise coins | India | **dated** (Wikipedia notes decline from inflation) | Wikipedia |
| **solah aane (sach)** सोलह आने | "100% (true)" (16 annas = 1 rupee) | pan-Hindi; Bengali "sholo aana", Punjabi "solah aanay" | idiom survives; the anna was dropped in 1957 | search excerpts (Heritage Times, gurbani.org, Wikipedia Anna) |
| **X rupaye saikda** रुपये सैकड़ा | X% **per month** interest (₹X per ₹100 per month) | rural/informal lending, Haryana, Rajasthan, MP, Bihar | **current** | Amar Ujala 2026 (Jind: "दो रुपये सैकड़ा ब्याज पर 60 हजार"); The Wire Hindi 2020 (Rajasthan: "दो रुपये सैकड़ा… डेढ़ लाख"); Gramodaya Univ. microfinance module; calculator sites (2% per month = 24% per year). One site also gives "दो टका" as equivalent (snippet). |
| **bhav** भाव | rate / price | trade, mandi | very common | badalav ("जेठ के 1050 के भाव पर") |

### Names for the rupee

- rupaya/rupaye (Hindi), rupiyo (Gujarati), rupaye (Marathi), roopayi (Telugu/Kannada), rubai/roobai (Tamil), roopa (Malayalam).
- In Bengali and Assamese it is **taka/toka**; in Odia, tanka. [ref: PIB press release; Wikipedia Rupee; indiaquickfacts]
- Variants actually seen in Hindi quotes and titles: रुपये, रुपए, रुपया ("पंद्रह सौ रुपया किलो"), रूपए. "rupaiya" appears in a film-style rhyme ("sabse bada rupaiya", DNA 2016).
- **My inference:** synthetic speech should vary rupaye / rupaya / rupees / "Rs" read as "R S" / currency word omitted. Bengali-accented speakers may say "taka" even in Hindi; that is unverified.

### "ka / wala" constructions (attested)

- "पाँच सौ रुपये का charge", "1 crore का cover" [industry: Vartaloop]
- "बारह-पंद्रह सौ रुपये वाली हुडीज़" [snippet]
- "पच्चीस सौ रुपये की गऊ सेवा" [snippet]
- "₹499 का", "500 ka note" (astroratan, snippet)

### Regional notes (thin evidence)

- **Mumbai:** peti, khoka, tijori, hafta, hari patti (Bombay Hindi). TOI (2007) says the underworld's foot soldiers came from UP and Bihar and built the first lexicon.
- **Bihar / Jharkhand:** "X sau rupaye quintal", ranges like "12-13 सौ", dyodha, Hindu-month payment terms ("जेठ के भाव") [news-quote].
- **Haryana / Rajasthan / MP:** "do rupaye saikda" interest [news].
- **South India (Chennai):** phone numbers said with "double nine triple nine…" [forum: r/Chennai 2026, snippet].
- **Delhi, Hyderabad, Rajasthan-specific money slang:** nothing verified (see Gaps).

---

## 6. Amounts next to other numbers

### Dates

- Hindi says "पाँच तारीख़" (the 5th) or "पंद्रह नवंबर", and years as "दो हज़ार छब्बीस". [industry: Vartaloop]
- 1998 is often "unnees sau atthaanve" (nineteen-hundred style); 2026 is "do hazaar chhabbees". [industry: ciriotech]
- Indian English: "fifth June" or "June fifth". [industry: ciriotech]
- **Collision risk** (my inference): "paanch tareekh ko paanch hazaar" puts two "paanch" side by side, a hard case for ASR.
- Hindu-calendar payment terms exist: "जेठ के 1050 के भाव पर" means ₹1,050 if payment comes in the month of Jeth, ₹1,010 if cash now. [news-quote: Bihar farmers]

### Times

- Clock times use the fraction words: "साढ़े नौ बजे", "सवा एक बजे", "शाम पौने सात बजे". Minutes otherwise: "सात बजकर पाँच मिनट". [industry: Vartaloop; ref: indiatyping]
- Part of day replaces AM/PM (subah, dopahar, shaam, raat). [industry: ciriotech]
- Collision: "saadhe teen" can be a time or an amount. [ref: awalenglish]

### Phone numbers, OTPs, account numbers

- Said digit by digit, often in groups (two groups of five for mobiles). [industry: ciriotech; Vartaloop]
- Indian English uses **double / triple** for repeats: "six double nine double eight four" (OTP 699884). [industry: Vartaloop en-IN]
  - Also "double five" in spoken-to-written tools [ref: GitHub spokenTowritten] and r/Chennai "double nine triple nine" [forum].
  - The Vartaloop Hinglish normaliser uses ट्रिपल for three repeats but keeps a pair as two digits. That is a vendor choice.
- Hindi digit words inside English context: Google's en-IN example is "shoonya do do teen char panch…" → 022 3456 7890. [ref: Google Cloud STT]
  - So callers may read a phone number in Hindi digits while the rest of the call is English, or the reverse.
- Pair or number-style grouping: "zero sixty six seventy seven four fifty six…". [ref: Google Cloud STT en-IN]
- Zero as **shoonya**, "zero" or "oh" ("double two four oh five" → 22405). [ref: Google]
- Masked accounts and card tails: "account number चार आठ दो एक से दो हज़ार पाँच सौ रुपये debit हुए". This puts an account fragment right next to an amount. [industry: Vartaloop]
- A Mumbai underworld trick: phone numbers passed on with each digit subtracted from 10 (22721352 → 88389758). [news: TOI 2007]

### Percentages and interest

- "percent", **pratishat** (प्रतिशत), **fisadi / fisad** (फ़ीसदी), and **saikda** (सैकड़ा, per hundred). [ref: Wiktionary; Cambridge; Hindwi dictionary]
  - Hindi news uses "16 फीसदी", "80 फीसदी किसानों". [news: badalav]
- Decimal percents: "10.5%" → "साढ़े दस percent"; "0.75%" → "शून्य दशमलव सात पाँच percent". [industry: Vartaloop]
- Informal per-month interest: "do rupaye saikda" (see §5).

### Per-unit rates

- **per quintal:**
  - News writes "रुपये प्रति क्विंटल".
  - Farmers drop प्रति: "12-13 सौ रुपये क्विंटल", "1100-1200 रुपए क्विटल". Note the misspelling क्विटल in Jagran's quotes, which suggests a spoken "kwital". [news-quote]
- **per kg:** "पंद्रह सौ रुपया किलो" [video title, snippet]; "7-8 रुपये प्रति किलो" [news-quote].
- **per bigha:** "12 हजार रुपये प्रति बीघा", "8 से 9 हजार प्रति बीघा". [news-quote: badalav]
- **per day / per month:**
  - "1500 रुपये प्रति दिन" [news, badalav].
  - "पंद्रह सौ रुपये महीना" [Instagram title, snippet].
  - "15k per month", "85 Kpm" [forum].
  - "Interest 0.75% per month" [industry: Vartaloop].
- **per sq ft:** no source read (see Gaps).
- **Pattern:** news inserts **प्रति**; quoted speakers often omit it and just juxtapose "X rupaye kilo/quintal/mahina".

### Ordinals near amounts

- "तीसरी E M I", "पाँचवाँ payment". Gender agreement comes from the noun. [industry: Vartaloop; ciriotech]

---

## 7. Speaking errors and self-corrections

- General structure (Levelt 1983; Shriberg 1994):
  - reparandum (the wrong part), then an editing term ("no", "sorry", "I mean", "oops", "wait", "actually"), then the repair.
  - Example: "Reschedule, no sorry, cancel my cab ride". [ref: Levelt 1983 PDF snippet; arXiv 2211.09235 and 2310.16749]
- **Hindi is covered** in the DISCO disfluency corpus (Bhat, Jyothi, Bhattacharyya, EMNLP Findings 2023).
  - Four types: filler, repetition, correction (a word wrongly said and immediately fixed), and false start (a change of plan mid-sentence).
  - For Hindi and German, false starts were the hardest to correct automatically.
  - A model confused a numeric correction ("20minute" → "2mile") with plain content. That shows numbers inside repairs are a known failure point. [ref: arXiv 2310.16749, read via PDF text]
- **Hindi editing terms** ("nahi nahi", "matlab", "sorry", "mera matlab", "arre"): **not found** in a source. **My inference:** these are the likely Hinglish interregnums. Mark them as unverified if used.
- Error types relevant to amounts, from the sources:
  - **Unit-scale slips and ambiguity:** "two fifty thousand" (250,000 vs 2,50,000 confusion) is cited by a vendor as a real voice-agent failure. [industry: ciriotech]
  - **Same amount, three forms:** "do sau pachaas" / "two fifty" / "2-5-0". [industry: sevydevy]
  - **Near-homophone digits:** saat/saath; the un- nines (unchaas 49 vs unsath 59); chauntees/chauvalis. [ref, learner reports]
  - **Range vs exact:** "barah-terah sau" (§4).
  - **Time vs amount:** "saadhe teen" (§2).
- **My inference (hypotheses to simulate; not measured):**
  - restart after a unit error: "do lakh… nahi, do hazaar";
  - switching language mid-number: "pachees… twenty-five thousand";
  - repeating a number for confirmation: "pandrah sau, haan pandrah sau";
  - appending "only" or "bas": "paanch sau bas".

---

## Gaps / uncertain

- **No frequency data.** No corpus count was found for any expression (e.g. how often "barah sau" vs "ek hazaar do sau", or English vs Hindi numbers). All "common" labels are qualitative.
- **Spoken K / L / LPA / bucks:** only written forum use was verified. Whether people say "fifteen K", "twelve L P A" or "hundred bucks" aloud is unverified.
- **"36-50" digit-pair shorthand for money:** not attested. Only the phone-number pair grouping is attested (Google en-IN).
- **patti / tikki:** "patti" as a specific amount (e.g. ₹1,000) could not be verified. Only "hari patti" = money/green ₹500 note and "patte" = cash (TOI 2007) were found. "tikki" as money slang was not found.
- **bada note:** the only source is a criminal code (fake ₹2000 = "bada"). Everyday "bada note" for a large denomination is plausible but unverified.
- **Regional variants** for Delhi, Hyderabad, Rajasthan and South Indian Hinglish money slang: essentially not found.
- **Hindi self-repair editing terms** and number-specific speech errors: no Hindi-specific source; the typology is from English and the DISCO corpus.
- **Approximation words** lagbhag / around / kuch / takriban: not read in a source this pass.
- **saadhe do vs dhaai, saadhe ek vs dedh:** sources disagree (awalenglish lists "Saade Do"; indiatyping restricts saadhe to 3+).
- **Etymology of peti** is disputed: suitcase (Quora) vs petty-cash box (HT book extract). This does not affect meaning.
- Several 2025–2026 learner and vendor blogs (iaintfluent, ciriotech, sevydevy, Vartaloop) state claims without data. Treat them as hypotheses.
- The Klingler (2017) Hindi-English code-switching study found younger speakers use more English and alternate whole clauses, while older speakers insert English words. It says **nothing about numerals** specifically.

---

## Sources (read in full unless marked snippet)

Reference / linguistics:
- https://en.wikipedia.org/wiki/Hindustani_numerals
- https://en.wikipedia.org/wiki/Indian_numbering_system
- https://en.wikipedia.org/wiki/Slang_terms_for_money
- https://en.wikipedia.org/wiki/Bombay_Hindi
- https://avtans.com/2018/07/03/allomorphy-in-hindi-urdu-numerals/
- https://en.wikisource.org/wiki/Page:A_Grammar_of_the_Urd%C5%AB_Or_Hind%C5%ABst%C4%81n%C4%AB_Language_in_Its_Romanized_Character.djvu/46
- https://tplsites.s3.amazonaws.com/resources/HINin-ENGus/grammar/Fractional_Numerals.htm
- https://indiatyping.com/index.php/typing-tips/hindi-counting
- https://www.awalenglish.com/awals-english-blog/adha-dedh-sawa-fraction-words-in-english/
- https://lighttravelaction.com/hindi-numbers-100-to-1000/
- https://iaintfluent.com/blog/hindi-numbers-1-to-100
- https://rekhtadictionary.com/meaning-of-chhuttaa-1
- https://www.hindipod101.com/lesson/3minute-hindi-23-asking-for-the-bill
- https://www.hindipod101.com/lesson/mustknow-hindi-slang-words-phrases-9-expressions-used-to-demand-bribes
- https://journals.ed.ac.uk/lifespansstyles/article/download/1827/pdf_17 (Klingler 2017)
- https://arxiv.org/abs/2310.16749 and PDF (DISCO, EMNLP Findings 2023)
- https://docs.cloud.google.com/speech-to-text/docs/class-tokens (en-IN rows)

News:
- https://frontline.thehindu.com/cover-story/article30159486.ece (2000)
- https://timesofindia.indiatimes.com/Bhais_speak_differently_now/articleshow/2351351.cms (2007)
- https://indianexpress.com/article/political-pulse/when-khoke-is-ekdum-ok-mumbai-underworld-slang-enters-house-8117186/ (2022)
- https://badalav.com/धान-छूटे-हे-सरकार-धान-छूट (2016, also in Prabhat Khabar)
- https://www.jagran.com/jharkhand/jamtara-farmers-selling-twelve-hundred-rupees-of-paddy-in-the-home-district-of-vis-21140527.html (2020)
- https://www.dnaindia.com/lifestyle/column-withdrawal-symptoms-writes-sajid-khan-2273764 (2016)

Industry (vendor docs / blogs):
- https://docs.vartaloop.ai/guides/normalisation
- https://ciriotech.com/blog/text-normalisation-indian-tts
- https://sevydevy.com/learn/speech-recognition-system-design

Search-result excerpts only (snippet):
- https://timesofindia.indiatimes.com/india/40-mumbai-bookies-holed-up-in-lonavla/articleshow/1234049.cms (2005, peti/khokha)
- https://hindustantimes.com/books/book-extracts-khallas/story-4nXYyrIWkVg24b089dq8QK.html (peti etymology)
- https://quora.com/Where-did-words-like-Koka-and-Paitee-used-by-villains-in-Bollywood-movies-for-money-come-from
- https://timesofindia.indiatimes.com/city/allahabad/ever-changing-modus-operandi-of-fake-currency-racket-baffles-police/articleshow/83217001.cms (2021)
- https://hindustantimes.com/entertainment/bollywood/vikrant-massey-says-he-apologised-to-woman-whose-heart-he-broke-doesn-t-know-if-she-forgave-him-101645449916994.html (ek-aadh)
- https://timesofindia.indiatimes.com/india/bjp-may-sacrifice-a-few-bihar-seats/articleshow/65500993.cms (ek-aadh)
- https://timesofindia.indiatimes.com/india/RJD-Cong-alliance-not-formalized-yet-Lalu/articleshow/31439267.cms (ek-aadh)
- https://rekhtadictionary.com/meaning-of-akad (ek-aadh)
- https://forum.wordreference.com/threads/hindi-rare-rarely.1841696/post-9226734
- https://amarujala.com/haryana/jind/the-phone-of-the-father-who-was-getting-the-paddy-harvested-in-the-field-rang-his-daughter-said-papa-i-have-won-gold-jind-news-c-199-1-sroh1009-161387-2026-10-03 (rupaye saikda)
- https://thewirehindi.com/152565/rajasthan-silicosis-patients-ashok-gehlot-coronavirus-epidemic/ (rupaye saikda, dedh lakh)
- https://gramodayachitrakoot.ac.in/wp-content/uploads/2021/07/Micro-Finance-and-Entrepreneurship-Development.pdf
- https://theomnikit.com/money/byaj-calculator-hindi
- https://navbharattimes.indiatimes.com/metro/mumbai/politics/sanjay-raut-has-criticized-devendra-fadnavis-government-over-maharashtra-ladki-bahin-yojana/articleshow/118805759.cms (pandrah sau)
- https://www.threads.com/@mapmytimes (बारह सौ, पंद्रह सौ रुपये… किराये का घर)
- https://www.instagram.com/reel/DfTrPhSyFiG/ (बारह-पंद्रह सौ रुपये वाली हुडीज़)
- https://www.youtube.com/watch?v=Ba70pFshmqY (पंद्रह सौ रुपया किलो)
- https://pib.gov.in/newsite/erelcontent.aspx?relid=63325 (rupee names)
- https://en.wikipedia.org/wiki/Rupee ; https://indiaquickfacts.com/content/india-rupee-indian-currency-inr
- https://coinsweekly.com/the-rise-and-fall-of-indias-coin-demand ; http://hindustantimes.com/business/small-coins-lose-currency-value-as-inflation-bites/story-UncuUcHIB9pnfxAcGVW1EJ.html (chavanni 2011)
- https://www.heritagetimes.in/?p=8056 ; https://www.gurbani.org/articles/webart266.php (solah aane, via search summary)
- https://en.wiktionary.org/wiki/फ़ीसद ; https://hindwidictionary.com/meaning-of-fiisdii (fisadi, saikda)
- https://reddit.com/r/Chennai/comments/1qqvffp/ (double/triple in phone numbers)
- https://reddit.com/r/developersIndia/comments/1dhps8l/ ; https://reddit.com/r/delhi/comments/1lospmc/ (k / LPA / L written forms)
- https://hrcabin.com/12k-means-how-much-rupees
- https://github.com/Raman-Raje/spokenTowritten
- https://hinglish-vinglish.com/blog/hindi-numbers-1-to-100 ; https://blog.wartile.com/hindi-number-names-1-100 ; https://chili-logic.com/hi/for-parents/bachche-100-tak-ginti-kab-seekhte-hain ; https://hindiyatra.com/hindi-ginti
- https://repository.ubn.ru.nl/bitstream/handle/2066/15492/5642.pdf (Levelt 1983) ; https://arxiv.org/pdf/2211.09235v1
- https://vedantu.com/maths/250-in-words
- https://reddit.com/r/travel/comments/1vjvo09/ ; https://reddit.com/r/Hello_Hindi/comments/1w503m8/
- https://publications.lawbandhu.com/post/budget-2026-a-fiscal-blueprint-that-forgot-the-middle-class ("one point five lakh")
