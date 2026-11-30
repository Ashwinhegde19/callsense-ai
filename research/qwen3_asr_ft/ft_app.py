"""Degradation-aware fine-tuning of Qwen3-ASR (0.6B, 1.7B) on Modal.

Four matched runs: {0.6B, 1.7B} x {clean, degraded}. Both variants of a model train on the same
FLEURS hi_in train utterances, in the same order, for the same number of steps; the only difference
is the audio (degraded copies for 75% of utterances in the degraded variant).
Training uses the official script vendor/qwen3_asr_sft.py unchanged. Evaluation reuses the
audio_robustness eval clips/conditions and its scorer.

Usage (from research/qwen3_asr_ft):  modal run ft_app.py
"""

import hashlib
import json
import os
import subprocess
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
AR = HERE.parent / "audio_robustness"
GPU = os.environ.get("FT_GPU", "H100")
GPU_RATE = {"H100": 3.95, "H200": 4.54, "B200": 6.25}[GPU]
MODELS = {"qwen3-asr-0.6b": "Qwen/Qwen3-ASR-0.6B", "qwen3-asr-1.7b": "Qwen/Qwen3-ASR-1.7B"}
FLEURS_REVISION = "70bb2e84b976b7e960aa89f1c648e09c59f894dd"
EVAL_CONDITIONS = ["clean", "telephony_g711u", "telephony_gsm", "noise_white_snr5_s0", "noise_pink_snr0_s0",
                   "mp3_8k", "opus_6k", "loss_20pct_s0", "clip_0.1"]
TRAIN_ARGS = dict(batch_size=16, grad_acc=2, lr=2e-5, epochs=float(os.environ.get("FT_EPOCHS", "1")), log_steps=5, save_steps=20, save_total_limit=3, num_workers=6)

image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("ffmpeg", "sox")
    .pip_install("qwen-asr==0.0.6", "datasets==3.6.0", "huggingface_hub[hf_transfer]", "numpy<2.3")
    .env({"HF_HUB_ENABLE_HF_TRANSFER": "1", "HF_HOME": "/hf", "TOKENIZERS_PARALLELISM": "false",
          **{k: os.environ[k] for k in ("FT_GPU", "FT_EPOCHS", "FT_APP_SUFFIX", "FT_SKIP_BASE", "FT_TRAIN_DEADLINE_UNIX") if k in os.environ}})
    .add_local_file(str(AR / "degrade.py"), "/root/degrade.py")
    .add_local_file(str(HERE / "vendor" / "qwen3_asr_sft.py"), "/root/qwen3_asr_sft.py")
)
app = modal.App("callsense-qwen3-asr-ft" + os.environ.get("FT_APP_SUFFIX", ""), image=image)
ft_vol = modal.Volume.from_name("callsense-qwen-ft", create_if_missing=True)
eval_vol = modal.Volume.from_name("callsense-robustness")
hf_vol = modal.Volume.from_name("callsense-hf-cache", create_if_missing=True)


def _sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _train_degrade(args):
    """Degrade one training utterance. Seeds 10_000+ are disjoint from eval seeds 0-2."""
    import random
    import degrade
    idx, src, dst = args
    rng = random.Random(10_000 + idx)
    x = degrade.read_wav(src)
    if rng.random() < 0.25:
        degrade.write_wav(dst, x)
        return {"condition": "clean"}
    fam = rng.choice(["telephony", "noise", "compression", "packet_loss"])
    if fam == "telephony":
        f, name = degrade.telephony(rng.choice(["g711u", "gsm"])), "telephony"
    elif fam == "noise":
        snr = round(rng.uniform(0, 20), 1)
        f, name = degrade.noise(rng.choice(["white", "pink"]), snr, 10_000 + idx), f"noise_snr{snr}"
    elif fam == "compression":
        codec, kbps = rng.choice([("mp3", 8), ("mp3", 16), ("mp3", 32), ("opus", 6), ("opus", 12), ("opus", 24)])
        f, name = degrade.compression(codec, kbps), f"{codec}_{kbps}k"
    else:
        rate = round(rng.uniform(0.05, 0.3), 3)
        f, name = degrade.packet_loss(rate, 10_000 + idx), f"loss_{rate}"
    y, info = f(x, f"fleurs-{idx}")
    degrade.write_wav(dst, y)
    return {"condition": name, "family": fam, **{k: v for k, v in info.items() if isinstance(v, (int, float, str))}}


@app.function(volumes={"/ft": ft_vol, "/hf": hf_vol}, cpu=16, memory=32768, timeout=1200)
def prep(max_utts: int = 0) -> dict:
    import csv
    import tarfile
    from multiprocessing import Pool
    from huggingface_hub import hf_hub_download

    out = Path("/ft/data/fleurs_hi_in")
    if (out / "provenance.json").exists():
        return json.loads((out / "provenance.json").read_text())
    t0 = time.time()
    tsv = hf_hub_download("google/fleurs", "data/hi_in/train.tsv", repo_type="dataset", revision=FLEURS_REVISION)
    tgz = hf_hub_download("google/fleurs", "data/hi_in/audio/train.tar.gz", repo_type="dataset", revision=FLEURS_REVISION)
    raw = Path("/tmp/fleurs_raw")
    raw.mkdir(exist_ok=True)
    with tarfile.open(tgz) as tf:
        tf.extractall(raw)
    wavs = {p.name: p for p in raw.rglob("*.wav")}
    rows = [r for r in csv.reader(open(tsv, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE) if r and r[1] in wavs]
    if max_utts:
        rows = rows[:max_utts]
    (out / "clean").mkdir(parents=True, exist_ok=True)
    (out / "degraded").mkdir(parents=True, exist_ok=True)

    def conv(i_r):
        i, r = i_r
        dst = out / "clean" / f"{i:05d}.wav"
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", str(wavs[r[1]]), "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(dst)], check=True)
        return dst
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(16) as ex:
        clean_paths = list(ex.map(conv, enumerate(rows)))
    with Pool(16) as pool:
        infos = pool.map(_train_degrade, [(i, str(p), str(out / "degraded" / p.name)) for i, p in enumerate(clean_paths)])
    clean_lines, deg_lines, items = [], [], []
    for i, (r, info) in enumerate(zip(rows, infos)):
        text = "language Hindi<asr_text>" + r[2].strip()
        clean_lines.append(json.dumps({"audio": str(out / "clean" / f"{i:05d}.wav"), "text": text}, ensure_ascii=False))
        deg_lines.append(json.dumps({"audio": str(out / "degraded" / f"{i:05d}.wav"), "text": text}, ensure_ascii=False))
        items.append({"idx": i, "fleurs_id": r[0], "file": r[1], "degradation": info})
    (out / "train_clean.jsonl").write_text("\n".join(clean_lines) + "\n", encoding="utf-8")
    (out / "train_degraded.jsonl").write_text("\n".join(deg_lines) + "\n", encoding="utf-8")
    prov = {
        "dataset": "google/fleurs", "config": "hi_in", "split": "train", "revision": FLEURS_REVISION, "license": "CC-BY-4.0",
        "source_url": "https://huggingface.co/datasets/google/fleurs", "train_tsv_sha256": _sha(tsv), "train_tar_sha256": _sha(tgz),
        "n_utterances": len(rows), "text_field": "raw_transcription (column 3)", "prefix": "language Hindi<asr_text>",
        "degraded_variant": "75% degraded (telephony / noise 0-20 dB / MP3-Opus / packet loss 5-30%), 25% clean; seeds 10000+idx",
        "overlap_with_eval": "none: eval uses synthetic TTS batch 1 and MUCS SLR104 test clips",
        "prep_seconds": round(time.time() - t0, 1),
        "degradation_counts": {},
    }
    for it in items:
        fam = it["degradation"].get("family", "clean")
        prov["degradation_counts"][fam] = prov["degradation_counts"].get(fam, 0) + 1
    (out / "items.json").write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")
    (out / "provenance.json").write_text(json.dumps(prov, indent=2), encoding="utf-8")
    ft_vol.commit()
    hf_vol.commit()
    return prov


def _evaluate(model_dir: str, tag: str, run_id: str, sources: list[dict]) -> dict:
    import numpy as np
    import torch
    from qwen_asr import Qwen3ASRModel
    import degrade

    eval_vol.reload()
    m = Qwen3ASRModel.from_pretrained(model_dir, dtype=torch.bfloat16, device_map="cuda:0", max_inference_batch_size=1, max_new_tokens=256)
    warm = degrade.read_wav(f"/vol/audio/clean/{sources[0]['clip_id']}.wav")
    for _ in range(2):
        m.transcribe(audio=(warm, 16000), language="Hindi")
    recs = []
    for cond in EVAL_CONDITIONS:
        for s in sources:
            p = Path(f"/vol/audio/{cond}/{s['clip_id']}.wav")
            if not p.exists():
                continue
            x = degrade.read_wav(p)
            torch.cuda.synchronize()
            t = time.perf_counter()
            r = m.transcribe(audio=(x, 16000), language="Hindi")[0]
            torch.cuda.synchronize()
            lat = time.perf_counter() - t
            recs.append({"run_id": run_id, "model": tag, "decoding": "qwen_default", "lang_mode": "hi", "clip_id": s["clip_id"],
                         "condition": cond, "audio_sha256": _sha(p), "text": r.text, "detected_language": r.language or None,
                         "latency_seconds": round(lat, 5), "generate_seconds": round(lat, 5),
                         "duration_seconds": s["duration_seconds"], "rtf": round(lat / s["duration_seconds"], 5)})
    del m
    torch.cuda.empty_cache()
    return {"tag": tag, "model_dir": model_dir, "records": recs}


@app.function(volumes={"/ft": ft_vol, "/vol": eval_vol, "/hf": hf_vol}, gpu=GPU, cpu=8, memory=65536, timeout=1200)
def evaluate_base(model_key: str, run_id: str, sources: list[dict]) -> dict:
    res = _evaluate(MODELS[model_key], f"{model_key}-pretrained", run_id, sources)
    hf_vol.commit()
    return res


@app.function(volumes={"/ft": ft_vol, "/vol": eval_vol, "/hf": hf_vol}, gpu=GPU, cpu=8, memory=65536, timeout=1800)
def train_and_eval(model_key: str, variant: str, run_id: str, sources: list[dict]) -> dict:
    import torch
    out = Path(f"/ft/runs/{run_id}/{model_key}_{variant}")
    out.mkdir(parents=True, exist_ok=True)
    stop = threading.Event()
    gpu_log = (out / "gpu_util.csv").open("w")
    smi = subprocess.Popen(["nvidia-smi", "--query-gpu=timestamp,utilization.gpu,memory.used,power.draw", "--format=csv", "-l", "5"], stdout=gpu_log)

    def committer():
        while not stop.wait(60):
            try:
                ft_vol.commit()
            except Exception:
                pass
    threading.Thread(target=committer, daemon=True).start()

    train_file = f"/ft/data/fleurs_hi_in/train_{variant}.jsonl"
    # The official script always evaluates every save_steps, so it needs an eval file. Use the same 32 clean
    # training utterances for every run: a loss sanity check only, not a held-out validation set.
    val_file = "/ft/data/fleurs_hi_in/val32_clean.jsonl"
    if not Path(val_file).exists():
        lines = Path("/ft/data/fleurs_hi_in/train_clean.jsonl").read_text(encoding="utf-8").splitlines()[:32]
        Path(val_file).write_text("\n".join(lines) + "\n", encoding="utf-8")
    cmd = ["python", "/root/qwen3_asr_sft.py", "--model_path", MODELS[model_key], "--train_file", train_file, "--output_dir", str(out),
           "--save_strategy", "steps", "--eval_file", val_file]
    for k, v in TRAIN_ARGS.items():
        cmd += [f"--{k}", str(v)]
    t0 = time.time()
    deadline = float(os.environ.get("FT_TRAIN_DEADLINE_UNIX", "0"))
    timed_out = False
    with (out / "train.log").open("w") as log:
        proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, cwd="/root")
        try:
            rc = proc.wait(timeout=max(60, deadline - time.time()) if deadline else None)
        except subprocess.TimeoutExpired:
            proc.terminate()
            proc.wait(timeout=60)
            rc, timed_out = -1, True
    train_seconds = time.time() - t0
    smi.terminate()
    gpu_log.close()
    ckpts = sorted(out.glob("checkpoint-*"), key=lambda p: int(p.name.split("-")[1]))
    summary = {"model": model_key, "variant": variant, "returncode": rc, "stopped_at_deadline": timed_out, "train_seconds": round(train_seconds, 1), "gpu": GPU,
               "gpu_name": torch.cuda.get_device_name(0), "train_args": TRAIN_ARGS, "train_file": train_file,
               "checkpoints": [p.name for p in ckpts], "log_history": []}
    if ckpts:
        st = ckpts[-1] / "trainer_state.json"
        if st.exists():
            state = json.loads(st.read_text())
            summary["log_history"] = state.get("log_history", [])
            summary["global_step"] = state.get("global_step")
            summary["max_steps"] = state.get("max_steps")
    summary["train_log_tail"] = (out / "train.log").read_text(errors="replace")[-4000:]
    summary["gpu_util_csv"] = (out / "gpu_util.csv").read_text()
    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    ft_vol.commit()
    eval_res = None
    if ckpts and (rc == 0 or timed_out):
        tag = f"{model_key}-ft-{variant}" + ("" if rc == 0 else f"-INCOMPLETE-{ckpts[-1].name}")
        eval_res = _evaluate(str(ckpts[-1]), tag, run_id, sources)
    stop.set()
    ft_vol.commit()
    return {"summary": summary, "eval": eval_res}


@app.local_entrypoint()
def main(max_utts: int = 0, models: str = "qwen3-asr-0.6b,qwen3-asr-1.7b"):
    run_id = datetime.now().strftime("%Y%m%dT%H%M%S") + f"_{GPU.lower()}_ep{TRAIN_ARGS['epochs']:g}"
    run_dir = HERE / "runs" / run_id
    (run_dir / "predictions").mkdir(parents=True, exist_ok=True)
    log = (run_dir / "execution.log").open("a", encoding="utf-8")

    def say(msg):
        line = f"{datetime.now(timezone.utc).isoformat()} {msg}"
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()

    sources = json.loads((AR / "sources.json").read_text(encoding="utf-8"))["sources"]
    keys = models.split(",")
    cfg = {"run_id": run_id, "gpu": GPU, "gpu_rate_usd_per_h": GPU_RATE, "models": {k: MODELS[k] for k in keys}, "train_args": TRAIN_ARGS,
           "eval_conditions": EVAL_CONDITIONS, "eval_clips": [s["clip_id"] for s in sources], "fleurs_revision": FLEURS_REVISION,
           "official_script": "QwenLM/Qwen3-ASR@7c6daf77a2421100f5fb066495372c00129d39ff finetuning/qwen3_asr_sft.py",
           "qwen_asr": "0.0.6", "attention": "default (sdpa); flash-attn not installed", "precision": "bf16",
           "git_commit": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=HERE).stdout.strip()}
    (run_dir / "config.json").write_text(json.dumps(cfg, indent=2))
    say(f"run {run_id}: models {keys}, gpu {GPU}")

    base_calls = [evaluate_base.spawn(k, run_id, sources) for k in keys] if os.environ.get("FT_SKIP_BASE") != "1" else []
    say("pretrained evals spawned; preparing FLEURS hi_in")
    prov = prep.remote(max_utts)
    (run_dir / "dataset_provenance.json").write_text(json.dumps(prov, indent=2))
    say(f"prep done: {prov['n_utterances']} utterances, {prov['degradation_counts']}")

    calls = [(k, v, run_id, sources) for k in keys for v in ("clean", "degraded")]
    t = time.time()
    gpu_seconds = 0.0
    for res in train_and_eval.starmap(calls, return_exceptions=True, order_outputs=False):
        if isinstance(res, Exception):
            say(f"TRAIN FAILED: {str(res)[:2000]}")
            continue
        s = res["summary"]
        name = f"{s['model']}_{s['variant']}"
        (run_dir / f"train_{name}.json").write_text(json.dumps(s, indent=2, ensure_ascii=False))
        losses = [h["loss"] for h in s["log_history"] if "loss" in h]
        say(f"trained {name}: rc {s['returncode']}, {s['train_seconds']}s, steps {s.get('global_step')}/{s.get('max_steps')}, "
            f"loss first {losses[:1]} last {losses[-1:]}")
        gpu_seconds += s["train_seconds"]
        if res["eval"]:
            with (run_dir / "predictions" / f"{res['eval']['tag']}.jsonl").open("w", encoding="utf-8") as f:
                for r in res["eval"]["records"]:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
            say(f"evaluated {res['eval']['tag']}: {len(res['eval']['records'])} records")
    for c in base_calls:
        try:
            res = c.get(timeout=1200)
            with (run_dir / "predictions" / f"{res['tag']}.jsonl").open("w", encoding="utf-8") as f:
                for r in res["records"]:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
            say(f"evaluated {res['tag']}: {len(res['records'])} records")
        except Exception as e:
            say(f"BASE EVAL FAILED: {str(e)[:2000]}")
    say(f"done in {time.time() - t:.0f}s; training GPU time {gpu_seconds / 3600:.3f} h (~${gpu_seconds / 3600 * GPU_RATE:.2f} excl. eval/cold start)")
    log.close()


@app.function(volumes={"/ft": ft_vol, "/vol": eval_vol, "/hf": hf_vol}, gpu="H100", cpu=8, memory=65536, timeout=420)
def eval_checkpoint(ckpt: str, base_key: str, tag: str, run_id: str, sources: list[dict]) -> dict:
    """Copy non-weight processor/tokenizer files from the base model into a checkpoint that lacks them, then evaluate."""
    import shutil
    from huggingface_hub import snapshot_download
    ft_vol.reload()
    base = Path(snapshot_download(MODELS[base_key], allow_patterns=["*.json", "*.txt", "*.model", "*.jinja", "*.tiktoken"]))
    copied = []
    for f in base.iterdir():
        dst = Path(ckpt) / f.name
        if f.is_file() and not dst.exists() and not f.name.endswith(".safetensors.index.json"):
            shutil.copy(f, dst)
            copied.append(f.name)
    ft_vol.commit()
    res = _evaluate(ckpt, tag, run_id, sources)
    res["copied_from_base"] = copied
    return res


@app.local_entrypoint()
def evalonly(ckpts: str):
    """ckpts: comma list of run_id/model_variant/checkpoint-N"""
    sources = json.loads((AR / "sources.json").read_text(encoding="utf-8"))["sources"]
    calls = []
    for c in ckpts.split(","):
        run_id, mv, ck = c.split("/")
        model_key, variant = mv.rsplit("_", 1)
        calls.append((f"/ft/runs/{c}", model_key, f"{model_key}-ft-{variant}-{run_id.split('_', 1)[1]}", run_id, sources))
    for res in eval_checkpoint.starmap(calls, return_exceptions=True, order_outputs=False):
        if isinstance(res, Exception):
            print("EVAL FAILED", str(res)[-1500:], flush=True)
            continue
        out = HERE / "runs" / res["records"][0]["run_id"] / "predictions"
        out.mkdir(parents=True, exist_ok=True)
        with (out / f"{res['tag']}.jsonl").open("w", encoding="utf-8") as f:
            for r in res["records"]:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(f"evaluated {res['tag']}: {len(res['records'])} records; copied {res['copied_from_base']}", flush=True)
