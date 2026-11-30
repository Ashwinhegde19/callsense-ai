# First results: synthetic batch 1 (preliminary)

**Status: preliminary, synthetic speech only. One sentence (C03) has been checked by a person and found invalid. No other clip is human-verified.**

This document records the first measurements made for the research problem in [problem.md](problem.md). They were produced on 2026-11-23 and 2026-11-24.

The scores were recalculated on 2026-11-24 from the saved transcripts, after the scorer learned to read Hindi written in Latin letters. No model was run again. Only the Nemotron row changed.

**Read this first.** These results are preliminary. Every clip is synthetic speech from one text-to-speech voice. A person has listened to one sentence only, C03, and found it mis-spoken; see [Human check of clip C03](#human-check-of-clip-c03). The results say how some models handle clear, generated speech containing rupee amounts. They do not test the project's hypothesis, which is about natural two-speaker conversations.

## What was tested

**Sentences.** The 42 sentences in `synthetic/amount_cases.csv`, containing 52 intended amounts across eight categories: standard amounts, look-alike amounts, Hindi compound forms, English forms, large amounts, corrections, several amounts in one sentence, and amounts next to other numbers.

**Speech.** Each sentence was spoken once by the Indus-Labs `indus-pocket-tts` model (compressed weights, voice "Inaya") with a fixed random seed. Each clip exists in two audio conditions:

- `clean`: 16 kHz mono.
- `phone_noise`: the same clip limited to 300 to 3,400 Hz, resampled through 8 kHz, with pink noise added.

**Models.** No model was given the reference text, a prompt containing the answer, or a language hint.

| Model | How it was run | Settings |
| --- | --- | --- |
| Sarvam Saaras v4 | Sarvam API | Language detection on. Two output modes: "transcribe", which writes numbers as digits, and "verbatim", which writes them as spoken. |
| Whisper large-v3 | Groq API | Temperature 0. |
| Whisper small | Locally with faster-whisper 1.2.1, CPU, 8-bit weights | Default decoding with temperature fallback. |
| NVIDIA Nemotron 3 Nano Omni 30B | NVIDIA API | Prompt "Transcribe this audio.", reasoning off. NVIDIA documents this model as English only. |

**Scoring.** `scripts/amount_scoring.py`, with the strict and lenient scores defined in [evaluation_protocol.md](evaluation_protocol.md). All 52 intended amounts are read correctly by the scorer from the exact words given to the speech model.

## Results

Every number in this section is preliminary: synthetic speech, scored against the amounts each sentence was written to contain. These are the results as first reported, with clip C03 included. C03 has since been found invalid, and the scores without it are under [Adjusted scores, excluding clip C03](#adjusted-scores-excluding-clip-c03).

Exact amount match, out of 52 intended amounts per condition.

| Model | Clean, strict | Clean, lenient | Phone and noise, strict | Phone and noise, lenient |
| --- | --- | --- | --- | --- |
| Sarvam Saaras v4, digits mode | 51 (98%) | 51 (98%) | 50 (96%) | 50 (96%) |
| Sarvam Saaras v4, as-spoken mode | 50 (96%) | 50 (96%) | 50 (96%) | 50 (96%) |
| Whisper large-v3 | 44 (85%) | 50 (96%) | 40 (77%) | 49 (94%) |
| Whisper small | 16 (31%) | 25 (48%) | 17 (33%) | 23 (44%) |
| Nemotron 3 Nano Omni | 22 (42%) | 23 (44%) | Not run | Not run |

Clean audio by category, shown as strict / lenient matches out of the category total:

| Category | Amounts | Saaras v4, digits | Saaras v4, as spoken | Whisper large-v3 | Whisper small |
| --- | --- | --- | --- | --- | --- |
| Standard amounts | 5 | 5 / 5 | 5 / 5 | 4 / 5 | 2 / 3 |
| Look-alike amounts | 8 | 8 / 8 | 8 / 8 | 7 / 8 | 2 / 4 |
| Hindi compound forms | 6 | 5 / 5 | 5 / 5 | 4 / 5 | 1 / 2 |
| English forms | 5 | 5 / 5 | 4 / 4 | 4 / 4 | 2 / 2 |
| Large amounts | 5 | 5 / 5 | 5 / 5 | 5 / 5 | 0 / 2 |
| Corrections | 8 | 8 / 8 | 8 / 8 | 8 / 8 | 5 / 6 |
| Several amounts in one sentence | 10 | 10 / 10 | 10 / 10 | 7 / 10 | 2 / 4 |
| Amount next to other numbers | 5 | 5 / 5 | 5 / 5 | 5 / 5 | 2 / 2 |

## What the misses were

- **Clip C03 ("साढ़े तीन हज़ार", 3,500).** Every model wrote a form of "टाडे तीन हज़ार" and so read 3,000. Four models agreeing on the same wrong sound suggested the synthetic voice mis-spoke the sentence. A person has now confirmed this; see the next section. It is a miss for every model in the tables above.
- **Clip D04 ("ninety nine").** Both Whisper models wrote "Menti 9". Sarvam and Nemotron wrote it correctly, so the recording appears sound and this is a recognition error.
- **Clip D02 ("thirty six fifty").** Sarvam's as-spoken mode wrote "टर्डी सिक्स फिफ्टी" on clean audio. Its digits mode wrote 3,650.
- **Whisper large-v3 spelling.** Six of its strict misses on clean audio are number words spelled non-standardly, such as "सो" for "सौ" and "साथ" for "सात". The lenient score accepts them.
- **Whisper small.** Most number words are misspelled, run together, or partly dropped. The lenient score recovers 9 of its 36 strict misses on clean audio. Many of the rest have a word missing, for example "एक हजार सो पतास" for 1,450.
- **Nemotron 3 Nano Omni.** It wrote Hindi in Latin letters for all 42 clips, for example "bara hazar panch so rupe" for 12,500. Before the scorer read Latin-script Hindi its score was 9 of 52; it is now 22 strict and 23 lenient. Most of its remaining misses are number words with a changed or missing sound, such as "patas" for pachas (50) and "ni nanve" for ninyanve (99), which neither reading repairs. In clip A03 it wrote "saade saath so" where 750 was intended; the scorer reads "saath" as 60, so this counts as a miss although a person would probably accept it.

## Human check of clip C03

On 2026-11-30 the project owner listened to all three C03 files: the speech model's original 24 kHz output, the `clean` clip, and the `phone_noise` clip.

- **Heard:** "tol taarde teen hazaar" in all three.
- **Intended:** "total saadhe teen hazaar" (3,500). The word that makes the amount 3,500 is not spoken.
- **Decision:** C03 is invalid for evaluation against its intended transcript. Both manifest rows are marked `rejected`.

The three files are one recording. The speech model was run once for this sentence (seed 20261138). The `clean` clip is that output resampled to 16 kHz, and the `phone_noise` clip is the `clean` clip with the telephone band and noise applied. Their waveforms confirm it: the original, resampled again, matches the `clean` clip with a correlation of 0.99999.

One further run supports the listener. Sarvam Saaras v4, given the original 24 kHz file, wrote "टोल टार्डे तीन हज़ार" and 3,000.

The audio was not regenerated or edited, and the first results above are kept as reported.

## Adjusted scores, excluding clip C03

These are still preliminary. They are the same saved scores with C03 left out, so each total is out of 51 amounts. No model was run again.

| Model | Clean, strict | Clean, lenient | Phone and noise, strict | Phone and noise, lenient |
| --- | --- | --- | --- | --- |
| Sarvam Saaras v4, digits mode | 51 (100%) | 51 (100%) | 50 (98%) | 50 (98%) |
| Sarvam Saaras v4, as-spoken mode | 50 (98%) | 50 (98%) | 50 (98%) | 50 (98%) |
| Whisper large-v3 | 44 (86%) | 50 (98%) | 40 (78%) | 49 (96%) |
| Whisper small | 16 (31%) | 25 (49%) | 17 (33%) | 23 (45%) |
| Nemotron 3 Nano Omni | 22 (43%) | 23 (45%) | Not run | Not run |

No model's matched count changed, because C03 was a miss for all of them. Only the totals fell from 52 to 51. In the category table, "Hindi compound forms" becomes 5 amounts: Saaras v4 5 / 5 in both modes, Whisper large-v3 4 / 5, Whisper small 1 / 2.

## Machine check

Following the rule in [evaluation_protocol.md](evaluation_protocol.md), a clean clip was marked `machine_checked` when both Whisper large-v3 and Sarvam Saaras v4 (digits mode) recovered every intended amount under the lenient reading.

- 40 of the 42 clean clips passed.
- C03 failed for both models and D04 failed for Whisper large-v3. D04 stays `unverified`. C03 was later marked `rejected` after the human check.
- The `phone_noise` clips were not marked.

`machine_checked` is not human verification. No row is `verified` or `double_checked`, so under the protocol none of these results is official.

## What can and cannot be concluded

**Supported by these results, for this synthetic batch only**

- On clear synthetic speech, the two large models transcribed almost every amount, including look-alike amounts, corrections, and sentences with several amounts.
- The small Whisper model did not: fewer than half of the amounts were readable even leniently.
- How a model writes numbers matters. Writing digits or correctly spelled words scores well; near-miss spellings cost Whisper large-v3 eleven points between its lenient and strict scores on clean audio.
- The telephone-band and noise treatment used here made little difference to the large models.

**Not supported**

- Nothing here says how any model performs on real two-speaker conversations. The hypothesis in [problem.md](problem.md) remains untested.
- The speech model's authors used Whisper large-v3 to check its output, so this audio is likely to suit that model.
- There is one take per sentence and 52 amounts in total. Categories hold five to ten amounts, so one clip changes a category by 10 to 20 points.
- The machine check favours the two models that performed it, because clips they misheard are the ones left unmarked.
- Only one sentence has been checked by a person. Other clips may be mis-spoken in ways the models did not reveal.
- The noise treatment was mild and was not calibrated to a measured signal-to-noise ratio.

## Known gaps in the scorer

- Hindi written in Latin letters is read from a fixed list of spellings. It cannot tell "saath" meaning 7 from "saath" meaning 60, and it reads "do" after an amount as "give" unless a rupee word follows.
- Digit shorthand such as "36-50" for 3,650 or "12-100" for 1,200 is read as two numbers.
- The lenient reading sometimes turns ordinary words into numbers. These never count as matches but add noise.

## Reproducing

Tracked in this repository: the sentences (`synthetic/amount_cases.csv`), the scorer and its tests, and the protocol.

Not tracked: the generated audio, the raw transcripts, the per-clip scores, and the scripts that generated speech and called each model. They exist only in the local `data/` and `outputs/` folders. Reproducing these numbers from a fresh clone would need those scripts to be added to the repository, and the speech model, API accounts, and seeds described above.
