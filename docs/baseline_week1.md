# Week 1 baseline and evaluation status

This document sums up where the evaluation stands on 2026-12-01, at the end of Week 1: the baseline results so far, their limits, and the state of the manifests. The rules it refers to are in [evaluation_protocol.md](evaluation_protocol.md).

**Scope.** The `main` branch only. Research branches hold separate exploratory work and are not part of this baseline.

## Summary

- **The hypothesis is still untested.** It is about monetary amounts in natural two-speaker Hindi-English conversations ([problem.md](problem.md)). No such speech has been scored.
- **Amount accuracy has been measured on synthetic speech only.** Two large systems read almost every amount; a small one read fewer than half.
- **WER and CER have been measured on 28 real clips,** none of which contains an amount. Most of the measured error is the same word written in a different script.
- **No result is official.** The protocol requires clips that are cleared and checked by two listeners. No clip meets that yet.
- **The final test is reserved, not locked.** Nothing from the reserved sources has been opened.

## Baseline results

Every number here is preliminary. Each links to the document that reports it in full.

### 1. Amount accuracy on synthetic speech

The project's primary measure, the exact amount match rate. From [results_synthetic_batch1.md](results_synthetic_batch1.md): 42 generated sentences, one synthetic voice, 51 amounts after one mis-spoken sentence was excluded.

| System | Clean, strict | Clean, lenient | Phone band and noise, strict | Phone band and noise, lenient |
| --- | --- | --- | --- | --- |
| Sarvam Saaras v4, digits mode | 51 (100%) | 51 (100%) | 50 (98%) | 50 (98%) |
| Sarvam Saaras v4, as-spoken mode | 50 (98%) | 50 (98%) | 50 (98%) | 50 (98%) |
| Whisper large-v3 | 44 (86%) | 50 (98%) | 40 (78%) | 49 (96%) |
| Whisper small | 16 (31%) | 25 (49%) | 17 (33%) | 23 (45%) |
| Nemotron 3 Nano Omni | 22 (43%) | 23 (45%) | Not run | Not run |

- Strict counts digits and correctly spelled number words. Lenient also accepts near-miss spellings of Hindi number words.
- No person has listened to these clips, except the one sentence that was rejected.

### 2. WER and CER on real speech: standard scores

From [results_real_speech_benchmark1.md](results_real_speech_benchmark1.md) and [results_real_speech_benchmark2.md](results_real_speech_benchmark2.md). MUCS narrated tutorials, no amounts. Normalization version 1.

**Human-verified clips.** One listener confirmed each transcript.

| System | Benchmark 1: raw WER | Normalized WER | Raw CER | Normalized CER | Benchmark 2: raw WER | Normalized WER | Raw CER | Normalized CER |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sarvam Saaras v4, `codemix` | 21.5% | 9.3% | 11.4% | 8.7% | 29.7% | 12.2% | 12.4% | 8.1% |
| Sarvam Saaras v4, `transcribe` | 38.3% | 30.8% | 34.9% | 33.2% | 39.2% | 29.7% | 39.5% | 37.6% |
| Sarvam Saaras v4, `verbatim` | 33.6% | 30.8% | 33.9% | 33.2% | 40.5% | 39.2% | 44.6% | 44.1% |
| Whisper large-v3 | 44.9% | 32.7% | 27.9% | 24.9% | 36.5% | 17.6% | 17.5% | 12.9% |

- Benchmark 1: 8 clips, 107 words, 5 speakers. Sarvam helped find the clip boundaries, so its scores there are not independent.
- Benchmark 2: 6 clips, 74 words, 6 speakers. Prepared without any speech model. This is the fairer of the two.

**Machine-checked clips, reported separately.** No person listened. Sarvam's agreement with the source text is how they were accepted, so they favour Sarvam.

| System | Benchmark 1: raw WER | Normalized WER | Raw CER | Normalized CER | Benchmark 2: raw WER | Normalized WER | Raw CER | Normalized CER |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sarvam Saaras v4, `codemix` | 35.3% | 12.7% | 15.4% | 10.7% | 32.9% | 14.6% | 11.1% | 7.2% |
| Sarvam Saaras v4, `transcribe` | 48.0% | 38.2% | 41.2% | 39.2% | 52.4% | 42.7% | 46.3% | 44.2% |
| Sarvam Saaras v4, `verbatim` | 41.2% | 38.2% | 40.1% | 39.2% | 51.2% | 48.8% | 48.3% | 47.6% |
| Whisper large-v3 | 39.2% | 31.4% | 28.2% | 26.7% | 54.9% | 43.9% | 32.7% | 30.2% |

- Benchmark 1: 8 clips, 102 words. Benchmark 2: 6 clips, 82 words.
- The two benchmarks, and the two groups, are never added together.

### 3. Script diagnostics

**These are not WER.** They depend on rough error labels and are kept apart from the standard scores, under the rules in [evaluation_protocol.md](evaluation_protocol.md#standard-scores-and-diagnostics).

Word errors left on the human-verified clips after script, spelling, and word-spacing differences are set aside:

| System | Benchmark 1, of 107 words | Benchmark 2, of 74 words |
| --- | --- | --- |
| Sarvam Saaras v4, `codemix` | 0 | 2 |
| Sarvam Saaras v4, `transcribe` | 2 | 5 |
| Sarvam Saaras v4, `verbatim` | 1 | 14 |
| Whisper large-v3 | 21 | 5 |

- **Script choice is the largest source of measured error.** The same Sarvam recognition scores 12.2% normalized WER in one output mode and 29.7% in another, because the second writes English words in Devanagari.
- **Hindi written in Urdu script.** Whisper did this on 2 of 28 clips, and Sarvam's `verbatim` mode on 2 of 28, both in benchmark 2. One such clip accounts for 13 of Whisper's 21 words in benchmark 1 and 9 of Sarvam `verbatim`'s 14 in benchmark 2.
- **Known labelling mistakes** overcount Sarvam's `transcribe` and `verbatim` modes by 4 words each in benchmark 2. They are listed in the benchmark document and are not corrected in this table.

## What the baseline supports

- On clear synthetic speech, the two large systems transcribe almost every rupee amount, and how a system writes numbers changes its strict score.
- On clear tutorial speech, both large systems get nearly every word right once script and spacing are set aside.
- Sarvam's `codemix` result is similar on clips it had no part in preparing: 9.3% normalized WER in benchmark 1, 12.2% in benchmark 2.
- Standard WER on mixed Hindi-English text mostly measures how closely a system's script habits match the reference's.

## What it does not support

- Any claim about natural two-speaker conversations, telephone audio, or noisy audio.
- Any claim about monetary amounts in real speech.
- A ranking of Sarvam and Whisper. On the fair set they differ by 4 words out of 74.
- Any claim about fine-tuning. No model was trained or adapted on `main`.

## Limitations

- **No real speech with amounts.** None of the 3,136 MUCS test transcripts contains a money word, and no other permitted source documents amounts.
- **Tiny real speech sets.** 14 human-verified clips, 181 words, about 70 seconds of audio. One word moves a result by about one point.
- **One listener.** No clip has been checked by a second person.
- **Unresolved licensing.** Every MUCS row is `pending`, because the license question for this project's own annotations of MUCS audio is open.
- **One domain.** All real clips are narrated software tutorials by single speakers.
- **Model-assisted preparation.** The first real speech set was cut and partly corrected with Sarvam's help. The machine-checked clips in both sets were accepted on Sarvam's agreement.
- **Tidy clips.** The second set was filtered for clear pauses at both ends, so it is probably easier than average.
- **Inconsistent references.** MUCS writes some English words in Devanagari and others in Latin letters. No system can match both.
- **Synthetic speech is not real speech.** One voice, one take per sentence, and a speech model whose authors checked it with Whisper large-v3.
- **Hosted systems, single runs.** Whisper large-v3 was run through a hosting service, and each system was run once.
- **Rough diagnostics.** The error labels can be wrong in both directions.
- **Unpublished local files.** Audio, manifests, raw predictions, and the scripts behind the synthetic batch are local only, so the numbers cannot be reproduced from a fresh clone.

## Manifest status

Counts from the local manifests on 2026-12-01. The manifests are not tracked; see [evaluation_protocol.md](evaluation_protocol.md#storage-and-version-control).

**Development manifest, `manifests/dev_eval.csv`: 117 rows**

| Source | Rows | `verified` | `machine_checked` | `unverified` | `rejected` | `double_checked` | Permission |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MUCS, real speech | 33 | 14 | 14 | 2 | 3 | 0 | `pending` |
| Synthetic speech | 84 | 0 | 40 | 42 | 2 | 0 | `cleared` |
| Total | 117 | 14 | 54 | 44 | 5 | 0 | |

- **MUCS:** details of every clip are in [dev_dataset_real_speech.md](dev_dataset_real_speech.md). The two unverified rows are a superseded trial clip and clip `0028`. The three rejected rows are the first cuts that a listener found misaligned.
- **Synthetic:** 42 sentences in two audio conditions. The 40 machine-checked rows are clean clips. The 42 unverified rows are the 41 telephone-band clips and one clean clip. The two rejected rows are the mis-spoken sentence.
- **Amount mentions:** 104 in the synthetic rows, 0 in the MUCS rows.
- **Official results:** none. No row is both `cleared` and `double_checked`.

**Final test manifest, `manifests/final_test_locked.csv`: header row only, 0 clips**

- **Not locked.** The lock record in the protocol is empty.
- **Sources reserved by name:** CoSHE-Eval and Vaani Benchmark V1.0 as candidates, IndicVoices undecided. See [Reserved sources](evaluation_protocol.md#reserved-sources).
- **Nothing opened.** No audio, transcript, file, or dataset viewer from a reserved source has been downloaded, listened to, or read. Only published dataset cards and publisher pages were used.

## Evaluation setup at the end of Week 1

**In place**

- Manifest format and verification statuses.
- WER and CER scorer with normalization version 1, cross-checked against `jiwer`.
- Amount scorer with strict and lenient readings, in Devanagari and Latin letters.
- Error labelling, used for diagnostics only.
- Rules that keep standard scores and diagnostics apart.
- Dataset selection policy, for development and for the final test.
- Reserved final test sources, recorded from published metadata.

**Still open before the final test can be locked.** The full list is under [What still blocks locking](evaluation_protocol.md#what-still-blocks-locking).

- Real speech that contains monetary amounts, for development.
- A second listener, and resolved licensing, so that any result can be official.
- The treatment of the same word written in two scripts.
- Frozen number-reading rules.
- Cleared rights for the reserved sources, and a written rule for drawing clips from them.

## Files

- Scorers and tests: `scripts/` and `tests/`. Run with `python -m unittest discover -s tests`.
- Benchmark scripts: `benchmarks/`.
- Results: the three results documents linked above.
- Local only: `data/`, `manifests/*.csv`, `outputs/`.
