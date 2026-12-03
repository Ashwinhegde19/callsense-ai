# Licence and permission findings (checked 2026-12-03)

**Answer: audio from the Fish Audio models is not cleared for training a speech recognition model.** Bulk generation for that purpose stays off. A small pilot to test the service is within what Fish Audio describes for its free endpoint, and is cleared in [licenses.json](licenses.json) with limits.

## What was read

| Source | Finding |
|---|---|
| Fish Audio terms, https://fish.audio/terms (full text) | Without paid services, use is "internal, personal, non-commercial". Section on restrictions forbids using output "to develop models that compete with Fish.Audio". The terms give no grant of ownership or of dataset rights in generated audio, and bar storing content for anything but using the service without written permission. |
| Fish Audio pricing page, docs.fish.audio | `s3-pro-free` is the same model "for testing, prototyping, and development", $0 under fair-use limits. No request-per-day number is published; limits are by concurrency. |
| OpenRouter terms (updated 2026-08-31) | Output ownership "is set forth in the Model Terms" of each model. OpenRouter's provider record points to Fish Audio's terms. So the Fish terms decide. |
| Vercel AI Product Terms (2026-03-17) and the model pages | Output from a third-party provider "is subject to the terms ... of the applicable third party". Each model page says use is subject to Fish Audio's terms. |

Fish Audio sells speech-to-text (Transcribe 1 and 2 Pro). A recogniser trained on its speech is plausibly a "competing model". That clause, and the non-commercial limit, are why `asr_training` is `not_cleared` and `asr_evaluation` is `pending`. A person at the project decides the open points, or asks Fish Audio for written permission.

## Model IDs, price and eligibility

| Gateway | Model | Catalogue price | Account needed |
|---|---|---|---|
| OpenRouter | `fish-audio/s3-pro:free`, `fish-audio/transcribe-2-pro:free` | 0 in `/models/{id}/endpoints` | An OpenRouter API key. Free models are rate-limited per minute and per day by credits purchased; the real numbers are read from `GET /api/v1/key` at run time. |
| Vercel AI Gateway | `fish-audio/s3-pro-free`, `fish-audio/transcribe-2-pro` | 0 in `/v1/models` | A team with a **credit card on file**. A canary request on 2026-12-03 returned HTTP 403 `customer_verification_required`: "To use free AI Gateway credit, add a credit card". |

The Vercel transcription model has no `-free` name, so Vercel could start billing it without a name change. The pipeline therefore re-reads the price before every run and every 25 requests, and compares the spend counter before and after each run.

## Voices

Fish Audio publishes no voice list for these endpoints. The five voices in [voices.json](voices.json) are the ones Vercel's own playground lists for `s3-pro-free`. Their genders come from the names and are unconfirmed until someone listens. No voice-library entry was checked for a licence that covers dataset use.

## Licensed alternatives for training data

These declare permissive licences on Hugging Face (checked 2026-12-03). The model cards' own use restrictions were not read.

| Model | Declared licence | Project's earlier bake-off (`runs/*_bakeoff`) |
|---|---|---|
| openbmb/VoxCPM2 | Apache-2.0 | 19/20 and 17/20 clips pass both recognisers (two voices) |
| ResembleAI/chatterbox | MIT | 17/20 and 17/20 |
| ai4bharat/indic-parler-tts | Apache-2.0 | run exists, not summarised here |
| kenpath/svara-tts-v1, maya-research/Veena | Apache-2.0 | not tried |

They need a GPU. This machine has none, and the bake-off ran on Modal, which is paid compute. Choosing one is a project decision.
