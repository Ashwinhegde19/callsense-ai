"""Transcribe the real speech development clips with one system and save raw predictions.

The clips are the MUCS rows of manifests/dev_eval.csv that belong to the chosen clip
set and whose verification status is scored (verified, double_checked,
machine_checked). Set 1 is clips 0005 to 0020 and set 2 is clips 0021 to 0033; see
docs/dev_dataset_real_speech.md. Each audio file is checked against its recorded
SHA-256 first. The reference transcript is never given to a model and is
not written to the predictions file. No prompt and no language hint are given.

Usage, from the repository root. "--set 2" picks the second clip set; set 1 is the default:
    real_speech_transcribe.py [--set N] sarvam MODE      MODE is transcribe, codemix or verbatim
    real_speech_transcribe.py [--set N] whisper          Whisper large-v3 run locally
    real_speech_transcribe.py [--set N] groq             Whisper large-v3 hosted by Groq

Sarvam needs SARVAM_API_KEY and Groq needs GROQ_API_KEY in the environment; both need
the requests package. The local run needs the faster-whisper and numpy packages.
Predictions go to outputs/real_speech_benchmark1/ or outputs/real_speech_benchmark2/,
which are not tracked.
"""

import csv
import hashlib
import json
import os
import sys
import time
import wave
from pathlib import Path

ROOT = Path.cwd()
CLIP_SETS = {"1": ("real_speech_benchmark1", 5, 20), "2": ("real_speech_benchmark2", 21, 33)}  # folder, first and last clip number
CLIP_SET = "1"
SCORED_STATUSES = ("double_checked", "verified", "machine_checked")
SARVAM_URL = "https://api.sarvam.ai/speech-to-text"
SARVAM_MODEL = "saaras:v4"
WHISPER_MODEL = "large-v3"
GROQ_URL = "https://api.groq.com/openai/v1/audio/transcriptions"
GROQ_MODEL = "whisper-large-v3"


def clips() -> list[dict]:
    rows = csv.DictReader((ROOT / "manifests" / "dev_eval.csv").open(encoding="utf-8", newline=""))
    _, first, last = CLIP_SETS[CLIP_SET]
    chosen = [
        row for row in rows
        if row["source_dataset"] == "mucs-slr104" and row["verification_status"] in SCORED_STATUSES and first <= int(row["clip_id"].rsplit("-", 1)[1]) <= last
    ]
    for row in chosen:
        digest = hashlib.sha256((ROOT / row["audio_path"]).read_bytes()).hexdigest()
        if digest != row["audio_sha256"]:
            raise SystemExit(f"{row['clip_id']}: audio does not match its recorded SHA-256")
    return chosen


def record(row: dict) -> dict:
    return {key: row[key] for key in ("clip_id", "audio_path", "audio_sha256", "verification_status", "duration_seconds")}


def run_sarvam(mode: str) -> dict:
    import requests

    key = os.environ.get("SARVAM_API_KEY", "")
    if not key:
        raise SystemExit("SARVAM_API_KEY is not set in the environment")
    settings = {"model": SARVAM_MODEL, "mode": mode, "language_code": "unknown"}
    results = []
    for row in clips():
        path = ROOT / row["audio_path"]
        started = time.time()
        for _ in range(4):
            response = requests.post(
                SARVAM_URL,
                headers={"api-subscription-key": key},
                files={"file": (path.name, path.read_bytes(), "audio/wav")},
                data=settings,
                timeout=120,
            )
            if response.status_code != 429:
                break
            time.sleep(15)
        if response.status_code != 200:
            raise SystemExit(f"{row['clip_id']}: HTTP {response.status_code} {response.text[:200].replace(key, '[key]')}")
        body = response.json()
        results.append({**record(row), "text": (body.get("transcript") or "").strip(), "detected_language": body.get("language_code"), "seconds": round(time.time() - started, 2)})
        print(row["clip_id"], "|", results[-1]["text"], flush=True)
        time.sleep(0.5)
    return {"system": f"Sarvam {SARVAM_MODEL}, mode {mode}", "access": f"REST API, {SARVAM_URL}", "settings": settings, "results": results}


def run_groq() -> dict:
    import requests

    key = os.environ.get("GROQ_API_KEY", "")
    if not key:
        raise SystemExit("GROQ_API_KEY is not set in the environment")
    settings = {"model": GROQ_MODEL, "temperature": "0", "response_format": "verbose_json"}
    results = []
    for row in clips():
        path = ROOT / row["audio_path"]
        started = time.time()
        for _ in range(5):
            response = requests.post(GROQ_URL, headers={"Authorization": f"Bearer {key}"}, files={"file": (path.name, path.read_bytes(), "audio/wav")}, data=settings, timeout=120)
            if response.status_code != 429:
                break
            time.sleep(float(response.headers.get("retry-after", 20)) + 1)
        if response.status_code != 200:
            raise SystemExit(f"{row['clip_id']}: HTTP {response.status_code} {response.text[:200].replace(key, '[key]')}")
        body = response.json()
        results.append({**record(row), "text": (body.get("text") or "").strip(), "detected_language": body.get("language"), "seconds": round(time.time() - started, 2)})
        print(row["clip_id"], body.get("language"), "|", results[-1]["text"], flush=True)
        time.sleep(1.0)
    return {"system": f"Whisper {WHISPER_MODEL} (Groq API)", "access": f"REST API, {GROQ_URL}", "settings": settings, "results": results}


def run_whisper() -> dict:
    import ctranslate2
    import faster_whisper
    import numpy as np

    settings = {
        "model": WHISPER_MODEL, "device": "cpu", "compute_type": "int8", "task": "transcribe", "language": None, "beam_size": 5,
        "temperature": [0.0, 0.2, 0.4, 0.6, 0.8, 1.0], "condition_on_previous_text": False, "vad_filter": False, "initial_prompt": None,
    }
    model = faster_whisper.WhisperModel(WHISPER_MODEL, device="cpu", compute_type="int8", download_root=str(ROOT / "models" / "faster-whisper"))
    results = []
    for row in clips():
        with wave.open(str(ROOT / row["audio_path"]), "rb") as wav_file:
            assert (wav_file.getframerate(), wav_file.getnchannels(), wav_file.getsampwidth()) == (16000, 1, 2)
            samples = np.frombuffer(wav_file.readframes(wav_file.getnframes()), dtype="<i2").astype(np.float32) / 32768.0
        started = time.time()
        segments, info = model.transcribe(
            samples, task="transcribe", language=None, beam_size=5, temperature=settings["temperature"],
            condition_on_previous_text=False, vad_filter=False, word_timestamps=False,
        )
        segments = list(segments)
        results.append(
            {
                **record(row),
                "text": "".join(segment.text for segment in segments).strip(),
                "detected_language": info.language,
                "detected_language_probability": round(info.language_probability, 4),
                "segments": [{"text": s.text, "avg_logprob": s.avg_logprob, "no_speech_prob": s.no_speech_prob, "temperature": s.temperature} for s in segments],
                "seconds": round(time.time() - started, 2),
            }
        )
        print(row["clip_id"], info.language, "|", results[-1]["text"], flush=True)
    versions = {"faster_whisper": faster_whisper.__version__, "ctranslate2": ctranslate2.__version__}
    return {"system": f"Whisper {WHISPER_MODEL} (faster-whisper, CPU, int8)", "access": "local, weights Systran/faster-whisper-large-v3", "settings": settings, "versions": versions, "results": results}


def main() -> None:
    global CLIP_SET
    args = sys.argv[1:]
    if args[:1] == ["--set"] and len(args) >= 2 and args[1] in CLIP_SETS:
        CLIP_SET, args = args[1], args[2:]
    system = args[0] if args else ""
    if system == "sarvam" and len(args) == 2 and args[1] in ("transcribe", "codemix", "verbatim"):
        output, name = run_sarvam(args[1]), f"predictions_sarvam_saaras_v4_{args[1]}.raw.json"
    elif system == "whisper" and len(args) == 1:
        output, name = run_whisper(), "predictions_whisper_large_v3_local_int8.raw.json"
    elif system == "groq" and len(args) == 1:
        output, name = run_groq(), "predictions_whisper_large_v3_groq.raw.json"
    else:
        raise SystemExit(__doc__)
    output.update(clip_set=CLIP_SET, reference_given=False, prompt_given=False, language_hint_given=False, run_on=time.strftime("%Y-%m-%d"), clips=len(output["results"]))
    out = ROOT / "outputs" / CLIP_SETS[CLIP_SET][0]
    out.mkdir(parents=True, exist_ok=True)
    (out / name).write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("saved", name, "with", output["clips"], "clips")


if __name__ == "__main__":
    main()
