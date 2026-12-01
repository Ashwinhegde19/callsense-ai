# Development dataset: real speech from MUCS

This document records the real speech clips prepared for development, and which of them a person has checked. The manifest format and status values are defined in [evaluation_protocol.md](evaluation_protocol.md).

**Status on 2026-11-30:** 16 clips prepared. 8 are verified by one listener. 8 are machine-checked: one model agreed with the MUCS transcript, and no person has listened. The first benchmark on them is in [results_real_speech_benchmark1.md](results_real_speech_benchmark1.md).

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

## Clips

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

## Human verification

One listener, the project owner, on 2026-11-30.

| Clips | What was heard | Result |
| --- | --- | --- |
| `0002`, `0003`, `0004` (source times) | The first did not match. The second began with the previous sentence. The third had extra speech before the sentence. | `rejected` |
| `0005`, `0006`, `0007` (re-cut) | All three matched their reference transcripts from first word to last. | `verified` |
| `0010`, `0011`, `0015`, `0016`, `0018` | In each, one word or phrase of the MUCS reference was not what was said. The listener confirmed the wording that Sarvam had written. | Transcript corrected, then `verified` |

The five corrections were: a mistyped first word, "we" written for "view" (twice in one sentence), two plurals that were spoken as singulars, and "not in rgroup" for "not an r group". The local manifest marks these rows "transcript corrected at verification".

No clip has been checked by a second listener, so none is `double_checked` and no result on them would be official.

## How the clip boundaries were set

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
