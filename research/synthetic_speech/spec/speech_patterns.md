# How Hinglish is actually spoken on Indian phone calls: notes for synthetic data

Scope: language patterns of Hindi-English (Hinglish) speech, especially phone calls, to make synthetic
conversational speech and transcripts realistic. Every claim cites a source in the **Sources** list by
tag (e.g. [Bali14]). Anything not backed by a source is marked **(my inference)**. Example utterances
are either quoted from a source (tagged) or **constructed** by me for illustration (tagged
"constructed").

Research date: 2026-12-01.

---

## 0. Ten things to get right (summary)

1. **English goes in as nouns, Hindi stays as the grammar.** In Hindi-frame sentences, inserted English
   items are mostly nouns or noun phrases: 51-84% per conversation in [Klingler17], and nouns are the
   largest class in [Bali14].
2. **English verbs come in through `karna`** (V + kar: "admit karna", "driving karna") [Bali14]. Use
   `payment kar diya`, `transfer karo`, `confirm kar dijiye` and similar (my inference applying that pattern).
3. **Code-mixing density varies widely.** Hindi-English speech corpora have about 28-34% English words
   ([HingCoS] read prompts; [MUCS21] tutorials). Social-media CMI runs from about 10 to 25 averaged
   over all posts ([LinCE], [SemEval20]) and about 23-28 over mixed posts only [LinCE].
4. **Age matters.** In [Klingler17], older speakers insert English words into Hindi clauses, while
   younger speakers alternate whole English and whole Hindi clauses and use more English overall.
5. **`haan` does many jobs on the phone:** literal yes, backchannel, agreement, topic start, and a
   rising "haan?" that asks for a repeat [Bali09]. Backchannels are frequent because phone talk has
   no visual feedback [Bali09].
6. **Use `uh` more than `um`, at turn starts and in the middle, never at the end.** Silences are the
   most common hesitation (63%), then fillers (22%), then prolongations (15%) [Jabeen22].
7. **Numbers are read digit by digit, often in English, and Hindi and English digits can mix** inside
   one number, with "double-seven" style repeats [ForeignNumbers]. This source is weak; see Gaps.
8. **Amounts use Hindi fraction words** such as `dhai sau` (250), `saade teen hazaar` (3,500) and
   `sawa lakh` (1,25,000) in everyday speech [AwalEnglish].
9. **The two main script conventions:** mixed script (Hindi in Devanagari, English in Latin) is the
   ASR-corpus norm ([MUCS21], [CoSHE], [HingCoS]). Typed Hinglish is mostly romanised ([Bali14],
   [Milestone]).
10. **No public dataset has two-party Hinglish customer-service phone calls with amounts.** The
    closest are proprietary [Verma23], role-play phone bridges [IndicVoices], and IVR monologues
    [GramVaani].

---

## 1. Code-switching patterns

### 1.1 Terminology
- *Code-switching* is often used for switches between sentences, and *code-mixing* for embedding
  words or phrases inside a sentence [Bali14]. Many NLP papers treat the two terms as the same
  ([LinCE], [SemEval20]).
- *Intra-sentential* switching happens inside a sentence; *inter-sentential* switching happens at the
  sentence boundary. Intra-sentential switching is common among bilinguals [HingCoS].
- [HingCoS] splits intra-sentential switching into two types. In Type-1, the English words form a
  phrase that carries context. In Type-2, single English words are dropped into a Hindi sentence.
  It says most sentences are Type-2.
  - Type-1 example from the paper: "mujhe mera current account balance jaanna hai" (English phrase
    *current account balance*).
  - Inter-sentential example from the paper: "she is the daughter of ceo, vah yahan do din ke liye aayi hai".

### 1.2 Which words are English
- **Nouns dominate.** In [Bali14] (Facebook), nouns are the largest class of embedded English words. In
  [Klingler17] (spoken conversations, Dehradun, 2012), 84%, 69% and 71% of English insertions into
  Hindi clauses were nouns or NPs for the older pairs, and 74%, 51% and 76% for the younger pairs.
- **Old, established loans** used by almost everyone include *engineer, doctor, colony, school,
  uniform, mobile, car park, air-conditioning* [Klingler17], and *botal, train, minute* (cited from Si
  2010 in [Klingler17]). [Milestone] lists *husband, wife, cousin, train, road, metro, sorry, thank you*.
- **Phone and office vocabulary** that is normal inside Hindi sentences: *call, message, busy,
  meeting, office, network, call back*, for example "WhatsApp pe call karo" [Kaiwa]. This is a learner blog,
  so treat it as practitioner evidence.
- **Banking and payments.** [IndicVoices] says digital-payment speech mixes everyday banking terms in
  English with regional languages, along with long number sequences and bank names. [Exotel] (vendor
  blog, unsourced examples) gives:
  - "Mera account balance check karo na, aur last 5 transactions bhi batao"
  - "Credit card ka statement aaya kya? EMI due date kab hai?"

  [Deepgram] (vendor blog, unsourced) names *EMI, UPI, NEFT*. [HingCoS] text examples include *current
  account balance*, *atm card*, *payment*, *budget*, *investments*, *credit card services*.
- **English verbs enter through the light verb `karna`.** In [Bali14], single English verbs embedded
  in Hindi always took the form V + kar. These are usually nominal forms ("driving karna") or V+V
  conjuncts ("admit karna"). A spoken example is "Discuss kar lenge problem" (1982 film, via
  [Klingler17]). A mixed spoken turn: "...schools me ye activities start ho kardiya, because tenth is
  based on that only..." [Klingler17].
  - For a payments domain, the same pattern gives *pay karna, transfer karna, confirm karna, cancel
    karna, check karna, block karna, update karna, deduct hona, credit hona, refund aana*
    **(my inference applying the [Bali14] pattern; only *confirm/cancel/update* appear in [Edesy] as
    Devanagari-written loans: कन्फ़र्म, कैंसल, अपडेट)**.
- **Address terms, greetings and formulaic phrases.** *sir, uncle, hello, good morning* often open or
  close a turn [Bali14]. The Hindi honorific *ji* appears inside English sentences ("Amit ji, I am your
  fan...") [Bali14].
- **Single English adjectives** are rare and are mostly intensifiers like *very* or *best* [Bali14].
  **English conjunctions** can join two Hindi clauses: "main to gayi thi but wo wahaan nahi thaa" [Bali14].
- **Hindi morphology on English roots**, for example *computeron* (computer + Hindi plural -on), is
  possible, though [Bali14] found none in its sample. [Deepgram] gives *driving-wala* and *adjust-karo*
  (unsourced). [MUCS21] lists "language mixing within a word" as a transcription problem it found.
- **Borrowing vs mixing is a continuum.** Some words like *goal* and *bomb* are spelled either in
  English or in Hindi-style romanisation (*gol*, *bam*), which suggests speakers do not notice they are
  using English [Bali14]. [Klingler17] treats the borrowing/insertion line as "more or less", not
  absolute.

### 1.3 How much mixing (statistics)

| Corpus | Modality | Measure | Value | Source |
|---|---|---|---|---|
| IITG HingCoS text (13,071 sentences) | blog text used as read prompts | English tokens | 71,143 of 250,941 = 28.4% (my calculation from Table 2) | [HingCoS] |
| MUCS 2021 Hindi-English blind test | spoken tutorials | English words | 34.2% | [MUCS21] |
| Facebook (Bali et al.) | text | Hindi-matrix fragments with ≥1 English word | 23.7% (vs 7.2% of English matrices with Hindi words) | [Bali14] |
| Facebook (Bali et al.) | text | posts showing some code-mixing | 17.2% | [Bali14] |
| Facebook (Bali et al.) | text | English embeddings per Hindi matrix | more than 3 in at least 10% of cases | [Bali14] |
| SemEval-2020 Task 9 Hinglish tweets | text | average CMI | 25.3 / 25.5 / 25.1 (train / val / test) | [SemEval20] |
| LinCE HIN-ENG LID (Mave et al. 2018) | Twitter + Facebook | CMI all posts / code-switched posts only | 10.14 / 22.68 | [LinCE] |
| LinCE HIN-ENG POS (Singh et al. 2018b) | tweets | CMI all / CS only | 20.28 / 28.04 | [LinCE] |
| LinCE HIN-ENG NER (Singh et al. 2018a) | tweets | CMI all / CS only | 19.99 / 25.28 | [LinCE] |
| PHINC parallel corpus | social media text | CMI on a 50-sentence sample | 77 (as reported in the PHINC paper) | [PHINC] |
| Dehradun conversations (older speakers) | speech | clauses: Hindi-only / mixed-Hindi / English-only / mixed-English | 36% / 31% / 26% / 7% | [Klingler17] |
| Dehradun conversations (younger speakers) | speech | clauses: English-only / Hindi-only / mixed (either) | 63.9% / 14.7% / 10.7% | [Klingler17] |
| Dehradun conversations | speech | matrix language: older vs younger | older 68% Hindi-matrix; younger 75% English-matrix | [Klingler17] |
| Bollywood scripts (Si 2010) | film dialogue | turns | older film 77.2% Hindi-only; newest film 69.5% turns with some English and 23.2% pure English | via [Klingler17] |

Notes:
- CMI (Das & Gambäck) is 100 × [1 − max(w_i)/(n − u)], range 0-100 [PHINC]. Values depend heavily on
  whether monolingual posts are included (compare the LinCE "all" and "CS only" columns). GLUECoS reports
  a different code-switching statistic that exceeds 100, so it is not comparable [GLUECoS].
- The Dehradun speakers are educated, urban, middle-class women from one family network. They speak
  far more English than a typical customer-service caller would **(my inference)**.

### 1.4 Practical mixing targets for synthetic calls (my inference)
- For agent and customer turns in a Hindi-frame banking or collections call, aim for roughly 15-35%
  English tokens per turn. Put them mostly in nouns (account, balance, payment, EMI, OTP, amount,
  due date, statement, branch, app) and `X karna` verbs. Occasionally switch a whole English clause
  ("I'll check and call you back", "no problem sir") for younger, urban speakers. The range follows
  the speech-corpus figures above, discounted for less educated callers.
- Older and rural speaker personas should mostly insert English nouns into Hindi. Younger and urban
  personas should alternate clauses more [Klingler17].

---

## 2. Script conventions

### 2.1 How people type Hinglish
- **Roman script dominates informal typing.** In [Bali14]'s Facebook data, most posts and words were
  romanised. My calculation from their Table 2(a): about 6,554 of about 7,034 posts were Roman (about
  93%) and about 206 were Devanagari. A UW slide deck cites the same paper as "84%" [UWRoman], so the
  exact figure depends on what is counted.
- An online survey of 744 urban and semi-urban smartphone users (2020) [Milestone] found:
  - 57.8% prefer reading Hindi messages in Latin script, 25.1% prefer Devanagari, 17.1% have no preference.
  - About 83% say they mix Hindi and English in speech (43.8% sometimes, 39.5% always).
- **Romanised Hindi has no standard spelling** ([LinCE], [PHINC]). Examples:
  - *mujhe / mjhe / mujhee* and *jaldi / jldi* [PHINC]
  - *bahut / bhot / bahout / bahoot / bohot* [Exotel]
- Romanised Hindi words like *is, me, to* look identical to English words, which makes token-level
  language identification ambiguous [PHINC].

### 2.2 How speech datasets transcribe Hinglish

| Dataset | Hindi words | English words | Numbers | Notes |
|---|---|---|---|---|
| MUCS 2021 Hi-En [MUCS21] | Devanagari | Mostly Latin, but inconsistent: English is sometimes in Devanagari for the same audio | not specified | Transcripts were narrator scripts, not verbatim. Known noise: misalignment, spoken punctuation, mixing within words, merged English words. The blind test was hand-normalised so all English is in Latin, and T-WER accepts Devanagari-transliterated English. |
| IITG HingCoS [HingCoS] | Devanagari | Latin, lower-case (e.g. "deccan queen", "atm card") | n/a | Prompted read sentences. |
| CoSHE-Eval / CoSHE-500 [CoSHE] | Devanagari | Latin, no forced transliteration | Both digits ("2000") and words ("ninetyfive percent") | Fillers *uh, um* transcribed; little punctuation. The card warns that Whisper's normaliser and number conversion distort WER. |
| IndicVoices [IndicVoices] | Devanagari, two levels | English loans written in Devanagari as spoken, with the English spelling added in brackets, e.g. *amjon* → [amazon] | Numbers spoken in English are written as spoken (kilogram, first); numbers spoken in Hindi use standard Hindi spelling (*paach* → *paanch*) | Level 1 is verbatim (*muje*); Level 2 standardises (*mujhe*). Acronyms spelled letter by letter are written with spaces ("S B I"). Noise and filler tags include *hmm, umm, uh-huh, phone_ringing*. |
| Verma et al. call-centre ASR [Verma23] | Devanagari | English converted to Devanagari through a 40k-word dictionary | Digits written as spoken: "90" as "ninety" or "nine zero" depending on the audio | Proprietary call-centre data. |
| COMI-LINGUA (text) [COMILINGUA] | Devanagari and Roman | Some English words in Devanagari (e.g. office, traffic) | n/a | LLMs misread Devanagari-written English loans as Hindi. |
| Commercial IVR script [Edesy] | Devanagari | Loans in Devanagari (कन्फ़र्म, कैंसल, कैश ऑन डिलीवरी) | Amounts written out in Hindi words for TTS: ₹3,245 → "तीन हज़ार दो सौ पैंतालीस रुपये" | Digits inside Hindi text can be misread by TTS. |

**Implication (my inference).** Pick one canonical convention and keep it consistent, e.g. Hindi in
Devanagari, English in Latin, and numbers in a verbatim-words layer plus a separate normalised-digits
layer. Also generate a romanised view, because customer-facing text (WhatsApp, SMS) is mostly
romanised.

---

## 3. Phone-call discourse

### 3.1 Openings
- **"Hello" is the universal opener** and is often doubled ("Hello? Hello?") to check the line
  [Kaiwa]. It appears in natural Hindi phone data: "Hello # (name) is everyone okay?" / "Hello # yes,
  everyone is okay" (translated) [Bali09].
- Answering:
  - *Haan, bataiye?* ("yes, go ahead") [Kaiwa]
  - *heLo, kauN?* (informal) and *aap kaun bol rahe hain?* [HindiPod]
- Self-introduction: *Main [naam] bol raha hoon* [Kaiwa].
- Asking for someone: *[Naam] ji hain kya?* [Kaiwa].
- Customer-care openings appear in bilingual form even in Hindi scripts, e.g. "thank you for calling
  customer care, how can I help you" written in Devanagari [Teachoo, search result only, not opened].
  The [Edesy] IVR opens with "नमस्ते {name} जी".
- Constructed agent opening (my inference, combining the above): "Hello, good afternoon sir, main XYZ
  Bank se Priya bol rahi hoon, kya meri baat Rakesh ji se ho rahi hai?"

### 3.2 Closings
- Common closings:
  - *Acha, theek hai* and *baad mein baat karte hain* [Kaiwa]
  - *thiik hai, phir baad men baat karte hain* [HindiPod]
  - *Main rakhta hoon* / *phir main phone rakhta hoon* ("I'm hanging up") ([Kaiwa], [HindiPod])
  - *Bye, take care* and *Namaste* [Kaiwa]
  - *shukriya* and *dhanyavaad* ([HindiPod], [Edesy])
- [Kaiwa] notes that "I will call you" often just signals the end of the call.
- In [Bali09]'s Hindi phone data, *hã* was never used to end a topic (0 Cue-End or Pivot-End tokens),
  but often started one.

### 3.3 Politeness and honorifics
- **ji** is a respect particle, used after names (*Amit ji*) even inside English sentences [Bali14].
  It is also added to *haan* and *namaste* with elders, professionals and strangers [Kaiwa]. [Bali09]
  lists *ji* among Hindi agreement markers, both alone and attached to other particles.
- **Kinship terms as address forms.** *bhaiya* (elder brother), *chacha*, *baapu* are used as address
  forms even in English-frame posts [Bali14]. [Kaiwa] says *bhaiya, didi, uncle, aunty* are used on
  the phone even with strangers. A Deccan Herald column (cited in a search result, not opened) says
  *Madam, saar, aunty* are urban address forms in Bengaluru.
- **sir / madam.** English *sir* commonly starts or ends a turn [Bali14]. [Kaiwa] lists *sahab* (men)
  and *madam*. Larina & Suryanarayan study Indian vs British address forms for strangers, but I could
  not read the full text (see Gaps).
- **Formal "aap" register.** Polite imperatives use *-iye / -iyega*, e.g. *zaraa hold kiijiye*,
  *maaf kiijiyega* [HindiPod], *bataiye* [Kaiwa], *thoda loud boliye* [Kaiwa]. The informal *-o* forms
  appear too (*phir se bolo*) [Kaiwa].
- **Indian English politeness formulae** that callers and agents may use: *kindly adjust*, *do the
  needful*, *revert* (meaning reply), and the tag particle *na* ("quite far na?") [WikiIndEng].

### 3.4 Backchannels and discourse markers
- **haan / hã** [Bali09], from 1,134 tokens in 12 natural Hindi mobile-phone conversations (24 male
  speakers, Delhi and western UP Hindustani):

  | Function | Share | Typical pitch |
  |---|---|---|
  | literal "yes" | 22% | rise or rise-fall |
  | pivot-beginning (agree, then start a new topic) | 22% | |
  | backchannel ("I'm still here") | 15% | flat |
  | agreement | 12.7% | rising |
  | cue-beginning (start a new topic) | 11.9% | |
  | interjection: request to repeat, disbelief | 5.9% | sharp rise, like a wh-question |

  The paper says backchannels are needed on the phone because there are no visual cues, and that
  counts would be higher if *hmm, achha, thik, ji* had been included. Example (translated):
  S1 "I showed it to doctor # the medical store..." / S2 "hã".
- **Agreement markers** listed by [Bali09]: *hã, bilkul* ("absolutely"), *achha* (used like English
  "okay"), *thik* ("right"), *ji*.
- **Doubling** is normal: *acha acha*, *haan haan* [Kaiwa]. **Confirming**: *theek hai*, *note kar
  liya* [Kaiwa].
- **Synthesis tip (my inference from [Bali09]).** Render a backchannel *haan/hmm* with flat pitch, and
  a "haan?" that asks for a repeat with a sharp rise.

### 3.5 Fillers and hesitations
- [Jabeen22]: Urdu/Hindi semi-spontaneous interviews, 14 female speakers, 25 minutes.
  - Hesitations: silences 63% (377), fillers 22% (133), prolongations 15% (93).
  - Filler types: *uh* 69%, *um* 25%, then *un, m:, e@*.
  - *um* is longer (about 582 ms vs 329 ms for *uh*) and is followed by longer silences.
  - Fillers occur at turn-initial and turn-medial positions, never turn-final. *um* is mostly medial.
  - 63% of fillers occur alone; when they cluster, they co-occur with silence 79% of the time.
  - The vowel in a filler should not be modelled as a plain schwa for synthesis.
- Lexical fillers such as *matlab, yaar, woh, actually, basically, na* appear only in learner blogs
  in my search results (not read in full). I found no corpus frequencies for them; see Gaps.
- **Echo reduplication** is a feature of casual speech that transcribers must handle: *chai vai, roti
  voti, daal vaal* [IndicVoices].
- **Verbatim vs standard pronunciation.** IndicVoices Level-2 rules show common casual-speech
  deviations that Level 1 keeps:
  - de-aspiration: *sabi* → *sabhi*, *gar* → *ghar*
  - f/ph swaps: *fool* → *phool*
  - s/sh swaps: *siksha* → *shikshaa*, *saamil* → *shaamil*
  - assimilation: *kitap parh ke* → *kitab parh ke*
  - dropped or altered genitive forms: *humaai kitab* → *humari kitaab*

  [IndicVoices] also notes "contractions in rapid everyday speech".

### 3.6 Repairs, repeats, interruptions, read-backs
- **Requests to repeat:**
  - *Phir se bolo?*, *Thoda loud boliye*, *Sunaayi nahi de raha*, *Kat gaya tha, kya bola?* [Kaiwa]
  - *aapki aavaaz nahiin aa rahi*, *network nahiin aa raha* [HindiPod] (note the English *network*)
  - The rising interjection "hã?" [Bali09]
- **Read-back:** confirm a number by repeating it or asking the listener to repeat it [Kaiwa].
  Pausing mid-number to find the digits ("ek minute...") is natural [Kaiwa].
- **Interruptions and overlaps** are listed as features of the gated [Sonexis] conversational sample,
  but I found no figures on how often they happen in Hinglish calls.
- Self-corrections: no source found. Constructed examples (my inference, not sourced):
  - "do hazaar... nahi nahi, dhai hazaar"
  - "account number hai 4 5... sorry, 4 6 7..."

### 3.7 Numbers in calls
- **Phone numbers and OTP-like strings** are read digit by digit, usually as two groups of five for a
  10-digit mobile [ForeignNumbers]. Speakers may use Hindi digits ("nau aaTh saat chhe paanch"),
  English digits ("nine eight seven six five"), or mix them in one number ("nau-eight-saat-six-paanch")
  [ForeignNumbers].
- **Repeated digits:** "double-one", "double-seven" [ForeignNumbers].
- **Zero:** *zero* is colloquial; *shoonya* is the formal Hindi word [ForeignNumbers].
- That source is a low-authority learner page. The general digit-by-digit habit is supported by
  [Kaiwa], and the "nine zero" vs "ninety" variation in real call-centre audio is supported by [Verma23].
- **Indian number system:** lakh = 1,00,000 and crore = 1,00,00,000. Above a thousand, written commas
  go after every two digits [WikiIndEng].
- **Fraction words in amounts** are mostly spoken, especially in markets and everyday talk [AwalEnglish]:

  | Word | Value | Example |
  |---|---|---|
  | *adha* | ½ | |
  | *pau* | ¼ | |
  | *sawa* | +¼ | *sawa lakh* = ₹1,25,000; *sawa do lakh* = ₹2.25 lakh |
  | *dedh* | 1½ | |
  | *dhai* | 2½ | *dhai sau* = 250 |
  | *saade* | +½ | *saade teen hazaar* = ₹3,500 |
  | *paune / pone* | −¼ | |

  "dhai hazaar" = 2,500 follows the same pattern (my inference). See the sibling file
  `number_expressions.md` for a fuller treatment.
- **Hindi-word vs digit transcripts.** [Edesy] writes amounts in Hindi words so TTS reads them
  correctly. [IndicVoices] writes numbers in the language they were spoken in.
- **Example read-back (constructed, my inference):**
  - Agent: "Toh sir, aapne bola 2,450 rupaye ka payment, UPI se, sahi hai?"
  - Customer: "Haan ji, do hazaar chaar sau pachaas."
  - Agent: "Aur aapka registered mobile number nine eight double-seven..., confirm kar dijiye."

### 3.8 Example dialogue (constructed, combining sourced features; my inference)
```
Agent:    Hello? Hello, good morning sir, main ABC Finance se Neha bol rahi hoon. Kya meri baat Suresh ji se ho rahi hai?
Customer: Haan ji, boliye.
Agent:    Sir, aapki EMI jo 5 tareekh ko due thi, woh abhi tak pending dikha rahi hai.
Customer: Haan... uh... woh actually maine payment kar diya tha, PhonePe se.
Agent:    Achha. Kitne ka kiya tha sir?
Customer: Saade teen hazaar... nahi, teen hazaar chaar sau.
Agent:    Teen hazaar chaar sau, okay. Transaction ID hai aapke paas?
Customer: Ek minute... haan, T 2 4 0 double-five...
Agent:    Hmm.
Customer: ...3 9 1.
Agent:    Theek hai sir, main check karke aapko call back karti hoon. Thank you, aapka din shubh ho.
Customer: Haan theek hai. Bye.
```

---

## 4. Regional and demographic variation

### 4.1 Age, urbanity, education
- **Age.** Older speakers insert English nouns into Hindi clauses; younger speakers alternate whole
  clauses and use more English overall. Age, English-medium education and socio-economic status all
  shape the pattern [Klingler17]. Si's Bollywood study shows the same trend over time, with switching
  concentrated among young, urban, upper-middle-class characters (via [Klingler17]).
- **Literacy and channel.**
  - IndicVoices aims to balance urban and rural speakers [IndicVoices].
  - Part of IndicVoices is recorded on an 8 kHz telephone channel to represent low-income users
    without smartphones who use IVR [IndicVoices].
  - Gram Vaani data comes from rural North India over IVR, with noisy street and outdoor
    backgrounds [GramVaani].
- **Survey bias.** The [Milestone] figures cover only urban and semi-urban internet users.

### 4.2 Hindi dialect regions
- Hindi has 56+ dialect variants across Delhi, Rajasthan, UP, MP, Bihar, Jharkhand and other states
  (Census 2011, cited in [GramVaani]).
- ASR models trained on standard data do worse for Hindi speakers from North-East and South India,
  especially on named entities and specialised terms [Lahaja] (132 speakers, 83 districts).

**Bihari Hindi (Bhojpuri, Magahi and Maithili influence)** [WikiBihari]
- The sibilants *श* and *ष* are usually pronounced as dental /s/ (so *shaam* sounds like *saam*). *ष*
  is sometimes pronounced [kʰ].
- Diphthongs replace the long vowels of standard Hindi: [əi] for [ɛː] and [əu] for [ɔː] (so *kaise*
  sounds like *ka-i-se*).
- *ड़/ढ़* are often interchangeable with *र*.
- Plurals are formed with *sab*: *laṛkā sab* ("boys").
- Inanimate nouns default to masculine gender.
- In Bhojpuri, *ham* means "I" (Standard Hindi *main*). Whether Bihari Hindi speakers carry this
  over is unverified (search snippet only; see Gaps).

**Mumbai "Bambaiya" Hindi** [WikiBombay]
- Pronouns and question words: *apun* ("we/I"), *tereko / mereko* (for *tujhe / mujhe*), *kaayko*
  ("why").
- Marathi-derived emphatic *-ich*: *idharich*.
- Slang: *lafda* (trouble), *lochaa* (problem), *bindaas* (carefree), *jhakaas* (excellent),
  *ek number* (excellent), *shaana* (smart), *bhidu* (friend).
- Money slang: *peti* = 1 lakh, *khoka* = 1 crore. This matters for amount parsing (my inference).

**Hyderabadi / Dakhini (Hindi-Urdu of Telangana and Karnataka, also familiar to many South Indians)** [WikiHyd]
- *nakko* (no / don't), *hau* (yes), *kaiku* (why).
- Pronoun forms with *-ku*: *mereku / tereku*.
- Emphatic *-ich* (*biryani-ich*).
- *aare(n) / jaare(n)* for *aa rahe / jaa rahe*.
- Dropped *hai*: *Mere ku maalum* for *Mujhe maalum hai*.
- Plural *-aan*: *logaan*.

  A news article (search snippet only) says many Tamil speakers' "Hindi" is essentially the Dakhni
  of their neighbours.

**Haryanvi** [WikiHaryanvi], [Jatland]
- Western Hindi group, closely related to Khariboli.
- Has retroflex nasal and lateral flap sounds.
- A speaker's blog gives *mhara* (our) and *thara* (your) [Jatland]; this is non-academic.
- I found no reliable source for the copula *sai/se*; see Gaps.

**Rajasthani / Marwari** [WikiMarwari]
- Marwari is a separate language. Its /h/ corresponds to Hindi /s/ (*sona* → *hono*, "gold").
- Pronouns: *hũ* (I), *thũ* (you), *aapã* (inclusive we); *kuṇ* (who), *kaĩ* (what).
- How much of this carries into Rajasthani speakers' Hindi is **my inference only**: likely some
  s→h and pronoun transfer in informal speech, but unverified.

**South Indian and other L2 speakers of Hindi**
- [Lahaja] reports worse ASR for South and North-East Indian accents.
- I found no read source documenting specific grammatical errors (gender agreement, ergative *ne*).
  A 2025 dataset of non-native spoken Hindi errors (HiLearners; English, Bengali and Dravidian L1
  backgrounds) exists, but I could not open it; see Gaps.

**Indian English accent features** (for the English words inside Hinglish) [WikiIndEng]
- Unaspirated /p t k/.
- Retroflex /t d/, especially in the north.
- "th" becomes an aspirated dental stop ("thin" → [t̪ʰɪn]).
- v/w merge into [ʋ] ("wet" and "vet" sound alike).
- Tapped /r/ with variable rhoticity.
- Syllable-timed rhythm.
- Epenthesis, especially among rural speakers ("school" → *iskool*).
- Spelling pronunciations.
- Telugu speakers tend toward spelling pronunciation and geminate double letters.

**Implication for synthetic voices (my inference).** Make region-specific substitutions per persona:
- Bihari: s for sh; diphthongs.
- Rajasthani: optional s→h in casual words.
- Hyderabadi: *nakko / hau / -ku*.
- Mumbai: *apun / mereko*.
- All personas: Indian English v/w and retroflex t/d on the English words, which the IndicVoices L1/L2
  examples confirm (*shoshal* for social, *fusT* for first).

---

## 5. Existing Hinglish speech datasets and their gaps

| Dataset | What it is | Conversational? | Telephony? | Numbers/amounts? | Gap for call-centre use |
|---|---|---|---|---|---|
| IITG HingCoS [HingCoS] | 7,005 utterances, 71 speakers from 21 states, ages 20-64, read over mobile to a toll-free number at 8 kHz. Prompts were crawled from tech and learning blogs. (Lab page: 25 h, 9,251 sentences.) | No (read prompts) | Yes (8 kHz) | Incidental | Read speech, blog domain, no dialogue |
| MUCS 2021 Hi-En [MUCS21] | About 90 h train, 5 h test, from spoken tutorials on technical topics; 16 kHz; CC BY-SA 4.0 | No (lecture) | No | Maths and technical content | Noisy transcripts, tutorial domain, high test/train sentence overlap (33.9%) |
| CS-FLEURS [CSFLEURS] | Read code-switched sentences (GPT-4o text) plus XTTS/MMS synthetic audio; Hindi-English included | No; the paper says it does not capture conversational code-switching | No | Not discussed | Read or synthetic, not validated by humans for synthetic sets, non-commercial licence |
| CoSHE-Eval / CoSHE-500 [CoSHE] | About 30 h (1,985 segments, about 53 s each) of conversational Hindi-English, mixed script, fillers transcribed; eval-only; CC-BY-NC | Yes (interviews and discussions; source not stated) | Not stated (16 kHz) | Some (digits and words mixed) | Evaluation only, non-commercial, broadcast/interview style rather than customer service |
| IndicVoices [IndicVoices] | 7,348 h (read 9%, extempore 74%, conversational 17%) across 22 languages, 145 districts; later release 23.7k h. Includes digital-payment and customer-care prompts with templated amounts and account numbers. Role-play conversations recorded over an 8 kHz telephone bridge. | Partly (role-play) | Partly (8 kHz bridge) | Yes (templated) | Role-plays are general, state- or district-specific, not real customer service. Mostly monolingual Hindi with colloquial mixing; English loans written in Devanagari. |
| Gram Vaani [GramVaani] | About 1,108 h (100 h labelled) of spontaneous Hindi phone messages left on an IVR, rural North India, mixed 8-48 kHz, crowdsourced transcripts | No (single-speaker voice messages) | Yes | Incidental | Monologues, noisy labels, little English |
| LAHAJA [Lahaja] | 12.5 h read and extempore Hindi, 132 speakers, 83 districts | No | No | Named entities | Accent benchmark only |
| LDC CALLFRIEND Hindi [CallFriend] | 60 unscripted phone conversations, 5-30 min, 8 kHz two-channel, Hindi speakers in US/Canada (1996) | Yes | Yes | Incidental | Old, diaspora, LDC licence, built for language ID (transcripts unclear) |
| Bali 2009 phone corpus [Bali09] | 400+ unscripted Hindi phone conversations by 900+ speakers, multiple dialects, 8 kHz | Yes | Yes | Incidental | Not public as far as I found |
| Verma et al. call-centre sets [Verma23] | C-HE (Hinglish, multi-domain) and C-HTKE (Hindi, Tamil, Kannada, English) from real call-centre recordings | Yes | Yes | Yes (verbatim) | Proprietary, not released |
| Sonexis Hinglish conversations v1 [Sonexis] | Gated sample (<1K rows, about 117 MB), speaker-separated 16 kHz audio, code-switch and interruption annotations | Yes | Not stated | Not stated | Tiny sample, non-commercial, provenance unclear |

**Main gaps**
- No public, commercially usable corpus has real two-party Hinglish customer-service phone calls with
  verbatim, consistently scripted transcripts. Every candidate is read, lecture, IVR monologue,
  role-play, proprietary, or a tiny or non-commercial sample (based on the table above).
- **Numbers and amounts are rare or templated.**
  - IndicVoices adds templated amounts and account numbers precisely because these entities "may not
    appear" in ordinary extempore talk [IndicVoices].
  - A vendor blog says there is no financial-entity benchmark (UPI IDs, IFSC, account numbers) and
    few code-mixed banking conversation datasets [Exotel] (unsourced vendor claim).
  - [CoSHE] warns that number normalisation (digits vs words) distorts WER.
- **Transcription conventions are not interoperable.** MUCS mixes English in both scripts
  inconsistently, IndicVoices writes English in Devanagari with Latin in brackets, CoSHE uses mixed
  script, and Verma23 converts everything to Devanagari. Any model trained on one is penalised on
  another ([MUCS21], [CoSHE]).
- **Speakers are skewed.** HingCoS speakers were mostly IIT Guwahati affiliates (62% male); Bali09
  analysed only male Delhi/western-UP speakers; Jabeen22 and Klingler17 are all female and small.

---

## Gaps / uncertain

- **No corpus frequencies for lexical fillers** (*matlab, woh, actually, basically, yaar, na*) in
  Hindi phone speech. Only learner blogs list them; [Jabeen22] covers vocal fillers *uh/um* only.
- **No source for self-correction or interruption rates** in Hinglish calls. Constructed examples are
  my inference.
- **Number read-back conventions** ("double", digit grouping, mixing Hindi and English digits) rest on
  a single low-authority learner page [ForeignNumbers] plus [Kaiwa]. I found no phonetic or
  sociolinguistic study. The "triple" convention is unverified.
- **No study of "sir/madam/ji" in Indian call centres** specifically. Larina & Suryanarayan (2013)
  "Madam or aunty ji" and Larina, Suryanarayan & Yuryeva (2019) exist, but I could not read them; the
  RUDN/UTM link refused the connection.
- **Haryanvi copula *sai/se***, Bihari Hindi *hum* for "I", and **Rajasthani-accented Hindi** features
  are not verified by solid sources. The Haryanvi pronoun data comes from a non-academic blog.
- **South Indian L2 Hindi errors** (gender agreement, *ne*): I found only the HiLearners (IJCNLP 2025
  Findings) dataset via search snippet, and the PDF did not download cleanly.
- **Script statistics** vary by what is counted: [Bali14] Table 2(a) gives about 93% Roman posts by my
  count, while [UWRoman] cites 84%. A YouTube figure (52% romanised Hindi, 1% Devanagari, Palakodety
  et al.) appeared only in a search snippet and was not read.
- **CoSHE provenance** (YouTube? podcasts?) and speaker counts are not stated on the dataset cards. My
  reading that it is "interview/broadcast-like" comes from sample transcripts.
- **Vendor blogs** ([Deepgram], [Exotel]) give plausible banking Hinglish examples but cite no data.
  Treat them as illustrative only.
- **"Code-mixing amount" targets in §1.4 are my inference.** No source measures English-token rates in
  real Hinglish customer-service calls.

---

## Sources (URLs actually read)

- [Bali14] Bali, Sharma, Choudhury, Vyas (2014), "I am borrowing ya mixing?" An Analysis of English-Hindi Code Mixing in Facebook. https://aclanthology.org/W14-3914.pdf
- [Bali09] Bali (2009), F0 cues for the discourse functions of "hã" in Hindi, Interspeech. https://www.isca-archive.org/interspeech_2009/bali09_interspeech.pdf
- [HingCoS] Sreeram, Dhawan, Sinha (2018), Hindi-English Code-Switching Speech Corpus. https://arxiv.org/pdf/1810.00662 (lab page figures from search result: https://www.iitg.ac.in/eee/emstlab/HingCoS_Database/HingCoS.html)
- [MUCS21] Diwan et al. (2021), MUCS 2021: Multilingual and code-switching ASR challenges for low resource Indian languages. https://www.isca-archive.org/interspeech_2021/diwan21_interspeech.pdf ; data page https://navana-tech.github.io/MUCS2021/data.html ; also Chadha et al. https://arxiv.org/pdf/2203.16578
- [Klingler17] Klingler (2017), Changes in Code-Switching Patterns among Hindi-English Bilinguals in Northern India, Lifespans and Styles. https://journals.ed.ac.uk/lifespansstyles/article/view/1827 (PDF: https://journals.ed.ac.uk/lifespansstyles/article/download/1827/pdf_17/7347)
- [Jabeen22] Jabeen & Betz (2022), Hesitations in Urdu/Hindi: Distribution and Properties of Fillers and Silences, Interspeech. https://www.isca-archive.org/interspeech_2022/jabeen22_interspeech.pdf
- [SemEval20] Patwa et al. (2020), SemEval-2020 Task 9: Overview of Sentiment Analysis of Code-Mixed Tweets. https://arxiv.org/pdf/2008.04277
- [LinCE] Aguilar et al. (2020), LinCE: A Centralized Benchmark for Linguistic Code-switching Evaluation. https://arxiv.org/pdf/2005.04322
- [GLUECoS] Khanuja et al. (2020), GLUECoS. https://arxiv.org/pdf/2004.12376
- [PHINC] Srivastava & Singh (2020), PHINC: A Parallel Hinglish Social Media Code-Mixed Corpus. https://arxiv.org/pdf/2004.09447
- [COMILINGUA] COMI-LINGUA (2025). https://arxiv.org/html/2503.21670v1
- [CSFLEURS] Yan et al. (2025), CS-FLEURS. https://arxiv.org/html/2509.14161v1
- [CoSHE] https://huggingface.co/datasets/soketlabs/CoSHE-Eval and https://huggingface.co/datasets/Trelis/CoSHE-500
- [IndicVoices] Javed et al. (2024), IndicVoices. https://arxiv.org/pdf/2403.01926
- [GramVaani] Bhanushali et al. (2022), Gram Vaani ASR Challenge on spontaneous telephone speech. https://www.isca-archive.org/interspeech_2022/bhanushali22_interspeech.pdf
- [Verma23] Verma, Shree, Modi (2023), ASR for Low Resource and Multilingual Noisy Code-Mixed Speech, Interspeech. https://www.isca-archive.org/interspeech_2023/verma23_interspeech.pdf
- [Lahaja] LAHAJA (2024). https://arxiv.org/abs/2408.11440
- [CallFriend] LDC CALLFRIEND Hindi catalogue entry (via search result summary). https://catalog.ldc.upenn.edu/LDC96S52
- [Sonexis] https://huggingface.co/datasets/sonexis-ai/hinglish-code-switched-conversations-v1
- [WikiIndEng] https://en.wikipedia.org/wiki/Indian_English
- [WikiBombay] https://en.wikipedia.org/wiki/Bombay_Hindi
- [WikiBihari] https://en.wikipedia.org/wiki/Bihari_Hindi
- [WikiHyd] https://en.wikipedia.org/wiki/Hyderabadi_Urdu
- [WikiHaryanvi] https://en.wikipedia.org/wiki/Haryanvi_language
- [WikiMarwari] https://en.wikipedia.org/wiki/Marwari_language
- [Jatland] (via search result) https://jatland.com/home/Introduction_to_Haryanavi_Language
- [UWRoman] Karamali, The Developing Orthographic Conventions of Roman Hindi-Urdu (slides). https://depts.washington.edu/sociolab/publications/documents/2-9-roman-hindi-urdu.pdf
- [Milestone] Milestone Localization (2021), So, what is Hinglish? (survey, n=744). https://www.milestoneloc.com/guide-to-hinglish-language
- [HindiPod] HindiPod101, The Most Common Phone Call Phrases in Hindi. https://www.hindipod101.com/blog/2021/10/07/hindi-phone-phrases/
- [Kaiwa] Kaiwa, Hindi phone call basics. https://trykaiwa.com/blog/hindi-phone-call-basics-realistic
- [ForeignNumbers] Hindi phone numbers. https://foreignnumbers.pages.dev/learn/hindi/phone-numbers
- [AwalEnglish] Adha, Dedh, Sawa! Fraction words. https://www.awalenglish.com/awals-english-blog/adha-dedh-sawa-fraction-words-in-english/
- [Edesy] Hindi and English COD call scripts. https://edesy.in/docs/order-calls/scripts/hindi-and-english-scripts
- [Deepgram] Hinglish voice AI speech recognition (vendor blog). https://deepgram.com/learn/hinglish-voice-ai-speech-recognition
- [Exotel] Hinglish conversational AI benchmarks for Indian banks (vendor blog). https://exotel.com/blog/hinglish-conversational-ai-benchmarks-for-indian-banks
- [Teachoo] (search snippet only, not opened) https://www.teachoo.com/7305/1851/Customer-Care-Covnersation/category/Call-Center/
