# Synthetic speech pipeline: OpenRouter pilot, 2026-12-03

**Result: 19 clips made at zero cost. 12 pass machine checks and 7 are quarantined for listening. The pipeline works; daily bulk generation is not ready, because the licence does not clear training use and the free account allows only 50 requests a day.**

No clip has been listened to by a person. Every figure here is machine-checked and preliminary.

## Setup

- Models through OpenRouter: `fish-audio/s3-pro:free` (speech) and `fish-audio/transcribe-2-pro:free` (recognition). Local cross-check: Whisper large-v3 (faster-whisper, CPU int8).
- 20 clips planned (18 single utterances, 2 two-speaker dialogues), 4 voices used (Sarah, Adrian, Selene, Ethan), three paces.
- Licence use: `pilot_test` only. No clip is cleared for training.

## Clips

| | Count |
|---|---|
| Planned | 20 |
| Made and scored | 19 (130.8 s of audio) |
| Passed, machine-checked | 12 (83.4 s) |
| Quarantined | 7 |
| Waiting | 1 dialogue, for the next day's speech quota |
| Variants made | 36 (telephone, noise and compression for each passing clip) |

Quarantine reasons (a clip can have several):

| Reason | Clips | What it was |
|---|---|---|
| Whisper amount mismatch | 4 | Two spelling misses ("सत्रा", "चौनतीस"), one real look-alike error (उनतालीस हज़ार heard as 49,000), one turn of a dialogue missing |
| Fish amount mismatch | 2 | छह हज़ार पैंतीस heard as 6,050 in both of its mentions; साढ़े बारह सौ heard as 1,200 |
| Words not recognised | 2 | A mostly English line ending in Hindi ("slip पर देख लो") recognised as English nonsense by both; one line Fish wrote in Urdu script and Whisper in Latin letters |

The 6,035 dialogue is the one to listen to first. Both recognisers disagreed with the text and Whisper dropped the first turn, which could mean the voice mis-spoke.

## Amount accuracy

36 amount mentions in the 19 scored clips.

| Recogniser | Strict | Lenient |
|---|---|---|
| Fish Transcribe 2 Pro | 33/36 (91.7%) | 33/36 (91.7%) |
| Whisper large-v3, local | 22/36 (61.1%) | 31/36 (86.1%) |

Whisper's strict score is low mostly because it writes some Hindi number words with non-standard spelling; the lenient reading recovers most of them.

## Hindi-English pronunciation

Judged only from the two recognisers, not by listening.

- Hindi numbers, lakh and fraction words (डेढ़ लाख, पौने सत्रह लाख, साढ़े छह हज़ार), and English words inside Hindi sentences (dispute, refund, TDS certificate) were recognised in almost every clip.
- Weak spot: a sentence that is mostly English with a short Hindi tail was read with English-like sounds.
- No `[bracket]` delivery direction was heard read aloud.

## Requests and cost

| | |
|---|---|
| Requests counted | 42 (22 speech, 20 recognition, 0 retries), including one 402 |
| Spend counter (`usage` from `GET /key`) | 0 before and 0 after both runs |
| First key | Refused audio recognition with HTTP 402: OpenRouter wants a key allowed to spend at least $0.50 for audio input. The run halted as designed. |
| Second key (used for the pilot) | Free tier, 50 free-model requests a day, no per-key credit cap |

The owner still has to confirm zero cost on the OpenRouter activity page; the pipeline records this with `review-pilot --dashboard-zero-confirmed`.

## QC fix found by the pilot

Fish Transcribe 2 Pro writes `<|speaker:N|>` tags and writes amounts as digits. Plain CER counted both as errors and quarantined 7 good clips at first. The tags are now removed before scoring. The word check now uses CER without number words, taking the better of the two recognisers, at 0.40. Amounts are still judged only by the amount scorer. `rescore` re-ran the checks with no requests. WER and CER in the reports stay the standard scores.

## Readiness for daily generation

Not ready.

1. **Licence.** Fish Audio's terms allow unpaid use only for internal, non-commercial purposes and bar output used to build competing models. `asr_training` stays `not_cleared`, so `daily` refuses to run.
2. **Volume.** This account's free limit is 50 requests a day, which gives about 20 clips. 1,000 a day needs an account with purchased credits (the first key's account had 1,000) and a key limit of at least $0.50 for audio.
3. **Listening.** The 7 quarantined clips, and a sample of passing ones, need a person to listen before quality thresholds are trusted.
