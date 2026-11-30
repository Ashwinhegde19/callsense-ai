"""Benchmark candidate ASR models on the audio_robustness eval clips (same conditions as ft_app.py).

Candidates (IDs, licences and inference code verified from model cards on 2026-11-30):
  Trelis/tara (Apache-2.0, Whisper large-v3 fine-tune, mixed-code Hindi-English mode)
  Reson8/Rumble-2-Flash (Apache-2.0, Qwen3-ASR-0.6B fine-tune; needs recent transformers)
  nvidia/nemotron-3.5-asr-streaming-0.6b (OpenMDW-1.1, RNNT; transformers >= 5.13)
Usage (from research/qwen3_asr_ft): modal run bench_candidates.py
"""

import hashlib
import json
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
AR = HERE.parent / "audio_robustness"
EVAL_CONDITIONS = ["clean", "telephony_g711u", "telephony_gsm", "noise_white_snr5_s0", "noise_pink_snr0_s0",
                   "mp3_8k", "opus_6k", "loss_20pct_s0", "clip_0.1"]

base = modal.Image.debian_slim(python_version="3.11").apt_install("ffmpeg", "git").env({"HF_HOME": "/hf", "HF_HUB_ENABLE_HF_TRANSFER": "1"})
tara_img = base.pip_install("torch==2.5.1", "transformers==4.46.3", "numpy==1.26.4", "huggingface_hub[hf_transfer]").add_local_file(str(AR / "degrade.py"), "/root/degrade.py")
new_img = (base.pip_install("torch", "numpy", "librosa", "soundfile", "huggingface_hub[hf_transfer]", "accelerate")
           .pip_install("git+https://github.com/huggingface/transformers.git")
           .add_local_file(str(AR / "degrade.py"), "/root/degrade.py"))
app = modal.App("callsense-asr-candidates")
eval_vol = modal.Volume.from_name("callsense-robustness")
hf_vol = modal.Volume.from_name("callsense-hf-cache", create_if_missing=True)


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _loop(tag, sources, fn):
    import torch
    import degrade
    eval_vol.reload()
    first = f"/vol/audio/clean/{sources[0]['clip_id']}.wav"
    for _ in range(2):
        fn(degrade.read_wav(first), first)
    recs = []
    for cond in EVAL_CONDITIONS:
        for s in sources:
            p = Path(f"/vol/audio/{cond}/{s['clip_id']}.wav")
            if not p.exists():
                continue
            x = degrade.read_wav(p)
            torch.cuda.synchronize()
            t = time.perf_counter()
            text = fn(x, str(p))
            torch.cuda.synchronize()
            lat = time.perf_counter() - t
            recs.append({"model": tag, "decoding": "model_default", "lang_mode": "hi", "clip_id": s["clip_id"], "condition": cond,
                         "audio_sha256": _sha(p), "text": text, "detected_language": None, "latency_seconds": round(lat, 5),
                         "generate_seconds": round(lat, 5), "duration_seconds": s["duration_seconds"], "rtf": round(lat / s["duration_seconds"], 5)})
    return recs


def _wrap(tag, body):
    try:
        return {"tag": tag, "records": body(), "error": None}
    except Exception:
        return {"tag": tag, "records": [], "error": traceback.format_exc()[-3000:]}


@app.function(image=tara_img, gpu="H100", volumes={"/vol": eval_vol, "/hf": hf_vol}, timeout=1200)
def bench_tara(sources):
    def body():
        import torch
        from transformers import WhisperForConditionalGeneration, WhisperProcessor
        repo = "Trelis/tara"
        proc = WhisperProcessor.from_pretrained(repo)
        model = WhisperForConditionalGeneration.from_pretrained(repo, torch_dtype=torch.bfloat16).to("cuda").eval()
        hf_vol.commit()
        tk = proc.tokenizer
        hi, mc, trn, nts = (tk.convert_tokens_to_ids(t) for t in ("<|hi|>", "<|mixedcode|>", "<|transcribe|>", "<|notimestamps|>"))

        def fn(x, path):
            feats = proc(x, sampling_rate=16000, return_tensors="pt").input_features.to("cuda", torch.bfloat16)
            with torch.inference_mode():
                out = model.generate(input_features=feats, forced_decoder_ids=[(1, hi), (2, mc), (3, trn), (4, nts)], max_new_tokens=440)
            return tk.decode(out[0], skip_special_tokens=True).strip()
        return _loop("tara-mixedcode", sources, fn)
    return _wrap("tara-mixedcode", body)


@app.function(image=new_img, gpu="H100", volumes={"/vol": eval_vol, "/hf": hf_vol}, timeout=1200)
def bench_rumble(sources):
    def body():
        import torch
        from transformers import AutoModelForMultimodalLM, AutoProcessor
        mid = "Reson8/Rumble-2-Flash"
        proc = AutoProcessor.from_pretrained(mid)
        model = AutoModelForMultimodalLM.from_pretrained(mid, device_map="cuda:0", torch_dtype=torch.bfloat16)
        hf_vol.commit()

        def fn(x, path):
            inputs = proc.apply_transcription_request(audio=path, language="Hindi").to(model.device, dtype=model.dtype)
            with torch.inference_mode():
                out = model.generate(**inputs, max_new_tokens=512)
            return proc.decode(out[:, inputs["input_ids"].shape[-1]:], return_format="transcription_only")[0].strip()
        return _loop("rumble-2-flash", sources, fn)
    return _wrap("rumble-2-flash", body)


@app.function(image=new_img, gpu="H100", volumes={"/vol": eval_vol, "/hf": hf_vol}, timeout=1200)
def bench_nemotron(sources):
    def body():
        import torch
        from transformers import AutoModelForRNNT, AutoProcessor
        mid = "nvidia/nemotron-3.5-asr-streaming-0.6b"
        proc = AutoProcessor.from_pretrained(mid)
        model = AutoModelForRNNT.from_pretrained(mid, device_map="cuda:0")
        hf_vol.commit()
        sr = proc.feature_extractor.sampling_rate

        def fn(x, path):
            inputs = proc(x, sampling_rate=sr, language="hi-IN")
            inputs.to(model.device, dtype=model.dtype)
            with torch.inference_mode():
                out = model.generate(**inputs, return_dict_in_generate=True)
            t = proc.decode(out.sequences, skip_special_tokens=True)
            return (t[0] if isinstance(t, list) else t).strip()
        return _loop("nemotron-3.5-asr-0.6b", sources, fn)
    return _wrap("nemotron-3.5-asr-0.6b", body)


@app.local_entrypoint()
def main(only: str = ""):
    run_id = datetime.now().strftime("%Y%m%dT%H%M%S") + "_candidates"
    run_dir = HERE / "runs" / run_id
    (run_dir / "predictions").mkdir(parents=True, exist_ok=True)
    sources = json.loads((AR / "sources.json").read_text(encoding="utf-8"))["sources"]
    (run_dir / "config.json").write_text(json.dumps({"run_id": run_id, "gpu": "H100", "conditions": EVAL_CONDITIONS, "language": "Hindi / hi-IN / mixed-code (Tara)",
                                                    "models": ["Trelis/tara", "Reson8/Rumble-2-Flash", "nvidia/nemotron-3.5-asr-streaming-0.6b"]}, indent=2))
    log = (run_dir / "execution.log").open("a")
    fns = {"tara": bench_tara, "rumble": bench_rumble, "nemotron": bench_nemotron}
    calls = [f.spawn(sources) for k, f in fns.items() if not only or k in only.split(",")]
    for c in calls:
        try:
            res = c.get(timeout=1300)
        except Exception as e:
            res = {"tag": "?", "records": [], "error": repr(e)}
        line = f"{datetime.now(timezone.utc).isoformat()} {res['tag']}: {len(res['records'])} records; error: {(res['error'] or 'none')[-1500:]}"
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()
        if res["records"]:
            with (run_dir / "predictions" / f"{res['tag']}.jsonl").open("w", encoding="utf-8") as f:
                for r in res["records"]:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
