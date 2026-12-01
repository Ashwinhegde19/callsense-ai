# Development dataset: real speech from MUCS

This document records the real speech clips prepared for development, and which of them a person has checked. The manifest format and status values are defined in [evaluation_protocol.md](evaluation_protocol.md).

**Status on 2026-12-01:** 29 clips prepared, in two sets. 14 are verified by one listener. 14 are machine-checked: one model agreed with the MUCS transcript, and no person has listened. 1 is unverified and not scored.

- **First set, 16 clips.** Their boundaries were found with the help of a speech model. The first benchmark on them is in [results_real_speech_benchmark1.md](results_real_speech_benchmark1.md).
- **Second set, 13 fresh clips.** Chosen and cut without any speech model; see [Second set](#second-set-fresh-clips-prepared-without-speech-models). The benchmark on them is in [results_real_speech_benchmark2.md](results_real_speech_benchmark2.md).

## Purpose and limits

- These clips are for general transcription measures (word and character error rate) on real Hindi-English speech, and for checking that the pipeline handles mixed-script text.
- **None of them contains a monetary amount.** Their amount accuracy is "not applicable". They cannot test the project's hypothesis.
- All clips are single-speaker narration from software tutorials, not two-speaker conversation.

## Source and license

- **Source:** MUCS 2021 sub-task 2, OpenSLR 104, Hindi-English test archive (`Hindi-English_test.tar.gz`). See [data_inventory.md](data_inventory.md).
- **License:** CC BY-SA 4.0.
- **Permission status:** `pending` for every row, because the open licensing items in the inventory are not resolved.
- **Not in this repository:** the audio and the MUCS transcripts. Both stay in the local `data/` folder and the local manifest. This document lists identifiers and times only.
- **Final test data:** no reserved dataset was downloaded, listened to, or read.

## First set: clips with adjusted boundaries

Times are seconds from the start of the MUCS recording. "Source segment" is the time range given by MUCS; "Clip" is the range actually cut.

| Clip ID | MUCS utterance | Speaker | Source segment | Clip | Length | Status | Amount accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `mucs-slr104-0005` | `656852_dNHXkqqVPqWYhzis_0012` | 656852 | 84.0-89.0 | 83.10-87.75 | 4.65 s | `verified` | Not applicable |
| `mucs-slr104-0006` | `270589_FV8hkymGWcy53lrf_0008` | 270589 | 48.0-53.0 | 51.00-55.00 | 4.00 s | `verified` | Not applicable |
| `mucs-slr104-0007` | `610773_nImMxiSAAmCMR3yi_0026` | 610773 | 159.0-166.0 | 160.10-164.75 | 4.65 s | `verified` | Not applicable |
| `mucs-slr104-0008` | `656144_VU6OA7HUqTpQNtm2_0034` | 656144 | 168.0-173.0 | 168.05-172.25 | 4.20 s | `machine_checked` | Not applicable |
| `mucs-slr104-0009` | `137494_fpL6MBSZsci9dyAn_0058` | 137494 | 254.0-261.0 | 255.47-260.27 | 4.80 s | `machine_checked` | Not applicable |
| `mucs-slr104-0010` | `656852_dNHXkqqVPqWYhzis_0027` | 656852 | 168.0-174.0 | 167.11-171.45 | 4.34 s | `verified` | Not applicable |
| `mucs-slr104-0011` | `270589_FV8hkymGWcy53lrf_0032` | 270589 | 173.0-180.0 | 177.61-182.10 | 4.49 s | `verified` | Not applicable |
| `mucs-slr104-0012` | `610773_nImMxiSAAmCMR3yi_0049` | 610773 | 285.0-290.0 | 284.99-290.62 | 5.63 s | `machine_checked` | Not applicable |
| `mucs-slr104-0013` | `656144_VU6OA7HUqTpQNtm2_0060` | 656144 | 292.0-297.0 | 291.99-296.35 | 4.36 s | `machine_checked` | Not applicable |
| `mucs-slr104-0014` | `137494_fpL6MBSZsci9dyAn_0087` | 137494 | 389.0-396.0 | 389.86-395.75 | 5.89 s | `machine_checked` | Not applicable |
| `mucs-slr104-0015` | `656852_dNHXkqqVPqWYhzis_0044` | 656852 | 254.0-261.0 | 253.23-258.13 | 4.90 s | `verified` | Not applicable |
| `mucs-slr104-0016` | `270589_FV8hkymGWcy53lrf_0046` | 270589 | 241.0-248.0 | 243.63-248.61 | 4.98 s | `verified` | Not applicable |
| `mucs-slr104-0017` | `610773_nImMxiSAAmCMR3yi_0058` | 610773 | 329.0-334.0 | 328.83-332.85 | 4.02 s | `machine_checked` | Not applicable |
| `mucs-slr104-0018` | `656144_VU6OA7HUqTpQNtm2_0103` | 656144 | 484.0-490.0 | 483.87-488.77 | 4.90 s | `verified` | Not applicable |
| `mucs-slr104-0019` | `137494_fpL6MBSZsci9dyAn_0118` | 137494 | 565.0-571.0 | 567.97-572.03 | 4.06 s | `machine_checked` | Not applicable |
| `mucs-slr104-0020` | `137494_fpL6MBSZsci9dyAn_0022` | 137494 | 95.0-101.0 | 97.09-100.81 | 3.72 s | `machine_checked` | Not applicable |

The 16 clips come from five recordings, each with a different speaker ID in the MUCS files. All are 16 kHz mono, 16-bit.

Rows not in this set:

- `mucs-slr104-0002`, `0003`, `0004`: the first three sentences cut at the source times. A listener found them misaligned, so they are `rejected`. Clips `0005` to `0007` replace them.
- `mucs-slr104-0001`: the first trial clip, cut at the source times and never checked by a person. Clip `0020` is the same sentence cut at its pauses and is used instead.

## Second set: fresh clips, prepared without speech models

The first set cannot compare systems fairly, because one of the systems helped prepare it. This set was prepared on 2026-12-01 to avoid that.

- **Fresh recordings.** Every clip comes from a MUCS recording that has no clip in `main`, in any research branch, or in any local working copy. 25 of the 30 test recordings were unused before this set, and 22 after its first three clips.
- **MUCS text and times, unchanged.** The reference is the MUCS transcript as published. The clip is cut exactly at the MUCS segment times.
- **No speech model before the checks.** No model was used to choose a clip, set a boundary, or correct a transcript.

| Clip ID | MUCS utterance | Speaker | Clip, same as the source segment | Length | Status | Amount accuracy |
| --- | --- | --- | --- | --- | --- | --- |
| `mucs-slr104-0021` | `103725_UO5ZLDtkc8QMi9Hk_0001` | 103725 | 7.0-15.0 | 8.0 s | `verified` | Not applicable |
| `mucs-slr104-0022` | `347099_K5BlLYB9ynemLTVa_0021` | 347099 | 138.0-143.0 | 5.0 s | `verified` | Not applicable |
| `mucs-slr104-0023` | `598753_406yMKxIdSDHRf8H_0075` | 598753 | 387.0-392.0 | 5.0 s | `verified` | Not applicable |
| `mucs-slr104-0024` | `161768_ZQC2TFqLsvNDq9bP_0076` | 161768 | 424.0-429.0 | 5.0 s | `verified` | Not applicable |
| `mucs-slr104-0025` | `323507_HgEJsLGKNWSFl8T7_0024` | 323507 | 154.0-160.0 | 6.0 s | `verified` | Not applicable |
| `mucs-slr104-0026` | `360746_4oLp3bc9OSJbDrwM_0040` | 360746 | 290.0-295.0 | 5.0 s | `verified` | Not applicable |
| `mucs-slr104-0027` | `453832_n3lwFhZkSdbJkOa0_0071` | 453832 | 429.0-437.0 | 8.0 s | `machine_checked` | Not applicable |
| `mucs-slr104-0028` | `478254_aVTioioyNUVPGF4t_0075` | 478254 | 406.0-414.0 | 8.0 s | `unverified` | Not applicable |
| `mucs-slr104-0029` | `508088_RRrEfkw4Rh5TdJkS_0052` | 508088 | 350.0-355.0 | 5.0 s | `machine_checked` | Not applicable |
| `mucs-slr104-0030` | `521245_Psh5UDSFbhWLZ3gk_0142` | 521245 | 736.0-741.0 | 5.0 s | `machine_checked` | Not applicable |
| `mucs-slr104-0031` | `791308_kGQKLyQ1HtnUNL1d_0056` | 791308 | 263.0-267.0 | 4.0 s | `machine_checked` | Not applicable |
| `mucs-slr104-0032` | `834022_lHGLSlYIb1clRBRF_0041` | 834022 | 220.0-228.0 | 8.0 s | `machine_checked` | Not applicable |
| `mucs-slr104-0033` | `957491_4xyIm2P6Xzlin341_0119` | 957491 | 630.0-638.0 | 8.0 s | `machine_checked` | Not applicable |

The 13 clips come from 13 recordings and 13 speaker IDs, none shared with the first set. All are 16 kHz mono, 16-bit. The lengths include silence before and after the speech, because the source boundaries were kept.

### How the fresh clips were chosen

MUCS segment times are often wrong, so a clip cut at them needs some evidence that it holds the right sentence. Only the loudness of the audio was used for this.

An utterance qualified when:

1. Both of its MUCS times fall inside a pause of 0.2 seconds or more, so no word is cut at either end.
2. It lasts 3 to 10 seconds.
3. Its transcript has at least 7 words, with at least 2 in Latin letters and at least 3 in Devanagari.
4. The amount of text fits the amount of speech: letters per second of speech within 20% of the middle value for that recording.
5. The speech starts within 1.5 seconds of the first time and ends within 2 seconds of the last, and no sample is clipped.

- **Clips `0024` to `0033`.** 14 of the 22 unused recordings had at least one qualifying utterance. Ten recordings, and one qualifying utterance from each, were drawn at random with a fixed seed. The wording played no part in the draw.
- **Clips `0021` to `0023`.** Made earlier the same day from three other recordings, with a simpler form of the same check: both times inside a pause and a plausible amount of text. The project picked them from the utterances that passed. The pick was not random.

Limits of this method:

- **It does not prove the words match.** That is what the listener's check is for.
- **It favours tidy speech.** Sentences with clear pauses on both sides are probably easier than average.
- **Every clip mixes both languages by rule 3.** The set says nothing about how often speakers switch.

### Checks on the fresh clips

| Clips | Check | Result |
| --- | --- | --- |
| `0021`, `0022`, `0023` | One listener, the project owner, on 2026-12-01 | All three matched. `verified` |
| `0024`, `0025`, `0026` | The same listener, on 2026-12-01 | All three matched. `verified` |
| `0027`, `0029`, `0030`, `0031`, `0032`, `0033` | Sarvam Saaras v4, `codemix` mode, audio only. No person listened. | Same words as the MUCS transcript. `machine_checked` |
| `0028` | Sarvam Saaras v4, `codemix` mode, audio only. No person listened. | One word differs. Left `unverified`, not scored |

- **The six verified clips are the model-free part of this set.** When the listener checked them, no speech model had heard them.
- **Sarvam heard `0021` to `0023` afterwards,** at the project owner's request. It wrote the same words for two clips. For `0022` it wrote a different first word. The listener was not sure which is right, so the MUCS transcript stands. A second listener would settle it.
- **No speech model heard `0024` to `0026` before the benchmark.**
- **The six machine-checked clips favour Sarvam.** The project owner decided on 2026-12-01 to accept Sarvam's agreement for the clips not yet heard, under the rule for real speech in [evaluation_protocol.md](evaluation_protocol.md). Agreement was judged from the error labels and by reading the two texts. The differences were script, the spelling of one Hindi word, and words joined or split ("toolbar" and "tool bar").
- **Clip `0028` shows the bias.** It is the clip Sarvam did not match, and it is the one left out. Its transcript was not changed.
- **Whisper first heard these clips in the benchmark,** which was run after all the checks above. Clip `0028` was not sent to any system in it.

## Human verification

First set. One listener, the project owner, on 2026-11-30. Checks on the second set are listed [above](#checks-on-the-fresh-clips).

| Clips | What was heard | Result |
| --- | --- | --- |
| `0002`, `0003`, `0004` (source times) | The first did not match. The second began with the previous sentence. The third had extra speech before the sentence. | `rejected` |
| `0005`, `0006`, `0007` (re-cut) | All three matched their reference transcripts from first word to last. | `verified` |
| `0010`, `0011`, `0015`, `0016`, `0018` | In each, one word or phrase of the MUCS reference was not what was said. The listener confirmed the wording that Sarvam had written. | Transcript corrected, then `verified` |

The five corrections were: a mistyped first word, "we" written for "view" (twice in one sentence), two plurals that were spoken as singulars, and "not in rgroup" for "not an r group". The local manifest marks these rows "transcript corrected at verification".

No clip has been checked by a second listener, so none is `double_checked` and no result on them would be official.

## How the clip boundaries were set in the first set

The MUCS paper lists misaligned segment timestamps as a known defect, and all three clips first cut at source times showed it. The error is not constant: one clip was late, one early, one loose.

Each clip was therefore re-cut as follows:

1. A window of 6 seconds either side of the source segment was taken from the full recording.
2. The window was split into stretches of speech at pauses of 0.2 seconds or more.
3. Each stretch was transcribed with Sarvam Saaras v4. The reference text was never sent to the model.
4. The run of stretches whose text was closest to the MUCS reference was chosen, and the audio was cut inside the pauses before and after it.

Two points follow from this.

- **The reference transcript is always the MUCS text.** The model located the sentence; it did not write the reference.
- **A model under evaluation helped choose the boundaries.** This may favour Sarvam slightly on these clips. A listener's check of every clip is what the status rests on, not the model.

One clip, `0012`, was set by hand: the automatic cut ran into the next sentence, and the end was moved to a 0.16 second pause.

For five clips the model's text differed from the reference in a word or phrase. The listener then checked those five and found the MUCS reference wrong in every case; see [Human verification](#human-verification). The model's text was never used as a reference without that check.

For the other 8 clips, the model's text agreed with the MUCS reference apart from spelling, script, and punctuation, in both of its output modes. On 2026-11-30 the project owner decided to accept that agreement without listening. These rows are `machine_checked`, not `verified`, under the rule for real speech in [evaluation_protocol.md](evaluation_protocol.md).

- Agreement was judged by reading the two texts. No word error rate rule existed at the time, and the current one still counts a word in the other script as an error.
- Only one model took part. Results on these 8 clips may favour Sarvam and are labelled machine-checked wherever they are reported.

## Other observations about MUCS

- **No money.** None of the 3,136 transcripts in the Hindi-English test set contains a rupee, price, or other money word.
- **Speaker IDs exist.** The test archive carries a speaker ID for every utterance, with 30 IDs for 30 recordings.
