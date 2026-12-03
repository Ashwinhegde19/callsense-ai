"""Audio helpers: 16 kHz mono PCM WAV conversion with ffmpeg, joining dialogue turns, checksums."""

from __future__ import annotations

import hashlib
import os
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

SR = 16_000


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_atomic(path: str | Path, data: bytes) -> None:
    """Write through a temporary file in the same folder, so a crash never leaves half a file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def decode_to_samples(data: bytes, suffix: str) -> np.ndarray:
    """Decode any audio ffmpeg can read to float32 mono at 16 kHz. The input bytes are not changed."""
    with tempfile.TemporaryDirectory() as tmp:
        source, target = Path(tmp) / f"in.{suffix}", Path(tmp) / "out.wav"
        source.write_bytes(data)
        result = subprocess.run(
            ["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", str(source), "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le", str(target)],
            capture_output=True, text=True)
        if result.returncode != 0 or not target.exists():
            raise ValueError(f"ffmpeg could not decode the audio: {result.stderr.strip()[:300]}")
        return read_wav(target)


def read_wav(path: str | Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wav:
        if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth()) != (SR, 1, 2):
            raise ValueError(f"{path}: expected 16 kHz mono 16-bit PCM")
        return np.frombuffer(wav.readframes(wav.getnframes()), dtype="<i2").astype(np.float32) / 32768.0


def wav_bytes(samples: np.ndarray) -> bytes:
    pcm = np.clip(np.round(samples * 32767.0), -32768, 32767).astype("<i2")
    import io

    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SR)
        wav.writeframes(pcm.tobytes())
    return buffer.getvalue()


def write_wav(path: str | Path, samples: np.ndarray) -> None:
    write_atomic(path, wav_bytes(samples))


def join(parts: list[np.ndarray], pauses_ms: list[int]) -> np.ndarray:
    """Join dialogue turns with silence between them. pauses_ms has one entry fewer than parts."""
    assert len(pauses_ms) == max(0, len(parts) - 1)
    pieces: list[np.ndarray] = []
    for index, part in enumerate(parts):
        pieces.append(part)
        if index < len(pauses_ms):
            pieces.append(np.zeros(SR * pauses_ms[index] // 1000, dtype=np.float32))
    return np.concatenate(pieces) if pieces else np.zeros(0, dtype=np.float32)


def stats(samples: np.ndarray) -> dict:
    """Peak, clipping and edge silence of a clip. Duration here matches inspect_audio (frames / rate)."""
    if len(samples) == 0:
        return {"duration_seconds": 0.0, "peak": 0.0, "clipped_fraction": 0.0, "leading_silence_s": 0.0, "trailing_silence_s": 0.0}
    magnitude = np.abs(samples)
    loud = np.flatnonzero(magnitude > 0.01)
    return {
        "duration_seconds": round(len(samples) / SR, 3),
        "peak": round(float(magnitude.max()), 4),
        "clipped_fraction": round(float(np.mean(magnitude >= 0.999)), 5),
        "leading_silence_s": round(float(loud[0] / SR), 2) if len(loud) else round(len(samples) / SR, 2),
        "trailing_silence_s": round(float((len(samples) - 1 - loud[-1]) / SR), 2) if len(loud) else round(len(samples) / SR, 2),
    }
