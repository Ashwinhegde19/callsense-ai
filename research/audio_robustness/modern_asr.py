"""Screen modern ASR checkpoints on the existing development audio in Modal.

No training, new labels, or final-test access. Run smoke before screen.
See MODERN_MODELS.md for commands and interpretation.
"""
import hashlib
import json
import time
import wave
from datetime import datetime, timezone
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
MODELS = {
    "qwen-0.6b": "Qwen/Qwen3-ASR-0.6B-hf",
    "qwen-1.7b": "Qwen/Qwen3-ASR-1.7B-hf",
    "rumble-2-flash": "Reson8/Rumble-2-Flash",
    "tara": "Trelis/tara",
}
SCREEN = (
    "clean", "telephony_g711u", "telephony_gsm",
    "noise_white_snr0_s0", "noise_pink_snr0_s0",
    "mp3_8k", "loss_30pct_s0",
)
SMOKE = ("clean", "telephony_g711u", "noise_white_snr0_s0")
MAX_NEW_TOKENS = 220
GPU = "A10G"
app = modal.App("callsense-modern-asr-screen")
audio_vol = modal.Volume.from_name("callsense-robustness", create_if_missing=False)
hf_vol = modal.Volume.from_name("callsense-hf-cache", create_if_missing=True)
mounts = {"/vol": audio_vol, "/hf": hf_vol}

modern_image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("ffmpeg")
    .pip_install("torch", "transformers>=5.13.0,<6", "accelerate",
                 "numpy", "soundfile", "librosa", "soxr")
    .env({"HF_HOME": "/hf"})
)
tara_image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install("torch==2.5.1", "transformers==4.47.1",
                 "numpy==1.26.4", "huggingface_hub==0.26.5")
    .env({"HF_HOME": "/hf"})
)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_audio(path):
    import numpy as np
    with wave.open(str(path), "rb") as f:
        if (f.getnchannels(), f.getsampwidth(), f.getframerate()) != (1, 2, 16000):
            raise ValueError(f"Expected mono PCM16 16 kHz: {path}")
        return np.frombuffer(f.readframes(f.getnframes()), dtype="<i2").astype(np.float32) / 32768.0


def load_jobs(reference_run, stage):
    """Use the previous run's exact hashes and clip IDs, never held-out data."""
    cfg = json.loads((reference_run / "config.json").read_text())
    source_path = HERE / "sources.json"
    if sha(source_path) != cfg["sources_json_sha256"]:
        raise ValueError("sources.json differs from the reference run; restore the original manifest")
    sources = {r["clip_id"]: r for r in json.loads(source_path.read_text())["sources"]}
    clips = set(cfg["clips"])
    if not clips <= sources.keys():
        raise ValueError("Reference clips missing from sources.json")
    if stage == "smoke":
        syn = sorted(c for c in clips if c.startswith("syn-"))[:4]
        real = sorted(c for c in clips if c.startswith("mucs-"))[:2]
        clips = set(syn + real)
    conditions = SMOKE if stage == "smoke" else SCREEN
    index = json.loads((reference_run / "audio_index.json").read_text())
    jobs = []
    for row in index:
        cid = row["clip_id"]
        if cid in clips and row["condition"] in conditions:
            if sources[cid]["verification_status"] == "rejected":
                raise ValueError(f"Rejected clip included: {cid}")
            jobs.append({**row, "duration_seconds": sources[cid]["duration_seconds"]})
    pairs = [(j["clip_id"], j["condition"]) for j in jobs]
    if not clips or set(pairs) != {(c, d) for c in clips for d in conditions} or len(pairs) != len(set(pairs)):
        raise ValueError("Reference run does not have exactly one audio file for every selected clip/condition")
    return sorted(jobs, key=lambda j: (j["condition"], j["clip_id"]))


def run_model(run_id, key, jobs):
    import torch
    import transformers
    from transformers import AutoProcessor, AutoModelForMultimodalLM
    audio_vol.reload()
    started = time.perf_counter()
    repo = MODELS[key]
    is_tara = key == "tara"
    if is_tara:
        from transformers import WhisperProcessor, WhisperForConditionalGeneration
        processor = WhisperProcessor.from_pretrained(repo)
        model = WhisperForConditionalGeneration.from_pretrained(
            repo, torch_dtype=torch.float16).to("cuda").eval()
        tk = processor.tokenizer
        prefix = [tk.convert_tokens_to_ids(t) for t in
                  ("<|hi|>", "<|mixedcode|>", "<|transcribe|>", "<|notimestamps|>")]
        if len(set(prefix)) != len(prefix) or any(t == tk.unk_token_id for t in prefix):
            raise ValueError("Tara mixed-code tokens missing")
        modes = ("mixed",)
    else:
        processor = AutoProcessor.from_pretrained(repo)
        model = AutoModelForMultimodalLM.from_pretrained(
            repo, dtype=torch.float16, device_map={"": "cuda"}).eval()
        modes = ("auto", "hi")
    hf_vol.commit()
    load_seconds = time.perf_counter() - started

    @torch.inference_mode()
    def transcribe(x, mode):
        torch.cuda.synchronize()
        t0 = time.perf_counter()
        if is_tara:
            inputs = processor(x, sampling_rate=16000, return_tensors="pt").input_features.to("cuda", torch.float16)
        else:
            kwargs = {} if mode == "auto" else {"language": "Hindi"}
            inputs = processor.apply_transcription_request(audio=x, **kwargs).to(model.device, model.dtype)
        torch.cuda.synchronize()
        t1 = time.perf_counter()
        if is_tara:
            output = model.generate(input_features=inputs, forced_decoder_ids=list(enumerate(prefix, 1)),
                                    max_new_tokens=MAX_NEW_TOKENS, do_sample=False, num_beams=1)
            generated = output
        else:
            output = model.generate(**inputs, max_new_tokens=MAX_NEW_TOKENS, do_sample=False, num_beams=1)
            generated = output[:, inputs["input_ids"].shape[-1]:]
        torch.cuda.synchronize()
        t2 = time.perf_counter()
        detected = None
        if is_tara:
            raw = tk.decode(generated[0], skip_special_tokens=False)
            text = tk.decode(generated[0], skip_special_tokens=True)
            if generated[0, 1:5].tolist() != prefix:
                raise RuntimeError("Tara mixed-code prefix not honored; inspect generation config")
        else:
            raw = processor.decode(generated)[0]
            text = processor.decode(generated, return_format="transcription_only")[0]
            if mode == "auto":
                label = processor.decode(generated, return_format="parsed")[0].get("language")
                detected = {"hindi": "hi", "english": "en", "urdu": "ur"}.get(str(label).lower(), label)
        elapsed = time.perf_counter() - t0
        return {"text": text.strip(), "raw": raw, "token_ids": generated[0].tolist(),
                "detected_language": detected, "latency_seconds": elapsed,
                "feature_seconds": t1 - t0, "generate_seconds": t2 - t1}

    # Validate every input before warmup; hashes are from the original run.
    for job in jobs:
        path = Path("/vol") / job["path"]
        if sha(path) != job["sha256"]:
            raise ValueError(f"Audio hash changed: {path}")
    warm = read_audio(Path("/vol") / jobs[0]["path"])
    for mode in modes:
        for _ in range(2):
            transcribe(warm, mode)
    revision = getattr(model.config, "_commit_hash", None)
    records = []
    for job in jobs:
        x = read_audio(Path("/vol") / job["path"])
        for mode in modes:
            r = transcribe(x, mode)
            r.update(run_id=run_id, model=key, hf_repo=repo, hf_revision=revision,
                     decoding="greedy", lang_mode=mode, clip_id=job["clip_id"],
                     condition=job["condition"], audio_path=job["path"], audio_sha256=job["sha256"],
                     duration_seconds=job["duration_seconds"],
                     rtf=r["latency_seconds"] / job["duration_seconds"])
            records.append(r)
    meta = {"model": key, "hf_repo": repo, "hf_revision": revision, "gpu": GPU,
            "gpu_name": torch.cuda.get_device_name(0), "torch": str(torch.__version__),
            "transformers": str(transformers.__version__), "dtype": "float16",
            "load_seconds": load_seconds, "container_seconds": time.perf_counter() - started,
            "n_records": len(records), "lang_modes": modes, "max_new_tokens": MAX_NEW_TOKENS,
            "batch_size": 1, "warmup_runs_per_mode": 2}
    out = Path("/vol/runs") / run_id / "predictions"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{key}.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records))
    (out / f"{key}.meta.json").write_text(json.dumps(meta, indent=2))
    audio_vol.commit()
    return {"records": records, "meta": meta}


@app.function(image=modern_image, volumes=mounts, gpu=GPU, cpu=4, memory=16384,
              timeout=900, max_containers=3)
def modern(key, run_id, jobs):
    return run_model(run_id, key, jobs)


@app.function(image=tara_image, volumes=mounts, gpu=GPU, cpu=4, memory=16384,
              timeout=900, max_containers=1)
def tara(key, run_id, jobs):
    return run_model(run_id, key, jobs)


@app.local_entrypoint()
def main(reference_run: str, stage: str = "smoke",
         models: str = "qwen-0.6b,qwen-1.7b,rumble-2-flash,tara"):
    if stage not in ("smoke", "screen"):
        raise ValueError("stage must be smoke or screen")
    keys = models.split(",")
    if not keys or len(keys) != len(set(keys)) or set(keys) - MODELS.keys():
        raise ValueError("Unknown or duplicate model name")
    reference = Path(reference_run).resolve()
    jobs = load_jobs(reference, stage)
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_modern_" + stage
    out = HERE / "runs" / run_id
    (out / "predictions").mkdir(parents=True)
    cfg = {"run_id": run_id, "reference_run": reference.name, "stage": stage,
           "reference_config_sha256": sha(reference / "config.json"),
           "reference_audio_index_sha256": sha(reference / "audio_index.json"),
           "sources_sha256": sha(HERE / "sources.json"), "script_sha256": sha(__file__),
           "models": {k: MODELS[k] for k in keys}, "conditions": sorted({j["condition"] for j in jobs}),
           "n_audio": len(jobs), "gpu": GPU, "timeout_seconds_per_model": 900}
    (out / "config.json").write_text(json.dumps(cfg, indent=2))
    (out / "audio_index.json").write_text(json.dumps(jobs, indent=2))
    calls = {key: (tara if key == "tara" else modern).spawn(key, run_id, jobs) for key in keys}
    failures = {}
    for key, call in calls.items():
        try:
            result = call.get()
            (out / "predictions" / f"{key}.jsonl").write_text(
                "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in result["records"]))
            (out / "predictions" / f"{key}.meta.json").write_text(json.dumps(result["meta"], indent=2))
            print(key, result["meta"], flush=True)
        except Exception as exc:
            failures[key] = str(exc)
            print(f"FAILED {key}: {exc}", flush=True)
    (out / "status.json").write_text(json.dumps({"failures": failures}, indent=2))
    print(f"Output: {out}; score with python score.py {out}", flush=True)
    if failures:
        raise RuntimeError("Incomplete screen; do not compare missing runs")
