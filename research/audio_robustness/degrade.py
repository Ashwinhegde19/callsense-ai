"""Deterministic audio degradations for 16 kHz mono speech.

Each condition name maps to a function of (samples float32 in [-1, 1], clip_id) -> (samples, info).
Random conditions derive their seed from the condition seed and a CRC32 of the clip id, so the
same clip and condition always produce the same audio.
"""

from __future__ import annotations

import subprocess
import tempfile
import zlib
from pathlib import Path

try:
    import numpy as np
except ImportError:  # the local Modal entrypoint only needs condition names
    np = None

SR = 16000


def _rng(seed: int, clip_id: str) -> np.random.Generator:
    return np.random.default_rng([seed, zlib.crc32(clip_id.encode())])


def read_wav(path) -> np.ndarray:
    import wave
    with wave.open(str(path), "rb") as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (SR, 1, 2), path
        return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768.0


def write_wav(path, x: np.ndarray) -> None:
    import wave
    pcm = np.clip(np.round(x * 32767.0), -32768, 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def _ffmpeg_roundtrip(x: np.ndarray, encode_args: list[str], ext: str, prefilter: str | None = None) -> np.ndarray:
    """Encode with ffmpeg using encode_args into a file of type ext, then decode back to 16 kHz PCM."""
    with tempfile.TemporaryDirectory() as tmp:
        src, enc, dec = Path(tmp) / "in.wav", Path(tmp) / f"enc.{ext}", Path(tmp) / "out.wav"
        write_wav(src, x)
        cmd = ["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", str(src)]
        if prefilter:
            cmd += ["-af", prefilter]
        subprocess.run(cmd + encode_args + [str(enc)], check=True)
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", str(enc), "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le", str(dec)], check=True)
        y = read_wav(dec)
    # Codecs add priming delay/padding; trim or pad to the original length.
    if len(y) >= len(x):
        y = y[: len(x)]
    else:
        y = np.concatenate([y, np.zeros(len(x) - len(y), dtype=np.float32)])
    return y


TELEPHONE_BAND = "highpass=f=300,lowpass=f=3400"


def telephony(codec: str):
    def f(x, clip_id):
        if codec == "g711u":
            y = _ffmpeg_roundtrip(x, ["-ar", "8000", "-c:a", "pcm_mulaw"], "wav", TELEPHONE_BAND)
        elif codec == "gsm":
            y = _ffmpeg_roundtrip(x, ["-ar", "8000", "-ac", "1", "-c:a", "libgsm", "-f", "gsm"], "gsm", TELEPHONE_BAND)
        elif codec == "amrnb":
            y = _ffmpeg_roundtrip(x, ["-ar", "8000", "-ac", "1", "-c:a", "libopencore_amrnb", "-b:a", "12.2k"], "amr", TELEPHONE_BAND)
        else:
            raise ValueError(codec)
        return y, {"codec": codec, "band_hz": [300, 3400], "sample_rate_path": 8000}
    return f


def _pink(n: int, rng: np.random.Generator) -> np.ndarray:
    white = rng.standard_normal(n)
    spectrum = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(n)
    freqs[0] = freqs[1]
    pink = np.fft.irfft(spectrum / np.sqrt(freqs), n)
    return pink.astype(np.float32)


def noise(color: str, snr_db: float, seed: int):
    def f(x, clip_id):
        rng = _rng(seed, clip_id)
        n = rng.standard_normal(len(x)).astype(np.float32) if color == "white" else _pink(len(x), rng)
        p_sig = float(np.mean(x.astype(np.float64) ** 2))
        p_noise = float(np.mean(n.astype(np.float64) ** 2))
        n = n * np.sqrt(p_sig / (p_noise * 10 ** (snr_db / 10)))
        y = x + n
        peak = float(np.max(np.abs(y)))
        scale = 0.99 / peak if peak > 0.99 else 1.0  # avoid clipping on write; SNR is unchanged
        return (y * scale).astype(np.float32), {"color": color, "snr_db": snr_db, "seed": seed, "snr_reference": "whole-clip RMS incl. silence", "rescaled": scale != 1.0}
    return f


def clipping(threshold: float):
    def f(x, clip_id):
        peak = float(np.max(np.abs(x))) or 1.0
        t = threshold * peak
        y = np.clip(x, -t, t) / threshold  # overdriven gain: restore original peak level
        frac = float(np.mean(np.abs(x) >= t))
        return y.astype(np.float32), {"threshold_fraction_of_peak": threshold, "fraction_samples_clipped": round(frac, 5)}
    return f


def compression(codec: str, kbps: int):
    def f(x, clip_id):
        if codec == "mp3":
            y = _ffmpeg_roundtrip(x, ["-c:a", "libmp3lame", "-b:a", f"{kbps}k"], "mp3")
        elif codec == "opus":
            y = _ffmpeg_roundtrip(x, ["-c:a", "libopus", "-b:a", f"{kbps}k", "-application", "voip"], "ogg")
        else:
            raise ValueError(codec)
        return y, {"codec": codec, "bitrate_kbps": kbps}
    return f


def packet_loss(rate: float, seed: int, frame_ms: int = 20):
    def f(x, clip_id):
        rng = _rng(seed, clip_id)
        frame = SR * frame_ms // 1000
        n_frames = int(np.ceil(len(x) / frame))
        lost = rng.random(n_frames) < rate
        y = x.copy()
        for i in np.flatnonzero(lost):
            y[i * frame:(i + 1) * frame] = 0.0
        return y, {"loss_rate": rate, "seed": seed, "frame_ms": frame_ms, "concealment": "zero-fill", "frames": n_frames, "frames_lost": int(lost.sum())}
    return f


def build_conditions() -> dict:
    c = {"clean": lambda x, clip_id: (x, {})}
    for codec in ("g711u", "gsm"):  # AMR-NB dropped: libopencore_amrnb not available in the ffmpeg build
        c[f"telephony_{codec}"] = telephony(codec)
    for color in ("white", "pink"):
        for snr in (20, 10, 5, 0):
            for seed in (0, 1, 2):
                c[f"noise_{color}_snr{snr}_s{seed}"] = noise(color, snr, seed)
    for t in (0.3, 0.1, 0.05):
        c[f"clip_{t:g}"] = clipping(t)
    for kbps in (64, 32, 16, 8):
        c[f"mp3_{kbps}k"] = compression("mp3", kbps)
    for kbps in (24, 12, 6):
        c[f"opus_{kbps}k"] = compression("opus", kbps)
    for rate in (0.05, 0.1, 0.2, 0.3):
        for seed in (0, 1, 2):
            c[f"loss_{int(rate * 100)}pct_s{seed}"] = packet_loss(rate, seed)
    return c


CONDITIONS = build_conditions()
# Legacy condition from synthetic batch 1: existing files, synthetic clips only.
LEGACY = "legacy_batch1_phone_noise"


def family(condition: str) -> str:
    if condition == "clean":
        return "clean"
    if condition == LEGACY:
        return "legacy"
    return {"telephony": "telephony", "noise": "noise", "clip": "clipping", "mp3": "compression", "opus": "compression", "loss": "packet_loss"}[condition.split("_")[0]]


def severity(condition: str) -> str:
    """Condition name without the seed suffix, for aggregating over seeds."""
    parts = condition.split("_")
    return "_".join(parts[:-1]) if parts[-1].startswith("s") and parts[-1][1:].isdigit() else condition
