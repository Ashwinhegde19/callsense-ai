"""Modal app: degrade source clips, then transcribe with Whisper on GPU.

Usage (from research/audio_robustness):
    modal run modal_app.py --stage smoke
    modal run modal_app.py --stage full

Outputs land locally in runs/<run_id>/ and on the Modal volume callsense-robustness under runs/<run_id>/.
"""

import hashlib
import json
import os
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

import modal

HERE = Path(__file__).parent
APP_NAME = "callsense-audio-robustness"
GPU = "A10G"
GPU_RATE_PER_HOUR = 1.10  # Modal published rate, 2026-11-30
MODELS = {
    "whisper-small": "openai/whisper-small",
    "whisper-large-v3": "openai/whisper-large-v3",
    "whisper-large-v3-turbo": "openai/whisper-large-v3-turbo",
}
LANG_MODES = ["auto", "hi"]
DECODINGS = {
    "greedy": dict(num_beams=1, do_sample=False),
    # OpenAI reference-style: beam 5 with temperature fallback on repetition / low confidence.
    "beam5": dict(num_beams=5, do_sample=False),
    "beam5_fallback": dict(num_beams=5, do_sample=False, temperature=(0.0, 0.2, 0.4, 0.6, 0.8, 1.0),
                           compression_ratio_threshold=1.35, logprob_threshold=-1.0, no_speech_threshold=None),
}

image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("ffmpeg")
    .pip_install("torch==2.5.1", "transformers==4.47.1", "numpy==1.26.4", "huggingface_hub[hf_transfer]==0.26.5")
    .env({"HF_HUB_ENABLE_HF_TRANSFER": "1", "HF_HOME": "/hf"})
    .add_local_python_source("degrade")
)
app = modal.App(APP_NAME, image=image)
vol = modal.Volume.from_name("callsense-robustness", create_if_missing=True)
hf_vol = modal.Volume.from_name("callsense-hf-cache", create_if_missing=True)


def _sha(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


@app.function(volumes={"/vol": vol}, cpu=2, memory=2048, timeout=900)
def degrade_condition(condition: str, sources: list[dict]) -> list[dict]:
    import degrade
    vol.reload()
    out_dir = Path("/vol/audio") / condition
    out_dir.mkdir(parents=True, exist_ok=True)
    records = []
    for s in sources:
        out = out_dir / f"{s['clip_id']}.wav"
        if out.exists():  # degradations are deterministic; never rewrite audio other runs may be reading
            records.append({"clip_id": s["clip_id"], "condition": condition, "path": f"audio/{condition}/{s['clip_id']}.wav", "sha256": _sha(out), "info": {"reused_existing_file": True}})
            continue
        if condition == degrade.LEGACY:
            if not s.get("legacy_phone_noise_path"):
                continue
            src = Path("/vol/sources/legacy") / f"{s['clip_id']}.wav"
            out.write_bytes(src.read_bytes())
            info = {"origin": s["legacy_phone_noise_path"], "filter": "batch1 generation.json degradation_filter"}
        else:
            x = degrade.read_wav(Path("/vol/sources") / f"{s['clip_id']}.wav")
            y, info = degrade.CONDITIONS[condition](x, s["clip_id"])
            degrade.write_wav(out, y)
        records.append({"clip_id": s["clip_id"], "condition": condition, "path": f"audio/{condition}/{s['clip_id']}.wav", "sha256": _sha(out), "info": info})
    vol.commit()
    return records


@app.function(volumes={"/vol": vol, "/hf": hf_vol}, gpu=GPU, cpu=4, memory=16384, timeout=1800, secrets=[modal.Secret.from_name("huggingface")])
def transcribe(run_id: str, model_key: str, jobs: list[dict], lang_modes: list[str], shard: str, decoding: str = "greedy") -> dict:
    """jobs: [{clip_id, condition, path, duration_seconds}]"""
    import traceback
    try:
        return _transcribe(run_id, model_key, jobs, lang_modes, shard, decoding)
    except Exception:
        # Re-raise as plain text: the local client has no torch to unpickle torch exceptions.
        raise RuntimeError(f"{model_key} {shard}: " + traceback.format_exc()) from None


def _transcribe(run_id: str, model_key: str, jobs: list[dict], lang_modes: list[str], shard: str, decoding: str) -> dict:
    import numpy as np
    import torch
    import transformers
    from transformers import WhisperForConditionalGeneration, WhisperProcessor
    import degrade

    t_container = time.time()
    vol.reload()
    repo = MODELS[model_key]
    t0 = time.time()
    processor = WhisperProcessor.from_pretrained(repo)
    model = WhisperForConditionalGeneration.from_pretrained(repo, torch_dtype=torch.float16).to("cuda").eval()
    hf_vol.commit()
    load_seconds = time.time() - t0
    revision = getattr(model.config, "_commit_hash", None)
    tok = processor.tokenizer

    def run_one(x, lang):
        torch.cuda.synchronize()
        t_start = time.perf_counter()
        feats = processor(x, sampling_rate=16000, return_tensors="pt").input_features.to("cuda", torch.float16)
        torch.cuda.synchronize()
        t_gen = time.perf_counter()
        kwargs = dict(task="transcribe", max_new_tokens=220, **DECODINGS[decoding])
        if lang != "auto":
            kwargs["language"] = lang
        with torch.inference_mode():
            ids = model.generate(feats, **kwargs)
        torch.cuda.synchronize()
        t_dec = time.perf_counter()
        text = tok.batch_decode(ids, skip_special_tokens=True)[0].strip()
        t_end = time.perf_counter()
        detected = None
        if lang == "auto":
            with torch.inference_mode():
                lang_ids = model.detect_language(feats)
            detected = tok.decode(lang_ids[0]).strip("<|>")
        return {
            "text": text,
            "token_ids": ids[0].tolist(),
            "detected_language": detected,
            "latency_seconds": round(t_end - t_start, 5),
            "feature_seconds": round(t_gen - t_start, 5),
            "generate_seconds": round(t_dec - t_gen, 5),
        }

    # Warm-up (not recorded): CUDA kernels, allocator.
    warm = degrade.read_wav(Path("/vol") / jobs[0]["path"])
    for lang in lang_modes:
        for _ in range(2):
            run_one(warm, lang)

    records = []
    for job in jobs:
        x = degrade.read_wav(Path("/vol") / job["path"])
        for lang in lang_modes:
            r = run_one(x, lang)
            r.update({"run_id": run_id, "decoding": decoding, "model": model_key, "hf_repo": repo, "hf_revision": revision, "lang_mode": lang,
                      "clip_id": job["clip_id"], "condition": job["condition"], "audio_path": job["path"], "audio_sha256": job["sha256"],
                      "duration_seconds": job["duration_seconds"], "rtf": round(r["latency_seconds"] / job["duration_seconds"], 5)})
            records.append(r)
    meta = {
        "run_id": run_id, "model": model_key, "hf_repo": repo, "hf_revision": revision, "shard": shard, "gpu": GPU,
        "gpu_name": torch.cuda.get_device_name(0), "torch": str(torch.__version__), "transformers": str(transformers.__version__),
        "dtype": "float16", "decoding": decoding, "decoding_kwargs": {k: (list(v) if isinstance(v, tuple) else v) for k, v in DECODINGS[decoding].items()}, "max_new_tokens": 220,
        "batch_size": 1, "warmup_runs_per_lang": 2, "model_load_seconds": round(load_seconds, 2),
        "n_records": len(records), "container_seconds": round(time.time() - t_container, 2),
    }
    out = Path("/vol/runs") / run_id / "predictions"
    out.mkdir(parents=True, exist_ok=True)
    with (out / f"{model_key}__{decoding}__{shard}.jsonl").open("w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    (out / f"{model_key}__{decoding}__{shard}.meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    vol.commit()
    return {"meta": meta, "records": records}


@app.function(image=image, timeout=300)
def ffmpeg_version() -> str:
    return subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True).stdout.splitlines()[0]


def _git(*args) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, cwd=HERE).stdout.strip()


@app.local_entrypoint()
def main(stage: str = "smoke", models: str = "", shard_size: int = 5, decoding: str = "greedy"):
    import degrade

    run_id = f"{datetime.now().strftime('%Y%m%dT%H%M%S')}_{stage}_{decoding}"
    run_dir = HERE / "runs" / run_id
    (run_dir / "predictions").mkdir(parents=True, exist_ok=True)
    log = (run_dir / "execution.log").open("a", encoding="utf-8")

    def say(msg):
        line = f"{datetime.now(timezone.utc).isoformat()} {msg}"
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()

    repo_root = Path(os.environ.get("CALLSENSE_DATA_ROOT") or Path(_git("rev-parse", "--path-format=absolute", "--git-common-dir")).parent)
    sources = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))["sources"]
    model_keys = models.split(",") if models else list(MODELS)
    conditions = list(degrade.CONDITIONS) + [degrade.LEGACY]
    if stage == "seed0":  # deterministic conditions plus seed 0 of each random condition
        conditions = [c for c in conditions if not (c.endswith("_s1") or c.endswith("_s2"))]
    if stage == "smoke":
        keep = {"syn-a01", "syn-b01", "syn-e01", "syn-g01"}
        mucs = [s for s in sources if s["source_dataset"] == "mucs-slr104"][:2]
        sources = [s for s in sources if s["clip_id"] in keep] + mucs
        conditions = ["clean", "telephony_g711u", "noise_pink_snr0_s0", "clip_0.1", "opus_6k", "loss_20pct_s0", degrade.LEGACY]

    # 1. Upload clean sources (and legacy batch1 phone_noise files) to the volume.
    say(f"run {run_id}: {len(sources)} clips, {len(conditions)} conditions, models {model_keys}, gpu {GPU}")
    with vol.batch_upload(force=True) as b:
        for s in sources:
            assert _sha(repo_root / s["audio_path"]) == s["audio_sha256"], s["clip_id"]
            b.put_file(str(repo_root / s["audio_path"]), f"/sources/{s['clip_id']}.wav")
            if s.get("legacy_phone_noise_path"):
                assert _sha(repo_root / s["legacy_phone_noise_path"]) == s["legacy_phone_noise_sha256"]
                b.put_file(str(repo_root / s["legacy_phone_noise_path"]), f"/sources/legacy/{s['clip_id']}.wav")
    say("sources uploaded")

    config = {
        "run_id": run_id, "stage": stage, "created_utc": datetime.now(timezone.utc).isoformat(),
        "git_commit": _git("rev-parse", "HEAD"), "git_dirty": bool(_git("status", "--porcelain")),
        "modal_app": APP_NAME, "modal_profile": os.environ.get("MODAL_PROFILE", "active profile"), "gpu": GPU,
        "gpu_rate_per_hour_usd": GPU_RATE_PER_HOUR, "models": {k: MODELS[k] for k in model_keys}, "lang_modes": LANG_MODES, "decoding": decoding, "decoding_kwargs": {k: (list(v) if isinstance(v, tuple) else v) for k, v in DECODINGS[decoding].items()},
        "conditions": conditions, "clips": [s["clip_id"] for s in sources], "sources_json_sha256": _sha(HERE / "sources.json"),
        "degrade_py_sha256": _sha(HERE / "degrade.py"), "modal_app_py_sha256": _sha(Path(__file__)),
        "data_root": str(repo_root), "budget_cap_usd": 85, "shard_size": shard_size,
    }
    config["ffmpeg_remote"] = ffmpeg_version.remote()
    (run_dir / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")

    # 2. Degrade, one container per condition.
    t = time.time()
    audio_records = []
    for recs in degrade_condition.map(conditions, kwargs={"sources": sources}):
        audio_records.extend(recs)
    say(f"degraded {len(audio_records)} files in {time.time() - t:.0f}s")
    (run_dir / "audio_index.json").write_text(json.dumps(audio_records, ensure_ascii=False, indent=1), encoding="utf-8")

    # 3. Transcribe, sharded by (model, condition group).
    dur = {s["clip_id"]: s["duration_seconds"] for s in sources}
    by_cond = {}
    for r in audio_records:
        by_cond.setdefault(r["condition"], []).append({**r, "duration_seconds": dur[r["clip_id"]]})
    groups = [conditions[i:i + shard_size] for i in range(0, len(conditions), shard_size)]
    calls = []
    for m in model_keys:
        for gi, g in enumerate(groups):
            jobs = [j for c in g for j in by_cond.get(c, [])]
            calls.append((run_id, m, jobs, LANG_MODES, f"g{gi:02d}", decoding))
    say(f"launching {len(calls)} GPU shards")
    t = time.time()
    container_seconds = 0.0
    n = 0
    for res in transcribe.starmap(calls, return_exceptions=True, order_outputs=False):
        if isinstance(res, Exception):
            say(f"SHARD FAILED: {res!r}")
            continue
        meta = res["meta"]
        container_seconds += meta["container_seconds"]
        n += meta["n_records"]
        name = f"{meta['model']}__{meta['decoding']}__{meta['shard']}"
        with (run_dir / "predictions" / f"{name}.jsonl").open("w", encoding="utf-8") as f:
            for r in res["records"]:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        (run_dir / "predictions" / f"{name}.meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
        say(f"done {name}: {meta['n_records']} records, load {meta['model_load_seconds']}s, container {meta['container_seconds']}s, gpu {meta['gpu_name']}")
    est = container_seconds / 3600 * GPU_RATE_PER_HOUR
    say(f"all shards finished in {time.time() - t:.0f}s wall; {n} records; GPU container time {container_seconds / 3600:.3f} h; est GPU cost ${est:.2f} (excl. cold start, CPU, storage)")
    log.close()
