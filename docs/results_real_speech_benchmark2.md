# Real speech benchmark 2: Sarvam Saaras v4 and Whisper large-v3 on fresh clips

Second benchmark on real speech, run on 2026-12-01 on the second set of MUCS development clips described in [dev_dataset_real_speech.md](dev_dataset_real_speech.md). Scoring follows [evaluation_protocol.md](evaluation_protocol.md). The first benchmark is in [results_real_speech_benchmark1.md](results_real_speech_benchmark1.md).

**Status: preliminary development results on a very small set.**

Read these three points before the numbers:

- **The primary clips were prepared without any speech model.** Their text and cut points are MUCS's own, and a listener checked them before any model heard them. This removes the main flaw of benchmark 1.
- **The primary set is tiny.** 6 clips, 74 words, 34 seconds, six speakers. One word is 1.4 points of word error rate. The two systems differ by 4 word errors.
- **No clip contains a monetary amount.** Amount accuracy is not applicable, and the project's hypothesis is not tested here.

## Clips

| Group | Clips | Words | Audio | Speakers | How the transcripts were checked |
| --- | --- | --- | --- | --- | --- |
| Human-verified, primary | 6 | 74 | 34 s | 6 | One listener, before any model |
| Machine-checked, separate | 6 | 82 | 38 s | 6 | Sarvam `codemix` agreed with the MUCS text; no person listened |
| Excluded | 1 | 16 | 8 s | 1 | Not checked |

**Clip `mucs-slr104-0028` is excluded.** It is `unverified`: Sarvam wrote one word differently from the MUCS text and no person has listened. The protocol does not score unverified rows. Its audio was not sent to any system in this benchmark, and its transcript was not changed.

## What was run

Every system got the audio only: no reference, no prompt, no language hint. The systems and settings are the same as in benchmark 1.

| System | How it was run | Settings |
| --- | --- | --- |
| Sarvam Saaras v4, `codemix` mode | Sarvam API | Language detection on. Writes English words in Latin letters. |
| Sarvam Saaras v4, `transcribe` mode | Sarvam API | Language detection on. The API's default mode. |
| Sarvam Saaras v4, `verbatim` mode | Sarvam API | Language detection on. |
| Whisper large-v3 | Groq API, model `whisper-large-v3` | Temperature 0, language detected by the model. |

The existing scorer (`scripts/text_scoring.py`) and error labelling (`scripts/error_analysis.py`) were used unchanged.

## Primary result: 6 human-verified clips

| System | Raw WER | Normalized WER | Raw CER | Normalized CER | Substitutions / deletions / insertions |
| --- | --- | --- | --- | --- | --- |
| Sarvam Saaras v4, `codemix` | 29.7% | 12.2% | 12.4% | 8.1% | 8 / 1 / 0 |
| Sarvam Saaras v4, `transcribe` | 39.2% | 29.7% | 39.5% | 37.6% | 22 / 0 / 0 |
| Sarvam Saaras v4, `verbatim` | 40.5% | 39.2% | 44.6% | 44.1% | 29 / 0 / 0 |
| Whisper large-v3 | 36.5% | 17.6% | 17.5% | 12.9% | 12 / 1 / 0 |

- The substitution, deletion and insertion counts are for normalized WER.
- In words: Sarvam `codemix` has 9 word errors out of 74 and Whisper has 13.
- These are the protocol's standard scores. The script diagnostic has its own section below.

## Machine-checked clips, reported separately

No person listened to these 6 clips. They were accepted because Sarvam's `codemix` output agreed with the MUCS text, so Sarvam's near-zero result on them is close to automatic.

| System | Raw WER | Normalized WER | Raw CER | Normalized CER | Substitutions / deletions / insertions |
| --- | --- | --- | --- | --- | --- |
| Sarvam Saaras v4, `codemix` | 32.9% | 14.6% | 11.1% | 7.2% | 9 / 1 / 2 |
| Sarvam Saaras v4, `transcribe` | 52.4% | 42.7% | 46.3% | 44.2% | 32 / 1 / 2 |
| Sarvam Saaras v4, `verbatim` | 51.2% | 48.8% | 48.3% | 47.6% | 36 / 1 / 3 |
| Whisper large-v3 | 54.9% | 43.9% | 32.7% | 30.2% | 31 / 1 / 4 |

- Whisper and Sarvam `verbatim` both wrote clip `0032` in Urdu script. Those 12 words are most of the error for both.
- The two groups are not added together anywhere in this document.

## Diagnostic: errors left after script and spelling are set aside

**This is not WER.** It is a diagnostic that depends on the rough error labels described in [evaluation_protocol.md](evaluation_protocol.md), and it is kept apart from the standard scores above. It counts the normalized word errors that are not labelled `script`, `spelling` or `word_boundary`.

| System | Verified clips, of 74 words | Machine-checked clips, of 82 words |
| --- | --- | --- |
| Sarvam Saaras v4, `codemix` | 2 words (2.7%) | 0 words (0.0%) |
| Sarvam Saaras v4, `transcribe` | 5 words (6.8%) | 2 words (2.4%) |
| Sarvam Saaras v4, `verbatim` | 14 words (18.9%) | 14 words (17.1%) |
| Whisper large-v3 | 5 words (6.8%) | 21 words (25.6%) |

- Sarvam `verbatim` wrote one verified clip in Urdu script (9 words). That is most of its 14.
- The labelling overcounts Sarvam `transcribe` and `verbatim` by 4 words each on the verified clips; see [Label review](#label-review).
- On the machine-checked clips, one clip in Urdu script (12 words) is most of the count for both Whisper and Sarvam `verbatim`.

## Script-related errors

As in benchmark 1, most of the measured error is the same word written in a different script.

Word errors left after normalization, by label:

| System | Clips | `script` | `spelling` | `word_boundary` | `number_format` | `third_script` | `different_word` | Insertions | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sarvam `codemix` | Verified | 5 | 0 | 2 | 1 | 0 | 1 | 0 | 9 |
| Sarvam `transcribe` | Verified | 17 | 0 | 0 | 0 | 0 | 5 | 0 | 22 |
| Sarvam `verbatim` | Verified | 15 | 0 | 0 | 0 | 9 | 5 | 0 | 29 |
| Whisper large-v3 | Verified | 6 | 0 | 2 | 0 | 0 | 5 | 0 | 13 |
| Sarvam `codemix` | Machine-checked | 5 | 1 | 6 | 0 | 0 | 0 | 0 | 12 |
| Sarvam `transcribe` | Machine-checked | 26 | 1 | 6 | 0 | 0 | 2 | 0 | 35 |
| Sarvam `verbatim` | Machine-checked | 19 | 1 | 6 | 0 | 12 | 1 | 1 | 40 |
| Whisper large-v3 | Machine-checked | 9 | 0 | 6 | 0 | 12 | 7 | 2 | 36 |

How each system wrote the English words of the verified references:

| | English words | Written in Latin | Written in Devanagari | Other |
| --- | --- | --- | --- | --- |
| MUCS references | 26 | 21 | 5 | 0 |
| Sarvam `codemix` | 26 | 25 | 0 | 1 joined to its neighbour |
| Sarvam `transcribe` | 26 | 0 | 26 | 0 |
| Sarvam `verbatim` | 26 | 0 | 24 | 2 in Urdu script |
| Whisper large-v3 | 26 | 20 | 5 | 1 joined to its neighbour |

- **The references are still not consistent.** MUCS writes "click" in one clip and "क्लिक" in another, and "स्टाइल", "सेव" and "पेज" in Devanagari beside English words in Latin letters.
- **Sarvam's score is set by its output mode.** The same audio gives 12.2% normalized WER in `codemix` and 29.7% in `transcribe`.
- **Whisper mixes scripts inside one sentence.** In clip `0023` it wrote "Close Master View" in Latin letters and "बटन" in Devanagari.
- **Writing Hindi in Urdu script is not only a Whisper failure.** Whisper did it for one clip (`0032`, language detected as Urdu). Sarvam `verbatim` did it for two (`0026` and `0032`, language reported as `ur-IN`). Sarvam's other two modes did not: they wrote the same clips in Devanagari and Latin letters. These words are counted as errors and are not checked one by one.
- **Number format.** Sarvam `codemix` wrote the digit "1" where the reference has the word "एक". This is counted as an error in every column.

## Code-switching errors

Words that were wrong or missing, leaving out script, spelling and spacing differences, split by the language of the reference word:

| System | Clips | English words wrong | Hindi words wrong |
| --- | --- | --- | --- |
| Sarvam `codemix` | Verified | 0 of 26 | 2 of 48 |
| Sarvam `transcribe` | Verified | 4 of 26 | 1 of 48 |
| Whisper large-v3 | Verified | 0 of 26 | 5 of 48 |
| Sarvam `codemix` | Machine-checked | 0 of 36 | 0 of 46 |
| Whisper large-v3 | Machine-checked | 8 of 36 | 11 of 46 |

- **No system lost a word at the switch between languages** in the verified clips. The one deletion each for Sarvam `codemix` and Whisper is "power point" written as "PowerPoint".
- **Sarvam `transcribe`'s 4 English errors are labelling mistakes,** not recognition errors; see [Label review](#label-review).
- **Whisper's errors on verified clips are all Hindi words,** and four of the five are misspellings: "उधारन" for "उदाहरण", "अत्रह" for "अतः", "अंतरगत" for "अंतर्गत", "आब" for "अब". Under the protocol a misspelled word is an error.
- **Whisper's machine-checked count is mostly the Urdu-script clip:** 7 of the 8 English words and 5 of the 11 Hindi words. The other Hindi errors are again near-misses, such as "निगलने" for "निकलने" and "विविद" for "विविध".
- **One real switching error.** In clip `0030` Whisper wrote the English phrase "view settings for this account" in Devanagari and replaced "this" with the Hindi word "जिस".
- The split by language uses a hand-made list of English words that the references write in Devanagari. Four words were added to it for this set.

## Label review

The project read every labelled error in this run. The error labelling was used as it is, so the tables above include these known mistakes:

- **"close" against "क्लोज"** is labelled `different_word`. It is the same word in the other script. This affects Sarvam `transcribe` and `verbatim`: once in the verified clips and once in the machine-checked clips.
- **"ms power point" against "एम एस पावरपॉइंट"** is labelled as three `different_word` errors. It is the same phrase with different spacing and script. This affects Sarvam `transcribe` and `verbatim` in the verified clips.
- **"सब" for "sub"** is labelled `script` and forgiven, for Whisper and Sarvam. "सब" is also a Hindi word, but here it is the English word written in Devanagari.

With the first two corrected by hand, the diagnostic for the verified clips would be 1 word (1.4%) for Sarvam `transcribe` and 10 words (13.5%) for Sarvam `verbatim`. The scores in the tables are the scorer's own, uncorrected.

## Reference questions noted, references unchanged

No reference transcript was changed because of a model's output in this benchmark.

- **Clip `0022`, first word.** All four systems wrote "माने" where the MUCS reference has "मानिए". The listener was asked again and was not sure. The reference stands and every system is scored as wrong on this word. If "माने" is what was said, each system has one error fewer on the verified clips. A second listener would settle it.
- **Clip `0029`.** The reference writes "प्रिव्यू" and Sarvam `transcribe` wrote "प्रीव्यू". This is a spelling choice for a borrowed word and is counted as an error.

## Comparison with benchmark 1

Human-verified clips only. Benchmark 1 had 8 clips and 107 words; this one has 6 clips and 74 words. The two sets share no speaker.

Standard score, normalized WER:

| System | Benchmark 1 | Benchmark 2 |
| --- | --- | --- |
| Sarvam `codemix` | 9.3% | 12.2% |
| Sarvam `transcribe` | 30.8% | 29.7% |
| Sarvam `verbatim` | 30.8% | 39.2% |
| Whisper large-v3 | 32.7% | 17.6% |

Diagnostic, word errors left after script and spelling are set aside. Not WER:

| System | Benchmark 1 | Benchmark 2 |
| --- | --- | --- |
| Sarvam `codemix` | 0.0% | 2.7% |
| Sarvam `transcribe` | 1.9% | 6.8% |
| Sarvam `verbatim` | 0.9% | 18.9% |
| Whisper large-v3 | 19.6% | 6.8% |

- **Sarvam `codemix` holds up without its head start.** In benchmark 1 Sarvam had helped find the clip boundaries and flag transcript corrections. Here it had no such role, and its result is close: 9.3% then, 12.2% now.
- **Whisper looks much better here, for one reason.** Its benchmark 1 result was dominated by a single clip written in Urdu script, 13 of its 35 errors. In this benchmark its Urdu-script clip fell in the machine-checked group, so the verified group has none. Across both benchmarks Whisper did this on 2 of 28 clips.
- **The gap between the two systems is smaller and not settled.** On these verified clips the difference is 4 words by normalized WER and 3 words by the diagnostic. One of those words is the open question on clip `0022`.
- **Sarvam `verbatim` is less reliable than benchmark 1 suggested.** It wrote 2 of 12 clips in Urdu script here and none of 16 there.
- **Three findings repeat.** Script choice is the largest source of measured error. Words are not lost where the language changes. Whisper misspells Hindi words that Sarvam spells as the reference does.

## Limitations

- **Size.** 6 primary clips and 74 words cannot rank two systems. A different draw of six clips could reverse the order.
- **Easy audio.** The clips were filtered for clear pauses at both ends, so they are probably tidier than average. All are narrated software tutorials by single speakers.
- **Selection.** Clips `0024` to `0026` came from a random draw. Clips `0021` to `0023` were picked by the project from the utterances that passed the silence check, and the pick was not random.
- **One listener.** No clip was checked by a second person, so no result here is official under the protocol.
- **Sarvam had heard three primary clips once before.** After the listener verified `0021` to `0023`, the project owner asked for a Sarvam cross-check. Nothing was changed because of it, so it does not affect the references.
- **The machine-checked group favours Sarvam.** A clip entered it only if Sarvam's `codemix` output matched the MUCS text, and the one clip that did not match is excluded.
- **Whisper was run through a hosting service.** Groq's deployment may not behave exactly like the original implementation. Each system was run once.
- **Sarvam is shown in three modes.** Picking its best mode after seeing the scores would flatter it. `codemix` is the mode whose script habits are closest to the MUCS references.
- **The error labels are rough.** See [Label review](#label-review). WER and CER do not depend on them.
- **No monetary amounts, no conversation, no telephone audio, no noise.**

## What can and cannot be concluded

**Supported, for these clips only**

- Sarvam's `codemix` result in benchmark 1 was not just an effect of Sarvam having helped build that set.
- Script choice remains the largest source of measured error for both systems.
- Both Whisper and Sarvam `verbatim` can write a Hindi clip in Urdu script.
- On clear tutorial speech both systems get nearly every word right once script and spacing are set aside.

**Not supported**

- That either system is more accurate than the other. The difference is a few words on 74.
- Anything about monetary amounts, conversation, noisy audio, or telephone speech.
- Anything about fine-tuning. No model was trained or adapted.

**Still needed**

- More human-verified clips prepared without a model, ideally checked by two listeners.
- A fixed rule for the script of English words, or a script-neutral comparison.
- Real speech that contains monetary amounts.

## Files

Tracked in this repository:

- `benchmarks/real_speech_transcribe.py --set 2` runs each system on this set and saves its raw predictions and settings.
- `benchmarks/real_speech_score.py --set 2` scores them, saves every clip's labelled word errors, and lists the rows it did not score.
- `scripts/text_scoring.py` and `scripts/error_analysis.py` hold the scoring and labelling rules, with unit tests.

Kept locally in `outputs/real_speech_benchmark2/` and not tracked:

- Raw predictions and model settings, one file per system.
- Per-clip scores and individual word errors, one file per system.
- The corpus scores behind the tables above.

They are not published because they reproduce the MUCS transcripts almost word for word, and the license question for derived text is still open in [data_inventory.md](data_inventory.md). The audio and the manifest are also local.

The final test data was not touched: no reserved dataset was downloaded, listened to, or read.
