# Daily synthetic speech pipeline

Status 2026-12-03: **built and tested; pilot not run; daily generation off.** Both gateways were blocked before the first clip (see [Pilot status](#pilot-status)), and audio from the Fish Audio models is not cleared for training (see [Licensing](#licensing)).

Code is in `research/synthetic_speech/pipeline/`; the text generator it uses is `research/synthetic_speech/gen/` (55 templates, 9 new in `templates/focus_e.py`). Audio, the progress database and manifests live under `data/synthetic-fish-s3-pro/`, which Git ignores. Keys are read from the environment and never stored.

## Run it

From the repository root, with the project's `.venv` (it has numpy, faster-whisper and ffmpeg access):

```bash
.venv/bin/python research/synthetic_speech/run_pipeline.py check --provider all
```

| Command | What it does |
|---|---|
| `check` | Licence status, key present, catalogue price, account spend. No inference requests. |
| `pilot --provider P` | Plans and runs up to 20 clips in total, then writes the report and manifest. |
| `review-pilot` | A person records the pilot review and that the provider's dashboard shows zero cost. |
| `enable-daily` | Allows `daily` for one provider. Refuses while the licence for the intended use is not cleared. Installs nothing. |
| `daily` | The daily run. Refuses unless enabled. |
| `resume` | Finishes unfinished clips without planning new ones. |
| `status`, `report`, `manifest`, `variants`, `requeue-failed`, `clear-halt` | Counters; summary; manifest rebuild; missing variants; retry failed clips; clear a halt after a person has looked. |

`--provider` takes `openrouter` (the default; `all` means every enabled provider). Vercel is disabled: its free credit needs a credit card on the team, and the project owner dropped it on 2026-12-03. Its client and tests are kept, and `vercel` is refused until `enabled` is set again in `config.py`. Optional schedule examples (cron and systemd) are in `research/synthetic_speech/pipeline/schedule/`. Nothing is installed.

## Providers and budget

| | OpenRouter | Vercel AI Gateway |
|---|---|---|
| Key variable | `OPENROUTER_API_KEY` | `AI_GATEWAY_API_KEY` |
| Speech model | `fish-audio/s3-pro:free` | `fish-audio/s3-pro-free` |
| Recognition model | `fish-audio/transcribe-2-pro:free` | `fish-audio/transcribe-2-pro` |
| Spend counter | `usage` from `GET /key` | `total_used` from `GET /v1/credits` |

Each provider has its own counters in the database, per UTC day: 450 speech, 450 recognition, 100 reserve, 1,000 in all. The budget shrinks to the account's real daily limit when the provider reports one (OpenRouter does). A first attempt is charged to its pool and a retry to the reserve. A request is written to the database before it is sent, so failed, timed-out and interrupted attempts count. At most 15 requests a minute are sent (limit 19, required below 20), also as a 4-second minimum gap.

Never paid: the model names come from `config.py`, not from options. Before every run, and every 25 requests, the catalogue price is read and a non-zero price stops the run. HTTP 401, 402 or 403 stops it and writes a halt that blocks every later run until `clear-halt`. After each run the spend counter is compared with its value before; any rise blocks the provider until a person clears it. There is no fallback model.

A dialogue costs one speech request per turn, so a full day gives about 300 clips (about 55 of them dialogues), and a 50-request account gives about 13 to 20 clips.

## What is generated

Texts come from the generator, planned without any request. A text is dropped before audio when the project's amount scorer cannot read its own amounts back (gate 1). Covered: lakh, crore, decimals, fractions (डेढ़, ढाई, सवा, साढ़े, पौने), look-alike pairs (25/50, 15/50, 39/49, 17/70 and more) said, misheard and corrected, bank transactions, invoices with GST and TDS, refunds with negation, addresses and fictional identifiers, fillers, repeats and self-corrections, one-turn utterances and two-speaker windows of a conversation. Names and numbers are made up; digit strings are random, not real accounts.

Five voices (Sarah, Adrian, Polo, Selene, Ethan), two delivery directions per role in `[brackets]`, and three paces (`<slow>`, normal, `<fast>`). Gender per voice is from its name, unconfirmed.

## Quality control

Per clip: the intended transcript is scored against the Fish recogniser and a local Whisper large-v3 with the project scorers unchanged (WER and CER raw and normalized, amounts strict and lenient). A clip is **quarantined** for an amount mismatch from either recogniser, high CER, a length or speech-rate outlier, silence, clipping, or a delivery direction read aloud. Its audio is kept; it gets no variants.

`machine_checked` follows the protocol: two recognisers from different developers each recover every amount, and nothing else failed. Otherwise `unverified`. The code cannot write `verified`, `double_checked` or `rejected`; a test checks it. Results on these clips are preliminary and favour the recognisers used.

Original audio is saved as received, never edited. A 16 kHz mono PCM WAV copy is made with ffmpeg (dialogues joined with 180 to 420 ms pauses). For each passing clip, three variants (telephone, noise, compression) are made by `research/audio_robustness/degrade.py`, unchanged.

## Storage and splits

`manifest.csv` and `manifest.jsonl` have the protocol's 14 columns first, then transcript pair, expected amounts, voices, settings, models, metrics, status, licence, split, date. Variants are rows too. The pipeline never writes `manifests/dev_eval.csv` or `manifests/final_test_locked.csv`; adding rows is a manual decision. Source slug `synthetic-fish-s3-pro` is added to the protocol.

The split is fixed by template id. A template, its conversations, every voice (each belongs to one split) and all variants stay together; the manifest build raises if any group or voice appears in two splits. "test" is a held-out synthetic split, not the final test, and none of this data enters the reserved sources.

## Licensing

Details and sources: `research/synthetic_speech/pipeline/LICENSING.md`. In short:

- Fish Audio's terms limit unpaid use to internal, non-commercial use, bar using output to build models that compete with it, and grant no dataset rights. Both gateways defer to those terms.
- `pilot_test` is cleared, with limits. `asr_evaluation` is pending. `asr_training` is **not cleared**, so `daily` and `enable-daily` refuse.
- Permissively licensed alternatives exist (VoxCPM2 and Indic Parler-TTS, Apache-2.0; Chatterbox, MIT) but need a GPU, and a choice.

## Pilot status

Not run.

- OpenRouter: `OPENROUTER_API_KEY` is not set. The catalogue shows both models free.
- Vercel: the catalogue shows both models free, but the one canary request (2026-12-02 23:53 UTC) got HTTP 403 `customer_verification_required`: the free credit needs a credit card on the team. None was added. The credits endpoint reported `total_used` 0 and `balance` -0.015.

To run the pilot: set `OPENROUTER_API_KEY` (or complete Vercel's card step yourself), run `check`, then `pilot --provider openrouter`, read the report, confirm zero cost on the dashboard, and `review-pilot`.

## Tests

```bash
.venv/bin/python -m unittest tests.test_synth_pipeline -v
```

47 tests, no network: request shapes for both gateways, error handling and key redaction, budget pools and rate, resume without a repeated request, halt on 402, price changes, cost alerts, quarantine rules, leakage checks, protected manifests untouched, and the daily-run guards.
