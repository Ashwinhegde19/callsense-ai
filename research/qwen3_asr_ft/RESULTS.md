# Model selection and Qwen3-ASR degradation-aware fine-tuning (2026-11-30)

**Status: model selection complete; fine-tuning trained but NOT evaluated.** No claim is made that
fine-tuning helped or hurt: the fine-tuned checkpoints were never scored before the credit cutoff.

## 1. Model selection (measured)

Eval set and scorer: the `research/audio_robustness` clips (41 synthetic TTS sentences with 51 intended
amounts, preliminary and not human-verified; 16 MUCS clips, mostly unverified references) and
`research/audio_robustness/score.py` unchanged. 9 conditions, 522 clips per model, batch 1, one H100 each.
Language forced to Hindi (Tara: its Hindi mixed-code mode). Full tables: `runs/model_selection/metrics_by_condition.csv`.

| Model (Hugging Face ID, licence) | Clean strict amount | Telephony GSM | White noise 5 dB | Pink noise 0 dB | MP3 8 kbps | Loss 20% | CER syn. clean | WER MUCS clean | Latency / RTF clean |
|---|---|---|---|---|---|---|---|---|---|
| Tara (`Trelis/tara`, Apache-2.0) | **100.0** | **100.0** | **88.2** | **88.2** | **94.1** | **100.0** | **4.8** | **25.0** | 0.47 s / 0.11 |
| Nemotron 3.5 ASR (`nvidia/nemotron-3.5-asr-streaming-0.6b`, OpenMDW-1.1) | 94.1 | 94.1 | 66.7 | 52.9 | 86.3 | 90.2 | 28.4 | 50.0 | **0.13 s / 0.03** |
| Rumble-2-Flash (`Reson8/Rumble-2-Flash`, Apache-2.0) | 88.2 | 84.3 | 82.4 | 70.6 | 78.4 | 82.4 | 60.7 | 41.4 | 0.58 s / 0.14 |
| Qwen3-ASR 1.7B (`Qwen/Qwen3-ASR-1.7B`) | 84.3 | 80.4 | 68.6 | 64.7 | 76.5 | 84.3 | 38.9 | 48.1 | 0.94 s / 0.22 |
| Qwen3-ASR 0.6B (`Qwen/Qwen3-ASR-0.6B`) | 62.7 | 56.9 | 43.1 | 51.0 | 49.0 | 58.8 | 28.0 | 44.7 | 0.77 s / 0.18 |

**Winner on measured accuracy: Tara**, in every condition. Nemotron is about 3.5x faster but drops
sharply under heavy noise. Caveats: Tara's training data is not fully known; it may be closer to this
synthetic TTS audio than the others. Synthetic CER depends on how each model writes numbers.

Fine-tuning feasibility decided what was trained: Tara and Rumble-2-Flash publish no fine-tuning code,
and Nemotron needs NeMo from git main. Qwen3-ASR has an official SFT script, so it was the one fine-tuned
in the time available. Fine-tuning the measured winner (Tara) is the obvious next experiment.

## 2. Fine-tuning (trained, not evaluated)

- Training data: Google FLEURS `hi_in` train split, revision `70bb2e84b976b7e960aa89f1c648e09c59f894dd`,
  CC BY 4.0, 2,120 utterances of read Hindi. No overlap with eval clips or reserved datasets.
  Provenance: `runs/*/dataset_provenance.json`.
- Matched variants: identical utterances, order, steps and hyperparameters; only the audio differs.
  Degraded variant: 527 clean, 417 noise (0-20 dB), 375 telephony (G.711/GSM), 369 compression (MP3/Opus),
  432 packet loss (5-30%). **Clipping was not included.** Seeds 10000+ (disjoint from eval seeds).
- Script: official `finetuning/qwen3_asr_sft.py` at commit 7c6daf7, unmodified (`vendor/`); full fine-tuning,
  BF16, SDPA attention (flash-attn not installed), batch 16 x grad-acc 2, lr 2e-5, checkpoints every 20 steps
  to the Modal volume `callsense-qwen-ft`. The script requires an eval file; the same 32 clean *training*
  utterances were used for all runs, so the eval loss below is a sanity check, not held-out.

| Run | GPU | Result | Steps | Train loss first -> last | Eval loss (32 train utts) | Train time |
|---|---|---|---|---|---|---|
| 0.6B clean, 1 epoch | H100 | completed | 67/67 | 16.69 -> 5.44 | 3.38 -> 2.68 | 215 s |
| 0.6B degraded, 1 epoch | H100 | completed | 67/67 | 16.85 -> 5.52 | 3.39 -> 2.71 | 196 s |
| 0.6B clean, 3 epochs | H200 | completed | 201/201 | 18.34 -> 0.36 | 3.42 -> 0.19 | 581 s |
| 0.6B degraded, 3 epochs | H200 | completed | 201/201 | 18.49 -> 0.36 | 3.47 -> 0.18 | 452 s |
| 1.7B clean / degraded, 1 epoch | H100 | **failed: CUDA out of memory** at batch 16 | - | - | - | - |
| 1.7B clean / degraded, 3 epochs | H200 | **failed: GPU granted ~23:44, stopped at the 23:45 training deadline** | - | - | - | - |
| First attempt, all 4 | H100 | **failed: official script needs an eval file** | - | - | - | - |

Per-run logs, `trainer_state` loss history and `nvidia-smi` utilisation (5 s samples) are in
`runs/<run>/train/<model_variant>/`.

**Evaluation of fine-tuned checkpoints did not complete.** In-container evaluation failed because the saved
checkpoints lack the processor/feature-extractor files. A follow-up job that copies those files from the base
model was launched at 23:47 but did not return before the 23:53 spending cutoff. The checkpoints
(`checkpoint-67`, `checkpoint-201`) are preserved on the volume and can be evaluated with
`modal run ft_app.py::evalonly --ckpts ...`.

Open question for the next session: a starting training loss of about 17 is high for an already trained
model and should be checked (label masking or prompt format) before trusting these checkpoints.

## 3. Spend

Modal billing summary, ephemeral apps: $150.72 before this phase, $160.05 after (about $9.3; billing lags
slightly). All apps were stopped by 23:54 IST and nothing ran after midnight. The 23:53 automatic stop
command failed (it needed `--yes`), but the local timeouts had already ended the runs; the leftover app had
0 containers and was stopped manually.
