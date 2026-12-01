"""TTS bake-off for realistic Hinglish money talk: Indic Parler-TTS vs VoxCPM2 vs Chatterbox Multilingual V3.

Each model speaks the 20 sentences in bakeoff_sentences.csv with 2 voices. Every clip is resampled to
16 kHz mono and transcribed by Tara (Trelis/tara) and Nemotron 3.5 ASR to check the intended amounts survive.
Usage (from research/synthetic_speech): modal run tts_bakeoff.py
"""

import csv
import io
import json
import subprocess
import time
import traceback
from datetime import datetime
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
_CSV = HERE / "bakeoff_sentences.csv"
SENTENCES = list(csv.DictReader(_CSV.open(encoding="utf-8"))) if _CSV.exists() else []  # containers get sentences as an argument

base = modal.Image.debian_slim(python_version="3.11").apt_install("ffmpeg", "git").env({"HF_HOME": "/hf", "HF_HUB_ENABLE_HF_TRANSFER": "1"})
parler_img = base.pip_install("git+https://github.com/huggingface/parler-tts.git", "soundfile", "huggingface_hub[hf_transfer]").pip_install("protobuf>=5.29,<6")
voxcpm_img = base.pip_install("voxcpm", "soundfile", "huggingface_hub[hf_transfer]")
chatter_img = base.pip_install("chatterbox-tts", "soundfile", "huggingface_hub[hf_transfer]")
tara_img = base.pip_install("torch==2.5.1", "transformers==4.46.3", "numpy==1.26.4", "soundfile", "huggingface_hub[hf_transfer]")
nemo_img = base.pip_install("torch", "numpy", "librosa", "soundfile", "huggingface_hub[hf_transfer]", "accelerate").pip_install(
    "git+https://github.com/huggingface/transformers.git")

app = modal.App("callsense-tts-bakeoff")
vol = modal.Volume.from_name("callsense-tts-bakeoff", create_if_missing=True)
hf_vol = modal.Volume.from_name("callsense-hf-cache", create_if_missing=True)
SECRETS = [modal.Secret.from_name("huggingface")]

VOICES = {
    "parler": [
        ("rohit", "Rohit's voice is natural and conversational, at a moderate speed, with a close recording and very little background noise."),
        ("divya", "Divya's voice is expressive and slightly fast, speaking casually, with a close recording and very little background noise."),
    ],
    "voxcpm": [
        ("male30", "(An Indian man in his thirties, casual conversational Hinglish, moderate pace)"),
        ("female25", "(A young Indian woman, friendly call-centre tone, slightly fast)"),
    ],
    "chatterbox": [("default", None), ("expressive", "exaggeration=0.7")],
}


def _to16k(wav, sr, out_path):
    import numpy as np
    import soundfile as sf
    buf = io.BytesIO()
    sf.write(buf, np.asarray(wav, dtype="float32").squeeze(), sr, format="WAV")
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", "pipe:0", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(out_path)],
                   input=buf.getvalue(), check=True)


def _run(model_name, synth, sentences):
    out = Path(f"/out/{model_name}")
    out.mkdir(parents=True, exist_ok=True)
    recs = []
    for voice, desc in VOICES[model_name]:
        for s in sentences:
            p = out / f"{s['case_id']}_{voice}.wav"
            t = time.perf_counter()
            try:
                wav, sr = synth(s["text"], voice, desc)
                _to16k(wav, sr, p)
                recs.append({"model": model_name, "voice": voice, "case_id": s["case_id"], "path": str(p), "seconds": round(time.perf_counter() - t, 2), "error": None})
            except Exception:
                recs.append({"model": model_name, "voice": voice, "case_id": s["case_id"], "path": None, "error": traceback.format_exc()[-800:]})
    vol.commit()
    return recs


@app.function(image=parler_img, gpu="A10G", volumes={"/out": vol, "/hf": hf_vol}, secrets=SECRETS, timeout=1200)
def tts_parler(sentences):
    import torch
    from parler_tts import ParlerTTSForConditionalGeneration
    from transformers import AutoTokenizer
    model = ParlerTTSForConditionalGeneration.from_pretrained("ai4bharat/indic-parler-tts").to("cuda")
    tok = AutoTokenizer.from_pretrained("ai4bharat/indic-parler-tts")
    dtok = AutoTokenizer.from_pretrained(model.config.text_encoder._name_or_path)

    def synth(text, voice, desc):
        d = dtok(desc, return_tensors="pt").to("cuda")
        p = tok(text, return_tensors="pt").to("cuda")
        g = model.generate(input_ids=d.input_ids, attention_mask=d.attention_mask, prompt_input_ids=p.input_ids, prompt_attention_mask=p.attention_mask)
        return g.cpu().numpy().squeeze(), model.config.sampling_rate
    torch.manual_seed(0)
    return _run("parler", synth, sentences)


@app.function(image=voxcpm_img, gpu="A10G", volumes={"/out": vol, "/hf": hf_vol}, secrets=SECRETS, timeout=1200)
def tts_voxcpm(sentences):
    from voxcpm import VoxCPM
    model = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False)

    def synth(text, voice, desc):
        return model.generate(text=desc + text, cfg_value=2.0, inference_timesteps=10), model.tts_model.sample_rate
    return _run("voxcpm", synth, sentences)


@app.function(image=chatter_img, gpu="A10G", volumes={"/out": vol, "/hf": hf_vol}, secrets=SECRETS, timeout=1200)
def tts_chatterbox(sentences):
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    model = ChatterboxMultilingualTTS.from_pretrained(device="cuda")  # pip release has no t3_model argument

    def synth(text, voice, desc):
        kw = {"exaggeration": 0.7} if desc else {}
        return model.generate(text, language_id="hi", **kw).cpu().numpy(), model.sr
    return _run("chatterbox", synth, sentences)


def _read16k(path):
    import numpy as np
    import soundfile as sf
    x, sr = sf.read(path, dtype="float32")
    assert sr == 16000
    return x


@app.function(image=tara_img, gpu="A10G", volumes={"/out": vol, "/hf": hf_vol}, timeout=1200)
def asr_tara(paths):
    import torch
    from transformers import WhisperForConditionalGeneration, WhisperProcessor
    vol.reload()
    proc = WhisperProcessor.from_pretrained("Trelis/tara")
    model = WhisperForConditionalGeneration.from_pretrained("Trelis/tara", torch_dtype=torch.bfloat16).to("cuda").eval()
    tk = proc.tokenizer
    ids = [(i + 1, tk.convert_tokens_to_ids(t)) for i, t in enumerate(("<|hi|>", "<|mixedcode|>", "<|transcribe|>", "<|notimestamps|>"))]
    out = {}
    for p in paths:
        f = proc(_read16k(p), sampling_rate=16000, return_tensors="pt").input_features.to("cuda", torch.bfloat16)
        with torch.inference_mode():
            g = model.generate(input_features=f, forced_decoder_ids=ids, max_new_tokens=440)
        out[p] = tk.decode(g[0], skip_special_tokens=True).strip()
    return out


@app.function(image=nemo_img, gpu="A10G", volumes={"/out": vol, "/hf": hf_vol}, timeout=1200)
def asr_nemotron(paths):
    import torch
    from transformers import AutoModelForRNNT, AutoProcessor
    vol.reload()
    mid = "nvidia/nemotron-3.5-asr-streaming-0.6b"
    proc = AutoProcessor.from_pretrained(mid)
    model = AutoModelForRNNT.from_pretrained(mid, device_map="cuda:0")
    out = {}
    for p in paths:
        inputs = proc(_read16k(p), sampling_rate=16000, language="hi-IN")
        inputs.to(model.device, dtype=model.dtype)
        with torch.inference_mode():
            g = model.generate(**inputs, return_dict_in_generate=True)
        t = proc.decode(g.sequences, skip_special_tokens=True)
        out[p] = (t[0] if isinstance(t, list) else t).strip()
    return out


@app.local_entrypoint()
def main(only: str = "parler,voxcpm,chatterbox"):
    run_id = datetime.now().strftime("%Y%m%dT%H%M%S") + "_bakeoff"
    run_dir = HERE / "runs" / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    fns = {"parler": tts_parler, "voxcpm": tts_voxcpm, "chatterbox": tts_chatterbox}
    calls = {k: f.spawn(SENTENCES) for k, f in fns.items() if k in only.split(",")}
    recs = []
    for name, c in calls.items():
        try:
            r = c.get(timeout=1300)
            recs += r
            print(f"{name}: {sum(x['error'] is None for x in r)}/{len(r)} clips; first error: {next((x['error'] for x in r if x['error']), None)}", flush=True)
        except Exception as e:
            print(f"{name}: FAILED {str(e)[-1500:]}", flush=True)
    good = [r["path"] for r in recs if r["path"]]
    print(f"transcribing {len(good)} clips with Tara and Nemotron", flush=True)
    asr = {}
    for name, fn in (("tara", asr_tara), ("nemotron", asr_nemotron)):
        try:
            asr[name] = fn.spawn(good)
        except Exception as e:
            print(f"{name} spawn failed: {e}")
    texts = {}
    for name, c in asr.items():
        try:
            texts[name] = c.get(timeout=1300)
            print(f"{name}: {len(texts[name])} transcripts", flush=True)
        except Exception as e:
            print(f"{name}: ASR FAILED {str(e)[-1500:]}", flush=True)
    for r in recs:
        for name, t in texts.items():
            r[f"asr_{name}"] = t.get(r["path"]) if r["path"] else None
    (run_dir / "clips.json").write_text(json.dumps(recs, ensure_ascii=False, indent=1), encoding="utf-8")
    print("wrote", run_dir / "clips.json")
