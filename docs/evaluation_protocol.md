# Evaluation protocol

This document defines how the research problem in [problem.md](problem.md) is evaluated: the format of the two manifests, how transcripts are normalized and scored, how clips are selected, and how the final test is reserved and locked. A manifest is a CSV file with one row per audio clip. It records where the clip came from, whether the project may use it, and the human-verified reference used for scoring.

**Status on 2026-12-01, end of Week 1**

- **Development manifest:** filled locally with 117 rows. One listener has verified 14 real speech clips. 14 more real clips and 40 synthetic clips are machine-checked. No row is `double_checked`, so no result is official. Counts are in [baseline_week1.md](baseline_week1.md).
- **Final test manifest:** header row only, 0 clips.
- **Final test sources:** reserved by name, from published metadata only. Nothing from them has been downloaded, listened to, or read. See [Reserved sources](#reserved-sources).
- **The final test is not locked.** Verification, licensing, and several rules are still open. See [What still blocks locking](#what-still-blocks-locking).
- No recordings of real people have been collected for this project.
- Baseline results so far are summarised in [baseline_week1.md](baseline_week1.md). All are preliminary.

## The two manifests

| File | Purpose | Allowed sources |
| --- | --- | --- |
| `manifests/dev_eval.csv` | Development: building the pipeline, defining normalization rules, analysing errors. | Sources cleared for development in [data_inventory.md](data_inventory.md), recordings made for this project with consent, and synthetic clips. |
| `manifests/final_test_locked.csv` | Final evaluation: each model is scored on it once, after the protocol is fixed. | Sources reserved for final evaluation in [data_inventory.md](data_inventory.md). |

Both files use the same columns, so the same scoring code runs on either.

Rules that apply to both:

- A clip appears in at most one manifest.
- A source that is reserved or unassigned in [data_inventory.md](data_inventory.md) never appears in `dev_eval.csv`.
- No recording and no speaker appears in both manifests. Where speaker identity is unknown, the whole source is kept on one side.
- Only rows with `permission_status` of `cleared` and `verification_status` of `double_checked` are scored.

## Storage and version control

- Manifest CSV files are ignored by Git through the existing `manifests/*.csv` rule in `.gitignore`. They are local files and are never committed.
- Audio lives under `data/`, which is also ignored.
- Because the manifests are not tracked, this document is the tracked definition of their format. Anyone can recreate an empty template from the header row below.

## File conventions

- Encoding: UTF-8 without a byte order mark. Line endings: LF.
- Separator: comma. Fields containing a comma, a double quote, or a line break are enclosed in double quotes, with inner double quotes doubled (RFC 4180).
- The first line is the header row, exactly as given below. Column order is fixed.
- One row per clip. No blank rows and no comment lines.
- An unknown or not-applicable value is an empty field. Words such as "NA" or "unknown" are not used.
- Where one field holds several values, they are separated by a vertical bar (`|`) with no spaces.

## Header row

```text
clip_id,source_dataset,source_reference,audio_path,audio_sha256,license,permission_status,speaker_ids,language,duration_seconds,transcript,verification_status,spoken_amounts_inr,amount_mention_count
```

## Columns

### Clip ID and source

| Column | Required | Format | Meaning |
| --- | --- | --- | --- |
| `clip_id` | Yes | Lowercase letters, digits, and hyphens | Identifier assigned by this project. Unique across both manifests and never reused. |
| `source_dataset` | Yes | Lowercase slug | Where the clip comes from. Current slugs: `mucs-slr104`, `coshe-eval`, `vaani-benchmark-v1`, `project-recording`, `synthetic-indus-pocket-tts`, `synthetic-fish-s3-pro`. A new slug is added here before it is used. |
| `source_reference` | Yes | Free text | The identifier of the clip inside its source, such as the original file or utterance name, so the clip can be traced back. For `project-recording`, the recording session identifier. |

#### Adjusted segment boundaries

MUCS segment timestamps are often misaligned: a clip cut at the source times can start or end inside a neighbouring sentence.

- Where this project moves the cut points, `source_reference` gives the new times, the words "boundaries adjusted by this project", and the source segment times.
- The transcript is still the source's text. Moving a boundary never changes it.
- Where a listener finds a word of the source transcript wrong, the transcript is corrected to what was said and `source_reference` adds "transcript corrected at verification". A model's output is never used to correct a transcript without a listener confirming it.
- A clip cut at source times that a listener finds misaligned is marked `rejected`. The re-cut clip gets a new `clip_id`.

#### Synthetic clips

`synthetic-fish-s3-pro` marks speech made by the daily pipeline in [synthetic_data_pipeline.md](synthetic_data_pipeline.md) with the Fish Audio S3 Pro model through OpenRouter or Vercel AI Gateway. It follows the rules below, with these differences: it has its own manifest under `data/synthetic-fish-s3-pro/manifest/`, never written into `dev_eval.csv` by code; its `license` is `LicenseRef-FishAudio-Terms` and its `permission_status` stays `pending` or `not_cleared` until a person clears the open licence questions; a clip is `machine_checked` when the Fish recogniser and a local Whisper model each recover every amount, and never `verified` by the pipeline.

`synthetic-indus-pocket-tts` marks speech generated by this project with the Indus-Labs `indus-pocket-tts` text-to-speech model (CC BY 4.0), from the sentences in `synthetic/amount_cases.csv`.

- Synthetic clips belong in the development manifest only. They never enter the final test.
- Results on synthetic clips are reported separately from results on real speech and are not combined with them.
- `source_reference` gives the case ID, the audio condition, and the random seed, so a clip can be regenerated.
- `transcript` holds the words the speech model was asked to say, after its own number expansion. The model can mis-speak, so the row starts as `unverified`. It can become `machine_checked` under the rule in the transcript section, and `verified` only when a person has listened.
- A clip a person finds mis-spoken is marked `rejected`. Its audio is kept as it is and is not regenerated in place. A corrected take is a new clip with a new `clip_id`.
- `spoken_amounts_inr` holds the amounts the sentence was written to contain.
- `speaker_ids` holds the synthetic voice name with a `tts-` prefix.
- The audio condition is `clean`, or `phone_noise` for the same clip limited to the telephone band with noise added.

### Audio path and file checksum

| Column | Required | Format | Meaning |
| --- | --- | --- | --- |
| `audio_path` | Yes | Relative path with forward slashes | Path to the audio file from the repository root. It must be under `data/`. |
| `audio_sha256` | Yes | 64 lowercase hexadecimal characters | SHA-256 of the audio file's bytes. Scoring refuses a clip whose file does not match. |

Audio is stored as 16-bit PCM WAV, the format `scripts/inspect_audio.py` supports.

### License or permission status

| Column | Required | Format | Meaning |
| --- | --- | --- | --- |
| `license` | Yes | SPDX identifier, or `project-consent` | The terms the clip is used under, for example `CC-BY-SA-4.0`. `project-consent` means a recording made for this project with the speakers' written consent. |
| `permission_status` | Yes | `cleared`, `pending`, or `not_cleared` | Whether the project has confirmed it may use the clip for evaluation. |

- `cleared`: the license or consent is confirmed and covers this use.
- `pending`: a question is open. Every open licensing item in [data_inventory.md](data_inventory.md) keeps the affected source at `pending`.
- `not_cleared`: the clip may not be used. The row is kept only to record the decision.

### Speaker ID

| Column | Required | Format | Meaning |
| --- | --- | --- | --- |
| `speaker_ids` | No | Identifiers separated by a vertical bar | The speakers in the clip, in order of first speech. Empty when the source gives no speaker identity. |

Identifiers are the source's own speaker IDs where they exist. For project recordings they are pseudonymous codes assigned by this project. Names and other personal details are never written to a manifest.

### Language and duration

| Column | Required | Format | Meaning |
| --- | --- | --- | --- |
| `language` | Yes | `hi-en`, `hi`, or `en` | `hi-en` for Hindi-English code-switched speech, `hi` for Hindi only, `en` for English only. |
| `duration_seconds` | Yes | Decimal number | Clip length as reported by `scripts/inspect_audio.py`. |

### Human-verified transcript

| Column | Required | Format | Meaning |
| --- | --- | --- | --- |
| `transcript` | Yes for scored rows | Single line of text | What was said, word for word. No translation, no correction of the speakers, and no line breaks. |
| `verification_status` | Yes | `unverified`, `machine_checked`, `verified`, `double_checked`, or `rejected` | How far checking has gone for both the transcript and the amounts. |

- `unverified`: nothing has checked the row against the audio. A transcript taken from the source dataset starts here, even if the source describes it as verified.
- `machine_checked`: speech recognition output agrees with the row. No person has listened. What counts as agreement is set out below, separately for synthetic and real speech.
- `verified`: one person has listened to the whole clip and confirmed the transcript and amounts.
- `double_checked`: a second person has independently confirmed them.
- `rejected`: a person has listened and found that the audio does not say what the transcript or amounts claim. The row is kept only to record the decision and is never scored. Every clip made from the same recording is rejected with it. Results reported before the rejection are kept, and scores without the clip are reported separately beside them.

**Machine check.** This status exists because, for a synthetic clip, the intended amounts are known from the sentence it was generated from. The only open question is whether the synthetic voice said them, and models can give evidence on that.

- The rule in this list is for rows with a synthetic `source_dataset`. Real speech has its own rule below.
- A clip passes when at least two models from different developers each recover every intended amount, using the lenient reading described under [Scoring](#scoring). Two versions or sizes of the same model count as one.
- A clip that does not pass stays `unverified` and is listed for a person to listen to. A failure can mean the voice mis-spoke, a model misheard, or the scorer could not read the transcript.
- The models used and the result for every clip are saved with the batch's outputs.
- A machine check confirms the amounts, not every word of the transcript.
- Results on `machine_checked` rows are preliminary and are labelled as machine-checked wherever they are reported. Models that took part in the check are favoured by it, because clips they misheard are the ones left out.

**Machine check for real speech.** Decided by the project owner on 2026-11-30.

- A real speech clip whose transcript comes from its source dataset can be `machine_checked` when one model, given only the audio, writes the same words as that transcript, ignoring spelling, script, and punctuation.
- The source transcript and the model's output are independent, so agreement is evidence that the transcript fits the clip.
- One model is enough here, unlike synthetic clips. Agreement is judged by reading, because a word written in the other script still counts as a WER error. The error labels can point to the differences, but a person reads them.
- A transcript corrected from a model's output cannot be machine-checked this way. It needs a listener.
- The status is not human verification, and results on these rows are labelled machine-checked and favour the model that took part.

A change of speaker inside the transcript is marked with `[S1]`, `[S2]`, and so on, numbered in the order given in `speaker_ids`.

### Spoken monetary amounts

| Column | Required | Format | Meaning |
| --- | --- | --- | --- |
| `spoken_amounts_inr` | No | Numbers separated by a vertical bar | Every monetary amount actually spoken in the clip, as a numeric rupee value, in the order spoken. |
| `amount_mention_count` | Yes for scored rows | Whole number | The number of values in `spoken_amounts_inr`. |

These two columns are the reference for the exact amount match rate defined in [problem.md](problem.md), and they follow its rules:

- Every mention is listed, including amounts that are later corrected or rejected, and amounts that are repeated. Nothing is merged or removed.
- The annotator records what was said, not what was meant, and does not mark which amount is final.
- Each value is a plain number: digits with an optional decimal point, no currency symbol, no thousands separators, and no words.
- A clip with no spoken amounts has an empty `spoken_amounts_inr` and an `amount_mention_count` of `0`.
- An empty `amount_mention_count` means the clip has not been annotated for amounts yet.

Format illustration only, not a manifest entry: for the fictional refund call in [problem.md](problem.md), the two fields would read `2500|2550|2450|2450|2450` and `5`.

## Scoring

Scoring is implemented in `scripts/amount_scoring.py` and produces the exact amount match rate defined in [problem.md](problem.md).

**Reading numbers.** Every number in the model transcript is read, whether or not it is money: digits, Hindi number words in either Devanagari or Latin letters, and English number words in either Latin or Devanagari script. A fraction word before digits applies to the leading unit, so "पौने 200" is read as 175.

**Hindi in Latin letters.** Romanised Hindi has no standard spelling, so the scorer holds a fixed list of usual spellings for each number word. Routine differences are ignored: "aa" for "a", "ee" for "i", doubled consonants, "w" for "v", and a dropped final "h". So "bara hazar panch so" and "baarah hazaar paanch sau" both read as 12,500.

Some of these words are also ordinary English or Hindi words: "do", "so", "teen", "char", "saat", "bees", "tees", "bara" (big), "tera" (your), "saath" (with). They are read as numbers only with support:

- The same run of number words holds an unambiguous Hindi number word, or lakh or crore, as in "do hazar". Digits and English number words do not count as support.
- Or a rupee word follows the run, as in "teen so bees rupe".
- "so" is read as 100 only straight after a number.
- "do" at the end of a run is read as 2 only when a rupee word follows, because it usually means "give".

**Pairing.** The reference amounts of a clip are matched, in order, against the numbers read from the transcript. A reference mention is matched only by an equal numeric value, and one number in the transcript can match only one mention. Numbers in the transcript that match nothing, such as dates, are ignored. A reference mention with no match is a miss.

**Two scores are reported side by side.**

| Score | What counts as reading the amount | Role |
| --- | --- | --- |
| Strict | Digits and correctly spelled number words only. For Hindi in Latin letters, the listed spellings. | Primary. This is the exact amount match rate. |
| Lenient | The same, plus Hindi number words, in either script, that are misspelled with roughly the same sound, run together, or split in two. | Secondary. Shows how much of the strict shortfall is spelling. |

- The lenient reading does not repair an amount when a word is missing or has been replaced by a different word.
- No two different numbers share a lenient spelling, so look-alike amounts such as 25 and 50 stay distinct. A unit test enforces this.
- The lenient reading sometimes reads an ordinary word as a number, for example साथ ("with") as 7. These are extra numbers and never count as matches, but they are a known source of noise.
- The lenient reading is deliberately cautious. A person reading the transcript may still recover amounts that it misses.
- Latin letters do not separate some Hindi sounds. "saat" is read as 7 and "saath" as 60, so a model that writes "saath so" for seven hundred is scored as a miss.

**Clips without amounts.** A clip whose `amount_mention_count` is `0` takes no part in the exact amount match rate. Its amount accuracy is reported as "not applicable", never as 0% or 100%. Such clips are kept for the general measures below.

**Word and character error rate.** Word error rate (WER) and character error rate (CER) are reported for every scored clip, with or without amounts, as general measures of transcription quality. They are reported beside the amount scores and never combined with them. They are implemented in `scripts/text_scoring.py`.

- **Counts.** Each score gives the substitutions, deletions, and insertions, and the rate: errors divided by the length of the reference. A rate can exceed 100% when a transcript has many extra words. A clip with an empty reference has no rate.
- **Words and characters.** Words are split at whitespace. Characters are Unicode code points, with one space between words, so a Hindi consonant and its vowel sign are two characters.
- **Corpus level.** The counts of all clips are added before dividing, so a long clip weighs more than a short one. It is not the mean of the per-clip rates.
- **Ties.** Where several alignments have the same number of errors, the one with the most matching words is used.

Every clip is scored twice.

| Score | Text used |
| --- | --- |
| Raw | Exactly as written. Case, punctuation, and digit style all count. |
| Normalized | After the rules under [Transcript normalization](#transcript-normalization). |

**Reporting by verification status.** Results are reported separately for each `verification_status` and are never merged into one figure. Human-verified clips (`verified`, `double_checked`) and `machine_checked` clips each get their own corpus score. Rows that are `unverified` or `rejected` are not scored.

**Error labels.** WER and CER say how much differs, not why. `scripts/error_analysis.py` labels each word error left after normalization. The labels are diagnostics, kept apart from the scores; see [Standard scores and diagnostics](#standard-scores-and-diagnostics).

| Label | Meaning |
| --- | --- |
| `script` | The same word in the other script, such as "tab" and "टैब". |
| `spelling` | An accepted spelling variant in the same script, such as जायेगा and जाएगा. |
| `word_boundary` | One word written as two, or two as one. |
| `number_format` | A number in digits on one side only. |
| `third_script` | A transcript word in Arabic script, as when Hindi speech is written as Urdu. It stays an error. |
| `different_word` | A substitution that is none of the above. |
| `deletion`, `insertion` | A word missing from, or added to, the transcript. |

- The labels are a diagnosis, not a score. WER and CER stay as defined above.
- "The same word" is decided by a rough comparison of consonant sounds. It can be wrong in both directions, most easily for very short words, so labelled errors are saved for inspection.
- A count of "word errors left after script and spelling are set aside" may be reported. It leaves out the first three labels. It is a diagnostic and is reported in its own table or section, never in a WER or CER table.

**Cross-check.** The unit tests compare this scorer with the `jiwer` library on over 400 English, Hindi, and mixed cases. The number of errors and the rates match exactly, per clip and per corpus. The split between substitutions and deletion-insertion pairs can differ where alignments tie.

A result is official only for rows that are `cleared` and `double_checked`. Until then both scores are preliminary, including results on `machine_checked` rows.

## Transcript normalization

These are the project's normalization rules for Hindi-English transcripts, **version 1**, fixed for development on 2026-12-01. They are implemented in `normalize_text` in `scripts/text_scoring.py`, which carries the version number, and the unit tests hold one example per rule.

**How the rules are applied**

- The same rules are applied to the reference and to the system's transcript. No system gets its own normalizer.
- They are used only for normalized WER and CER. Raw scores use the text as written.
- The amount scorer does not use them. It reads numbers from the transcript as written, under the rules in [Scoring](#scoring).
- A rule changes only by editing this table, the code, the tests, and the version number together. Saved score files record the version.

**Rules that change the text.** Each removes a difference that is not a recognition error.

| Rule | What it does | Example |
| --- | --- | --- |
| N1 | Unicode text is put in composed (NFC) form. | A letter typed with a separate nukta and the single-character form become the same. |
| N2 | Latin letters are lowercased. | "Click" becomes "click". |
| N3 | Punctuation is removed, including the danda. A hyphen becomes a space. An apostrophe is dropped. | "करें।" becomes "करें"; "आस-पास" becomes "आस पास"; "Don't" becomes "dont". |
| N4 | Devanagari digits become ASCII digits. | "२५५०" becomes "2550". |
| N5 | Grouping commas inside a number are dropped. | "2,550" becomes "2550"; "1,25,000" becomes "125000". |
| N6 | The nukta is dropped. | "हज़ार" becomes "हजार". |
| N7 | Chandrabindu becomes anusvara. | "बाएँ" becomes "बाएं". |
| N8 | Zero-width characters are dropped, and runs of whitespace become one space. | |

**Differences that are kept.** Each counts as an error in both raw and normalized scores.

| Rule | What is kept | Example of two texts that stay different |
| --- | --- | --- |
| K1 | Every other Hindi character: vowel signs, anusvara, visarga, virama, and the letters themselves. | "सात" and "साठ"; "में" and "मैं"; "है" and "हैं". |
| K2 | Every digit, and a decimal point between digits. | "2.5" and "25"; "2550" and "2450". |
| K3 | The percent sign and currency symbols. | "18%" and "18"; "₹3000" and "3000". |
| K4 | The script a word is written in. | "tab" and "टैब". |
| K5 | Whether a number is written in digits or in words. | "15" and "पंद्रह". |
| K6 | Word boundaries. | "tool bar" and "toolbar". |
| K7 | Spelling variants of one word. | "जायेगा" and "जाएगा". |

K4 to K7 are not recognition errors in the usual sense, and they are the largest part of the measured error so far. They are kept on purpose: removing them needs judgement about which words are "the same", and that judgement belongs in a diagnostic, not in the standard score. See the next section.

**How reference transcripts are written.** Normalization cannot make references consistent, so the references follow a convention too.

- **R1.** A transcript taken from a source dataset is kept as published, including its choice of script and its way of writing numbers. It is corrected only where a listener found a word wrong.
- **R2.** A transcript or correction written by this project puts Hindi words in Devanagari and English words in Latin letters, including English words used inside a Hindi sentence.
- **R3.** A transcript or correction written by this project writes numbers as they were spoken, in words, in the language spoken. The numeric value of an amount goes in `spoken_amounts_inr`, not in the transcript.
- **R4.** Case and punctuation in a reference are free, because N2 and N3 remove them.

MUCS references do not follow R2: they write some English words in Devanagari. Under R1 they are left as they are, and the script diagnostics report the effect.

**Not handled yet**

- Speaker tags such as `[S1]` in a transcript. No scored clip has them. They must be removed before scoring, and that rule is to be added before any two-speaker clip is scored.
- A script-neutral comparison. See [Not yet decided](#not-yet-decided).

## Standard scores and diagnostics

Two kinds of figures are reported, and they are never mixed.

**Standard scores.** Only these are called WER, CER, or amount match rate.

| Score | Defined in | Code |
| --- | --- | --- |
| Exact amount match rate, strict. The primary measure. | [Scoring](#scoring) and [problem.md](problem.md) | `scripts/amount_scoring.py` |
| Exact amount match rate, lenient. Secondary. | [Scoring](#scoring) | `scripts/amount_scoring.py` |
| WER, raw and normalized | [Scoring](#scoring) and [Transcript normalization](#transcript-normalization) | `scripts/text_scoring.py` |
| CER, raw and normalized | The same | `scripts/text_scoring.py` |

**Diagnostics.** These explain the standard scores. They depend on the error labels of `scripts/error_analysis.py`, which rest on a rough comparison of sounds.

- Counts of word errors by label: `script`, `spelling`, `word_boundary`, `number_format`, `third_script`, `different_word`, `deletion`, `insertion`.
- Word errors left after script and spelling are set aside.
- How each system wrote the English words: in Latin letters, in Devanagari, or otherwise.
- Wrong or missing words split by the language of the reference word.

**Rules that keep them apart**

1. A diagnostic is never shown in a WER or CER table. It gets its own table or section, headed as a diagnostic.
2. A diagnostic is never called "WER" or "CER" without the words that say what was left out.
3. Systems are compared, and the hypothesis is tested, on standard scores. Diagnostics may explain a difference; they do not decide it.
4. The scoring code cannot be changed by the labels: `scripts/text_scoring.py` does not use `scripts/error_analysis.py`.
5. Saved score files keep the two under separate keys, `standard` and `diagnostics`.
6. If a script-neutral WER is ever added, it will be a new score with its own name and written rules, added before the final test is locked. A diagnostic is not renamed into a score.

## Dataset selection policy

This section records how clips are chosen. It applies from 2026-12-01.

**Rules for every clip**

- A clip is used only from a source whose role in [data_inventory.md](data_inventory.md) allows it.
- No clip is dropped because a system scored badly on it. A clip is left out of a score only by its `verification_status` or `permission_status`, and every clip left out is reported with the reason.
- No reference is changed because of a system's output. A transcript is corrected only when a listener confirms what was said.
- No recording and no speaker appears in both manifests.

**Development clips**

- **Sources:** MUCS Hindi-English, synthetic clips generated by this project, and recordings made for this project with consent. On `main`, only the MUCS test archive has been used; the train and blind test archives have not been downloaded.
- **Fresh recordings.** A MUCS recording counts as used once any clip from it appears in any branch or working copy of this project. A set described as fresh draws only from unused recordings. 18 of the 30 test recordings are used so far.
- **Model-free preparation,** for any set meant to compare systems: the source's text and times are kept unchanged, clips are filtered using the audio and the source metadata only, the filter is written down before the wording is looked at, and the clips are drawn at random with a fixed seed. The method and the seed are recorded with the set.
- **Model-assisted preparation** is allowed for development. The set is labelled as such, the system that helped is named, and its results on that set are not treated as independent evidence.
- **Verification.** A listener's check gives `verified`. Agreement with a system gives `machine_checked` at most, and those clips are always reported separately.

**Final test clips**

- **Sources:** only those listed under [Reserved sources](#reserved-sources).
- **Nothing is opened before the lock commit.** Until the protocol and scoring code commit is recorded in the [Lock record](#lock-record), reserved data is not downloaded, listened to, or read.
- **Selection is fixed in advance.** The rule for drawing clips from each reserved source is written into this document before that source is opened. It uses the source's published metadata and a fixed random seed. It does not use any system's output or any listening.
- **Removal after the draw** is allowed only for reasons written down in advance: the clip is not cleared for use, the audio cannot be read, the speech is not Hindi or Hindi-English, or two listeners cannot establish what was said. Each removal is recorded with its reason. A clip is never removed for how a system performs on it.
- **Verification.** A final test clip is scored only when it is `cleared` and `double_checked`.

**Not decided**

- Which reserved sources will be used, and how many clips from each.
- How clips with spoken monetary amounts will be found in a reserved source. Any search of reserved transcripts would have to be automatic, written down before the source is opened, and run once.

## Locking the final test

The final test manifest is named `final_test_locked.csv` because it is meant to be frozen before any model is scored on it. It is **not locked yet**, and it is currently empty.

Locking means:

1. The development work is finished: normalization rules, pairing rules, and scoring code are fixed using `dev_eval.csv` only.
2. This protocol and the scoring code are committed, and that commit is recorded below.
3. Only then are reserved sources opened and the final manifest filled in and verified.
4. The SHA-256 of the finished manifest file is recorded below, with the date.
5. After that, the manifest is not edited. Each model is run on it once, and results are reported whatever they are.

Until step 2 is complete, reserved datasets are not downloaded, listened to, or read, and `final_test_locked.csv` stays header-only.

If a locked manifest has to change, for example because a clip turns out not to be cleared, the change is recorded here with its reason, and a new checksum replaces the old one.

### Reserved sources

Reserved on 2026-11-19 and confirmed on 2026-12-01. **Reserved does not mean locked.** It means the source is set aside for the final test and kept out of development.

Everything in this table comes from published pages: dataset cards, repository metadata, and publisher pages, as recorded in [data_inventory.md](data_inventory.md). No file, dataset viewer, audio clip, or transcript from these sources has been opened, and none is stored in this project's folders.

| Source | Manifest slug | Published split and size | License as published | Access | Role | Open before use |
| --- | --- | --- | --- | --- | --- | --- |
| CoSHE-Eval | `coshe-eval` | `eval`: 1,985 clips, about 30 hours | CC BY-NC 4.0 on the dataset card; stricter wording on the publisher's blog | Public, not gated | Reserved. Candidate for the final test. | Which license text governs, and rights to the underlying audio. |
| Vaani Benchmark V1.0, Hindi | `vaani-benchmark-v1` | `test`: 5,050 segments, about 10.9 hours, 1,062 speakers | CC BY 4.0 | Gated; conditions not read | Reserved. Candidate for the final test. | The access conditions, and the variable sample rate. |
| IndicVoices | None assigned | Hindi configuration with `train` and `valid` splits; no published test split found | CC BY 4.0 | Gated; conditions not read | Reserved. Whether it takes part is not decided. | Whether it is used at all. |
| Vaani main corpus | None assigned | Not applicable | CC BY 4.0 | Gated; conditions not read | Unassigned and unused. | Possible speaker overlap with the Vaani Benchmark. |

- Third-party subsets and repackagings of a reserved source are reserved too.
- Every MUCS partition is development data. None of it is part of the final test.
- A reserved source keeps `permission_status` `pending` until its open items in [data_inventory.md](data_inventory.md) are resolved.

### What still blocks locking

The final test cannot be locked yet. Each item below is open on 2026-12-01.

1. **Scoring rules are not final.** The number-reading rules are a first version, speaker tags are not handled, and the treatment of the same word in two scripts is undecided.
2. **No development result is official.** No development clip is `double_checked`, and every MUCS row is `pending` on a licensing question.
3. **No real speech with monetary amounts has been scored.** The primary measure has only been run on synthetic speech.
4. **Reserved sources are not cleared.** CoSHE-Eval has open license and rights questions, and the gated conditions of the others have not been read.
5. **The final selection rule is not written.** See [Dataset selection policy](#dataset-selection-policy).
6. **No lock commit is recorded.** Steps 2 to 4 above have not been started.

### Lock record

| Field | Value |
| --- | --- |
| Status | Not locked |
| Protocol and scoring code commit | Not recorded |
| Locked on | Not recorded |
| Manifest SHA-256 | Not recorded |
| Number of clips | 0 |
| Number of amount mentions | 0 |

## Not yet decided

- Whether transcripts written by this project should ever be fully romanized. For now they follow R2 under [Transcript normalization](#transcript-normalization): Devanagari for Hindi, Latin letters for English.
- The number-reading rules in `scripts/amount_scoring.py` are a first version and are not frozen. Not handled yet: digit shorthand such as "36-50" for 3,650, and approximate amounts.
- How to treat the same English word written in Latin and in Devanagari letters (`tab` and `टैब`). WER and CER count it as an error today (rule K4), which penalises a model for its choice of script. A script-neutral comparison would need a transliteration step that does not exist yet. Until then the effect is shown only by diagnostics.
- How to remove speaker tags before scoring.
- Which reserved sources will make up the final test, how many clips, and how clips with amounts are found. The licensing and rights questions for CoSHE-Eval in [data_inventory.md](data_inventory.md) must be resolved before any of its clips can be `cleared`.
- How development clips containing spoken monetary amounts will be obtained, since no reviewed dataset documents them.
- Whether per-mention details, such as which speaker said each amount, need a second file. The current format records values and order only.
