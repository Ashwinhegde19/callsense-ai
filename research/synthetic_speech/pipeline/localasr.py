"""Independent local speech recognition for the numeric cross-check.

Uses faster-whisper large-v3 (OpenAI weights, run on this machine), a different developer from
the Fish Audio recogniser, so the two together meet the protocol's machine-check rule for
synthetic clips. It uses no network and no request budget. Settings match the project's own
real-speech benchmark: no language hint, no prompt, beam 5.
"""

from __future__ import annotations

from pathlib import Path


class LocalAsrUnavailable(Exception):
    pass


class LocalAsr:
    def __init__(self, model: str, download_root: Path):
        self.model_name, self.download_root = model, Path(download_root)
        self._model = None

    def _load(self):
        if self._model is None:
            try:
                import faster_whisper
            except ImportError as error:
                raise LocalAsrUnavailable("faster-whisper is not installed (run with the project's .venv)") from error
            if not self.download_root.exists():
                raise LocalAsrUnavailable(f"{self.download_root} does not exist; the pipeline does not download weights")
            self._model = faster_whisper.WhisperModel(self.model_name, device="cpu", compute_type="int8",
                                                      download_root=str(self.download_root), local_files_only=True)
        return self._model

    def transcribe(self, wav_path: str | Path) -> str:
        from .audio import read_wav

        model = self._load()
        segments, _ = model.transcribe(read_wav(wav_path), task="transcribe", language=None, beam_size=5,
                                       temperature=[0.0, 0.2, 0.4, 0.6, 0.8, 1.0], condition_on_previous_text=False,
                                       vad_filter=False, word_timestamps=False)
        return "".join(segment.text for segment in segments).strip()

    @property
    def description(self) -> str:
        return f"faster-whisper {self.model_name} (CPU, int8, local)"
