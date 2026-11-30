# Audio robustness: monetary amounts in Hindi-English ASR under degraded audio

Research question: how much do telephony, noise, clipping, compression and packet loss reduce
Whisper's word accuracy and its accuracy on spoken rupee amounts?

## Files

| File | Role |
| --- | --- |
| `build_sources.py` | Builds `sources.json` from local, already-collected clips (synthetic batch 1, MUCS SLR104 test). Reads data from the main checkout (`CALLSENSE_DATA_ROOT` overrides). |
| `degrade.py` | 49 deterministic degradations (seeded by condition seed + CRC32 of clip id). |
| `modal_app.py` | Modal app: degrade on CPU, transcribe on A10G with HF Transformers Whisper (fp16, batch 1). |
| `score.py` | WER/CER, amount accuracy (reuses `scripts/amount_scoring.py` unchanged), latency, RTF. |
| `make_report.py` | Markdown tables from scored runs. |
| `runs/<run_id>/` | `config.json`, `audio_index.json` (sha256 of every degraded file), `predictions/*.jsonl` (raw outputs incl. token ids), `*.meta.json`, `execution.log`, scores. |

## Reproduce

```bash
python3 build_sources.py
MODAL_PROFILE=myredmi4ktv modal run modal_app.py --stage smoke
MODAL_PROFILE=myredmi4ktv modal run modal_app.py --stage full --decoding greedy
MODAL_PROFILE=myredmi4ktv modal run modal_app.py --stage seed0 --shard-size 2 --decoding beam5
python3 score.py runs/<run_id>
python3 make_report.py RESULTS.md runs/<run_id> [...]
```

Degraded audio and raw predictions are also kept on the Modal volume `callsense-robustness`
(`audio/<condition>/`, `runs/<run_id>/predictions/`).

## Data and references (no labels were created for this study)

- **Synthetic batch 1** (42 TTS sentences, one voice, 52 intended amounts). Amount reference: the
  amounts each sentence was written to contain. C03 is excluded (rejected by a listener).
  40 clean clips are `machine_checked`, none human-verified, so every amount result is preliminary.
  WER reference: the TTS input after its own number expansion, so digit outputs count as word errors;
  `wer_nonnum` removes number tokens on both sides.
- **MUCS SLR104 test** (16 local clips, no amounts). WER only. 3 clips have listener-checked
  transcripts; 13 use source transcripts, which the MUCS paper and this project found to be misaligned in places.
- Reserved datasets (CoSHE-Eval, Vaani, IndicVoices) were not touched.

## Conditions

clean; telephony (300–3400 Hz, 8 kHz, G.711 µ-law or GSM 06.10); white/pink noise at 20/10/5/0 dB SNR
(whole-clip RMS, 3 seeds); hard clipping at 30/10/5 % of peak with gain restored; MP3 64/32/16/8 kbps;
Opus 24/12/6 kbps (voip); packet loss 5/10/20/30 % of 20 ms frames, zero-filled (3 seeds);
and the batch 1 `phone_noise` files for continuity. AMR-NB was dropped (encoder not in the ffmpeg build).

## Decoding

`greedy` (primary, all conditions); `beam5` (deterministic conditions and seed 0 only).
`beam5_fallback` (beam 5 + temperature fallback, HF thresholds) was smoke-tested only and not used:
it fell back to sampling on most clips, about 7 s per clip for large-v3, with noisier output.
Language: `auto` (no hint) and `hi` (forced Hindi).

## Latency and RTF

Per clip, batch 1, feature extraction + generate + decode, CUDA-synchronised, after 2 warm-up runs,
on one NVIDIA A10 (Modal A10G). RTF = latency / audio duration. Clips are 3–8 s, so RTF includes
fixed per-call overhead and is higher than for long-form audio.
