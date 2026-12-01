# Real speech benchmark 1: Sarvam Saaras v4 and Whisper large-v3

First benchmark on real speech, run on 2026-12-01 on the 16 MUCS development clips described in [dev_dataset_real_speech.md](dev_dataset_real_speech.md). Scoring follows [evaluation_protocol.md](evaluation_protocol.md).

**Status: preliminary development results. Not a fair comparison of the two systems.**

Read these three points before the numbers:

- **Sarvam helped build this test set.** Its output was used to find the clip boundaries, to machine-check 8 clips, and to flag the 5 reference corrections that a listener then confirmed. Whisper had no such role. Sarvam's scores here are not independent evidence.
- **The set is tiny.** 16 clips, 209 words, 74 seconds, five speakers, all narrated software tutorials. One clip moves a result by several points.
- **No clip contains a monetary amount.** Amount accuracy is not applicable, and the project's hypothesis is not tested here.

## What was run

Every system got the audio only: no reference, no prompt, no language hint.

| System | How it was run | Settings |
| --- | --- | --- |
| Sarvam Saaras v4, `codemix` mode | Sarvam API | Language detection on. Writes English words in Latin letters. |
| Sarvam Saaras v4, `transcribe` mode | Sarvam API | Language detection on. The API's default mode. |
| Sarvam Saaras v4, `verbatim` mode | Sarvam API | Language detection on. |
| Whisper large-v3 | Groq API, model `whisper-large-v3` | Temperature 0, language detected by the model. |

Sarvam is reported in all three output modes because the mode decides which script English words are written in, and that changes the score more than anything else.

## Primary result: 8 human-verified clips

107 reference words. A listener confirmed each of these transcripts.

| System | Raw WER | Normalized WER | Raw CER | Normalized CER | Substitutions / deletions / insertions |
| --- | --- | --- | --- | --- | --- |
| Sarvam Saaras v4, `codemix` | 21.5% | 9.3% | 11.4% | 8.7% | 10 / 0 / 0 |
| Sarvam Saaras v4, `transcribe` | 38.3% | 30.8% | 34.9% | 33.2% | 33 / 0 / 0 |
| Sarvam Saaras v4, `verbatim` | 33.6% | 30.8% | 33.9% | 33.2% | 33 / 0 / 0 |
| Whisper large-v3 | 44.9% | 32.7% | 27.9% | 24.9% | 35 / 0 / 0 |

The substitution, deletion and insertion counts are for normalized WER. These are the protocol's standard scores; the script diagnostic has its own section below.

## Machine-checked clips, reported separately

102 reference words. No person listened to these 8 clips; Sarvam's `codemix` output agreed with the MUCS transcript, which is how they were accepted. That makes Sarvam's near-zero result on them close to automatic.

| System | Raw WER | Normalized WER | Raw CER | Normalized CER | Substitutions / deletions / insertions |
| --- | --- | --- | --- | --- | --- |
| Sarvam Saaras v4, `codemix` | 35.3% | 12.7% | 15.4% | 10.7% | 13 / 0 / 0 |
| Sarvam Saaras v4, `transcribe` | 48.0% | 38.2% | 41.2% | 39.2% | 39 / 0 / 0 |
| Sarvam Saaras v4, `verbatim` | 41.2% | 38.2% | 40.1% | 39.2% | 39 / 0 / 0 |
| Whisper large-v3 | 39.2% | 31.4% | 28.2% | 26.7% | 31 / 0 / 1 |

The two groups are not added together anywhere in this document.

## Diagnostic: errors left after script and spelling are set aside

**This is not WER.** It is a diagnostic that depends on the rough error labels described in [evaluation_protocol.md](evaluation_protocol.md), and it is kept apart from the standard scores above. It counts the normalized word errors that are not labelled `script`, `spelling` or `word_boundary`.

| System | Verified clips, of 107 words | Machine-checked clips, of 102 words |
| --- | --- | --- |
| Sarvam Saaras v4, `codemix` | 0 words (0.0%) | 0 words (0.0%) |
| Sarvam Saaras v4, `transcribe` | 2 words (1.9%) | 0 words (0.0%) |
| Sarvam Saaras v4, `verbatim` | 1 word (0.9%) | 0 words (0.0%) |
| Whisper large-v3 | 21 words (19.6%) | 6 words (5.9%) |

Whisper's 21 words on the verified clips include one clip written entirely in Urdu script (13 words). Without that clip's words it has 8.

## Script-related errors

Most of the measured error is the same word written in a different script.

Word errors left after normalization, by label:

| System | Clips | `script` | `spelling` | `third_script` | `different_word` | Insertions | Total |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Sarvam `codemix` | Verified | 9 | 1 | 0 | 0 | 0 | 10 |
| Sarvam `transcribe` | Verified | 30 | 1 | 0 | 2 | 0 | 33 |
| Sarvam `verbatim` | Verified | 31 | 1 | 0 | 1 | 0 | 33 |
| Whisper large-v3 | Verified | 13 | 1 | 13 | 8 | 0 | 35 |
| Sarvam `codemix` | Machine-checked | 10 | 3 | 0 | 0 | 0 | 13 |
| Sarvam `transcribe` | Machine-checked | 37 | 2 | 0 | 0 | 0 | 39 |
| Sarvam `verbatim` | Machine-checked | 37 | 2 | 0 | 0 | 0 | 39 |
| Whisper large-v3 | Machine-checked | 24 | 2 | 0 | 5 | 1 | 32 |

How each system wrote the English words of the references:

| | English words | Written in Latin | Written in Devanagari |
| --- | --- | --- | --- |
| MUCS references, verified clips | 39 | 31 | 8 |
| Sarvam `codemix` | 39 | 38 | 1 |
| Sarvam `transcribe` and `verbatim` | 39 | 0 | 39 |
| Whisper large-v3 | 39 | 24 | 15 |

- **The references are not consistent.** MUCS writes "click" in one clip and "क्लिक" in another. No system can match both.
- **Sarvam's score is set by its output mode.** The same recognition gives 9.3% normalized WER in `codemix` and 30.8% in `transcribe`, because the second writes every English word in Devanagari.
- **Whisper is inconsistent between clips.** It wrote "text box" in Latin in one clip and "टेक्स्ट" in Devanagari in another.
- **One Whisper clip came out in Urdu script.** For clip `0007` Whisper detected Urdu and wrote the Hindi words in Arabic script. Every Hindi word in it counts as an error, although the words appear to be the right ones. This is a language-identification failure, and it is the largest single item in Whisper's result.

The project read through every distinct word pair that was labelled. The first pass had wrongly forgiven three Whisper errors: "Shorter" for "sorter" (twice) and a singular for a plural. Two labelling rules were tightened and the tables here are from the corrected run. Of the 63 distinct pairs now labelled `script`, one is borderline: a misspelled "desktop" in Devanagari. The comparison behind the label is still a rough one; see the protocol.

## Code-switching errors

Words that were wrong or missing, leaving out script and spelling differences, split by the language of the reference word:

| System | Clips | English words wrong | Hindi words wrong |
| --- | --- | --- | --- |
| Sarvam `codemix` | Verified | 0 of 39 | 0 of 68 |
| Sarvam `transcribe` | Verified | 2 of 39 | 0 of 68 |
| Whisper large-v3 | Verified | 4 of 39 | 17 of 68 |
| Sarvam `codemix` | Machine-checked | 0 of 47 | 0 of 55 |
| Whisper large-v3 | Machine-checked | 3 of 47 | 2 of 55 |

- **Neither system lost words at the switch between languages.** No English word was dropped or replaced by an unrelated word because it sat inside a Hindi sentence.
- **Whisper's Hindi count is mostly the Urdu-script clip:** 13 of the 17. The other 4 are misspellings such as "खूल" for "खोल".
- **Whisper's remaining errors are near-misses,** in both languages: "टैप" for "टैब", "Shorter" for "sorter", "ब्लिक" for "क्लिक", "पदर्शित" for "प्रदर्शित", "डायलोग" for "डायलॉग". Under the protocol a misspelled word is an error.
- **One Hindi word for an English one.** Sarvam wrote "नाम" where the reference has "name". The two sound alike, and the label treats them as the same word.
- The split by language uses a hand-made list of nine English words that the references write in Devanagari.

## Reference questions noted, references unchanged

No reference transcript was changed because of a model's output in this benchmark.

- **Clip `0018`.** Whisper wrote "not in R group". The original MUCS text said "not in rgroup"; the listener heard "not an r group" and the reference was corrected to that before this benchmark. Whisper is scored as wrong here. A second listener would settle it.
- **Clip `0016`.** The reference writes "पैन" (pane) and two Sarvam modes wrote "पेन". This is a spelling choice for a borrowed word and is counted as an error.

## What can and cannot be concluded

**Supported, for these 16 clips only**

- Script choice is the largest source of measured error for both systems. Normalized WER on mixed Hindi-English text mostly measures how closely a system's script habits match the reference's.
- Once script and spelling are set aside, both systems recognised nearly every word of clear, narrated tutorial speech.
- Whisper can mistake Hindi for Urdu and write the whole clip in the wrong script.

**Not supported**

- That Sarvam is more accurate than Whisper. The test set was built with Sarvam's help, which favours it by construction.
- Anything about monetary amounts, conversation, noisy audio, or telephone speech.
- Anything about fine-tuning. No model was trained or adapted.

**Needed for a fair comparison**

- Clips whose boundaries and transcripts were prepared without either system, and checked by listeners. A first small set of this kind is scored in [results_real_speech_benchmark2.md](results_real_speech_benchmark2.md).
- A fixed rule for the script of English words, or a script-neutral comparison.

## Files

Tracked in this repository:

- `benchmarks/real_speech_transcribe.py` runs each system and saves its raw predictions and settings.
- `benchmarks/real_speech_score.py` scores them and saves every clip's labelled word errors.
- `scripts/text_scoring.py` and `scripts/error_analysis.py` hold the scoring and labelling rules, with unit tests.

Kept locally in `outputs/real_speech_benchmark1/` and not tracked:

- Raw predictions and model settings, one file per system.
- Per-clip scores and individual word errors, one file per system.
- The corpus scores behind the tables above.

They are not published because they reproduce the MUCS transcripts almost word for word, and the license question for derived text is still open in [data_inventory.md](data_inventory.md). The audio and the manifest are also local.

The final test data was not touched: no reserved dataset was downloaded, listened to, or read.
