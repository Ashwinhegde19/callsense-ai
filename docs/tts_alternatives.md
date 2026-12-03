# Licensed text-to-speech alternatives for ASR training data

Checked 2026-12-03 from primary sources: model cards, licence files and terms of service. This is not legal advice. Nothing was downloaded, generated or paid for.

## Answer

- **No model or API found explicitly names ASR training as a permitted use.**
- **The closest are permissive licences with no clause on outputs.** Their audio can be used for any purpose, training included:
  - Indus Pocket TTS (CC BY 4.0)
  - Indic Parler-TTS (Apache-2.0)
  - Kokoro (Apache-2.0)
- **All three run locally without a GPU.** There is no API, no quota and no cost. They reuse the existing pipeline with one new provider class.
- **The best code-mixing comes from Llama-based models:** Indic-Speak, Veena, svara. Using them needs a legal read of the Llama 3.2 licence and a GPU.
- **Every hosted API with a free tier bars training, or is silent.** Sarvam and the government Bhashini are the only ones worth asking for written permission.

**Recommendation:** run a local bake-off of Indus Pocket TTS and Indic Parler-TTS on our own sentences, with Kokoro as a cheap extra. Do it after review, on this CPU, at zero cost. Choose from the results. Ask Bodhan AI (Indic-Speak) and Sarvam in parallel whether ASR training is allowed in writing.

## Comparison

"Outputs clause" means any term about what may be done with generated audio. "Data risk" means a licence problem in the model's training data, which could carry over to outputs.

| Model | Licence | Outputs clause | Data risk | Hindi voices | Code-mixing | Numbers | Size, compute | Verdict for ASR training |
|---|---|---|---|---|---|---|---|---|
| **Indus Pocket TTS** (Indus-Labs) | CC BY 4.0 weights; MIT normaliser | None (Kyutai's no-impersonation, no-fraud terms) | Source of its 90 h training data not stated | **1** (Inaya), no cloning | Yes, Hinglish call-centre speech | **Built-in normaliser for amounts, dates, OTPs**; weak on long digit strings | 110M; **6.3× real time on one CPU thread** (int8, card) | **Yes.** Attribution needed. One voice is the limit. |
| **Indic Parler-TTS** (AI4Bharat) | Apache-2.0, gated (share name and email) | None | Card lists all data as CC BY 4.0, but IIT Madras's IndicTTS licence, which we could not read, may be research-only | **4** (Rohit, Divya, Aman, Rani), chosen by text description | Not claimed | Not claimed (our texts already spell numbers out) | 0.94B; CPU works but slowly (unmeasured) | **Likely.** Clean licence; one data-licence question. |
| **Kokoro-82M** (hexgrad) | Apache-2.0; Hindi phonemes via espeak-ng (GPL-3, code only) | None | Partly synthetic data from closed TTS providers | **4**, each graded C, 10–100 min of data per voice | Weak: Latin-script words read with Hindi rules | Read by espeak-ng | 82M; fast on CPU | **Yes** on licence. Quality is the risk. |
| **Indic-Speak** (Bodhan AI and AI4Bharat) | Indic Open Model License v1.0 (gated) | Bars harmful use; derivatives must keep the licence; written sign-off to host as an API | Contracted, consenting voice artists | **2** (Amit, Kavya), plus the same artists in English | **Yes, a headline feature** | Reads numerals inside Indic text | 3.8B on **Llama-3.2-3B**; needs a GPU | **Likely, pending legal read:** Llama 3.2's licence covers outputs used to train a distributed model. |
| **Veena** (Maya Research) | Apache-2.0 | None | Proprietary artist recordings; base appears to be Llama 3.2 | 4 | Yes, claimed | Not claimed | 3–3.8B; GPU required | **Likely, pending the same Llama read.** |
| **svara-tts-v1** (Kenpath) | Apache-2.0 | Disclose synthetic speech | Llama 3.2 base; IndicTTS data; SPICOR licence unverified | About 2 | "Code-switch aware" | Not claimed | 3.3B; GGUF for CPU | **Unclear.** |
| VoxCPM2 (OpenBMB) | Apache-2.0 | Bars impersonation and fraud | Undisclosed | Voice design or cloning | Not claimed | External normaliser | 2B; 8 GB GPU; well under real time on CPU | **Yes** on licence. Too slow here. |
| Chatterbox Multilingual (Resemble) | MIT | Every output carries the PerTh watermark | Undisclosed | Default voice or cloning; Hindi fine-tune exists | Not claimed | Not claimed | 0.5B; repository archived Aug 2026 | **Likely.** Watermark ends up in training audio. |
| IndicF5 (AI4Bharat) | MIT tag, but no LICENSE file in the repo | Clone only voices you may use | Appears fine-tuned from non-commercial F5 weights | Cloning only | Not claimed | Not claimed | 0.35B | **Unclear.** |
| AI4Bharat Indic-TTS (FastPitch) | MIT code; checkpoints unlicensed | None | IIT Madras IndicTTS only, research licence | 2 | No | No | Small, CPU | **Unclear.** |
| Piper hi_IN (pratham, priyamvada / rohan) | GPL code; per-voice data licence | None | CC BY-NC-SA data / IIT Madras data | 1 each | No | espeak | ~20M, CPU | **No** / unclear |
| MMS-TTS Hindi, XTTS-v2, F5-TTS | CC BY-NC / Coqui CPML / CC BY-NC | XTTS licence bars training commercial models on outputs | | | | | | **No** (non-commercial) |
| Fish Audio S2 Pro (open weights) | Fish Audio Research License | Bars outputs used for "foundational generative" models; commercial use needs a licence | | | | | 5B | **Unclear** |

### Hosted APIs with free tiers

| API | Free tier | Training clause | Verdict |
|---|---|---|---|
| Sarvam Bulbul v3/v4 | ₹100 credits | Bars output used to train any ML model, unless Sarvam permits in writing | **No**, but best API to ask: 37+ Hindi voices and official Hindi-English input |
| Bhashini / ULCA | Free | No API terms found | **Unclear**; ask in writing |
| Gemini TTS | Free within rate limits | Bars models that compete with the services | Unclear, leaning no |
| Google Cloud TTS, Azure, OpenAI | 1M / 0.5M chars a month / none | Bar similar or competing products; all sell speech-to-text | No |
| Amazon Polly, ElevenLabs, Smallest.ai, Murf | Various | Bar output used to train any AI model | No |
| Fish Audio via OpenRouter (current pipeline) | 50–1,000 requests a day | Non-commercial; bars competing models | No (see `research/synthetic_speech/pipeline/LICENSING.md`) |

## Quality evidence we already have

| Model | Our data | Result |
|---|---|---|
| Indus Pocket TTS | Synthetic batch 1, 42 sentences, one voice | Strong ASR results across systems. One clip (C03, साढ़े तीन हज़ार) was confirmed mis-spoken by a listener. |
| VoxCPM2 | Bake-off, 20 sentences × 2 voices | 19/20 and 17/20 clips pass both recognisers. Misses were English number phrases ("one thousand two hundred and forty"). |
| Chatterbox | Same bake-off | 17/20 for both voices. It mis-said पंद्रह सौ once and पौने दो सौ. |
| Indic Parler-TTS | Bake-off attempted on 2026-12-01 | No saved clips; no result. |
| Fish S3 Pro | This week's pilot | 33/36 amounts recognised by Fish, 31/36 by Whisper. |
| Kokoro, Indic-Speak, Veena | None | None |

Published figures, not comparable with each other:
- Indus: UTMOS 4.20, Whisper character match 0.83.
- Indic Parler: Hindi native-speaker score 84.79%.
- Indic-Speak: WER 26.49 and CER 17.86 over all languages; NORESQA MOS 4.46.
- Veena: MOS 4.2, method unstated.

## Compute and limits

This machine: 8 CPU cores, 13 GB RAM, no GPU.

- **Local models have no request quota and no cost.** The 450/450/100 daily request budget does not apply; compute time is the only limit.
- **Indus Pocket TTS:** at the card's 0.29 core-seconds per second of audio, a full day's plan (about 300 clips, roughly 40 minutes of speech) needs about 12 core-minutes.
- **Indic Parler-TTS and Kokoro on this CPU:** not measured. Parler should be the slow one. Measuring both is the first step of the bake-off.
- **The checking step costs more than synthesis.** Whisper large-v3 on this CPU took several minutes for 19 clips. A full day of checking is a few hours; use int8 small models or batch overnight.
- **3–4B Llama-based models (Indic-Speak, Veena, svara):** impractical on this CPU. They need a GPU. Free notebook GPUs exist, but their quotas and terms were not checked. Modal is paid.

## How each plugs into the existing pipeline

The pipeline already separates text planning, budget, the provider client, audio conversion, scoring, variants and the manifest. A local model needs:

1. **A `LocalTTS` provider class** with the same `speech(text, voice, ...)` call. It runs the model in-process and returns WAV bytes. `check_free` and `account` become fixed answers (free, spend 0), and the budget gets a "local" quota with no per-minute limit.
2. **Per-model entries in `licenses.json`** (licence, attribution text, uses) and **in `voices.json`** (voice ids with a split each, so no voice crosses splits). Indus has one voice, so it has to sit in a single split, or be mixed with Parler voices.
3. **Per-model delivery mapping in `planning.compose`.** Fish reads `[brackets]` and `<slow>`/`<fast>`. Parler takes a text description ("Divya speaks quickly in a call-centre tone"). Indus takes plain text. Kokoro has a `speed` argument. The rest stays the same.
4. **A second local recogniser** in place of Fish Transcribe for the machine check: two developers, both local, no terms on outputs. Candidates are Qwen3-ASR 0.6B (already used in this project) and AI4Bharat IndicConformer; confirm both licences before use. The base Qwen model must be used, not our fine-tune, which saw synthetic clips.
5. **Unchanged:** planning, the gate-1 amount check, 16 kHz conversion, QC, quarantine, variants, manifest, leakage checks and the daily report. Credentials and request limits no longer apply.

## Decisions needed

1. **Approve the local bake-off.** Indus Pocket TTS, Indic Parler-TTS and Kokoro, 20 of our planned sentences each, on this CPU, with no spending. It would measure speed, amount accuracy with Whisper, and quarantine rate, and leave clips for a person to listen to.
2. **Llama-based models.** Whether to get a legal read of the Llama 3.2 licence for Indic-Speak and Veena, whose code-mixing is the best on offer.
3. **Written permission.** Whether to email Sarvam, Bhashini and Bodhan AI asking whether synthetic audio may be used to train an ASR model.
4. **The Fish pilot clips.** Keep them as internal test material only (their current status), or delete them.
