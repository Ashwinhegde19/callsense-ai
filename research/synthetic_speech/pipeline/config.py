"""Settings for the daily synthetic speech pipeline. Standard library only.

Nothing here holds a credential. API keys are read from the environment at run time, by the
variable named in each provider's entry.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field, fields, replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
GEN_DIR = HERE.parent / "gen"
SCRIPTS_DIR = REPO / "scripts"
DEGRADE_PATH = REPO / "research" / "audio_robustness" / "degrade.py"

DATASET_SLUG = "synthetic-fish-s3-pro"
# Final-test sources reserved in docs/evaluation_protocol.md. The pipeline never reads or writes them.
RESERVED_SLUGS = ("coshe-eval", "vaani-benchmark-v1", "vaani", "indicvoices")
PROTECTED_FILES = ("manifests/final_test_locked.csv", "manifests/dev_eval.csv")

# The only statuses this pipeline may write. "verified", "double_checked" and "rejected" record a
# person's listening (docs/evaluation_protocol.md) and are never set by a machine.
MACHINE_STATUSES = ("unverified", "machine_checked")
HUMAN_STATUSES = ("verified", "double_checked", "rejected")


@dataclass(frozen=True)
class Quota:
    """Daily request budget for one provider. Failed attempts count."""

    daily_total: int = 1000
    daily_tts: int = 450
    daily_asr: int = 450
    daily_reserve: int = 100  # retries and anything else
    requests_per_minute: int = 15  # must stay below 20

    def __post_init__(self) -> None:
        if self.daily_tts + self.daily_asr + self.daily_reserve > self.daily_total:
            raise ValueError("pools add up to more than the daily total")
        if not 1 <= self.requests_per_minute < 20:
            raise ValueError("requests_per_minute must be between 1 and 19")

    def scaled_to(self, total: int) -> "Quota":
        """The same shares of a smaller daily total, for an account whose real limit is lower."""
        if total >= self.daily_total:
            return self
        total = max(0, total)
        tts = total * self.daily_tts // self.daily_total
        asr = total * self.daily_asr // self.daily_total
        return replace(self, daily_total=total, daily_tts=tts, daily_asr=asr, daily_reserve=total - tts - asr)


@dataclass(frozen=True)
class ProviderConfig:
    name: str
    api_key_env: str
    tts_model: str
    asr_model: str
    quota: Quota = field(default_factory=Quota)
    enabled: bool = True
    disabled_reason: str = ""


PROVIDERS: dict[str, ProviderConfig] = {
    "openrouter": ProviderConfig("openrouter", "OPENROUTER_API_KEY", "fish-audio/s3-pro:free", "fish-audio/transcribe-2-pro:free"),
    # Disabled 2026-12-03: Vercel's free credit needs a credit card on the team (HTTP 403 customer_verification_required).
    "vercel": ProviderConfig("vercel", "AI_GATEWAY_API_KEY", "fish-audio/s3-pro-free", "fish-audio/transcribe-2-pro", enabled=False,
                             disabled_reason="needs a credit card on the Vercel team; dropped by the project owner on 2026-12-03"),
}


@dataclass(frozen=True)
class Settings:
    provider: str = "openrouter"
    data_root: Path = field(default_factory=lambda: Path(os.environ.get("CALLSENSE_DATA_ROOT", REPO / "data")))
    dataset_slug: str = DATASET_SLUG
    intended_use: str = "asr_training"  # the licence gate checks this use; see licenses.json
    response_format: str = "mp3"  # self-describing, so the 16 kHz copy cannot be made at a wrong rate
    max_attempts: int = 3
    request_timeout_s: int = 120
    price_recheck_every: int = 25  # inference requests between catalogue price checks inside one run
    usage_settle_seconds: float = 20.0  # providers record usage a little after the response
    # Text planning
    seed: int = 20261203
    dialogue_share: float = 0.3  # of planned clips; the rest are single utterances
    max_clip_words: int = 70  # about 30 s of speech
    max_dialogue_turns: int = 6
    per_template_daily_cap: int = 12
    paces: tuple[str, ...] = ("slow", "normal", "normal", "normal", "fast")  # Fish <slow>/<fast> scoped tags; chosen per turn
    # Quality control (first values; to be tuned on pilot data)
    max_normalized_cer: float = 0.4  # on characters of non-number words, best of the two recognisers
    min_length_ratio: float = 0.4
    max_length_ratio: float = 1.8
    min_seconds_per_word: float = 0.15
    max_seconds_per_word: float = 1.2
    min_peak_amplitude: float = 0.02
    # Local cross-check
    local_asr_model: str = "large-v3"
    local_asr_dir: Path = field(default_factory=lambda: REPO / "models" / "faster-whisper")
    local_asr_enabled: bool = True
    # Variants: one condition per family for every passed clip, chosen from these by clip id
    variant_families: dict = field(default_factory=lambda: {
        "telephone": ["telephony_g711u", "telephony_gsm"],
        "noise": ["noise_pink_snr20_s0", "noise_pink_snr10_s0", "noise_white_snr20_s0", "noise_white_snr10_s0", "noise_pink_snr5_s0"],
        "compression": ["mp3_32k", "mp3_16k", "mp3_8k", "opus_24k", "opus_12k", "opus_6k"],
    })
    pilot_max_clips: int = 20
    pilot_dialogue_share: float = 0.1  # a 50-request day fits 20 clips only if few are dialogues
    pilot_max_dialogue_turns: int = 2
    dialogue_pause_ms: tuple[int, int] = (180, 420)

    @property
    def provider_config(self) -> ProviderConfig:
        return PROVIDERS[self.provider]

    @property
    def dataset_dir(self) -> Path:
        if self.dataset_slug in RESERVED_SLUGS:
            raise ValueError(f"{self.dataset_slug} is a reserved final-test source")
        return Path(self.data_root) / self.dataset_slug

    @property
    def db_path(self) -> Path:
        return self.dataset_dir / "state.sqlite3"

    @staticmethod
    def load(path: str | Path | None = None, **overrides) -> "Settings":
        """Defaults, then a JSON file of overrides, then keyword overrides."""
        values: dict = {}
        if path:
            values.update(json.loads(Path(path).read_text(encoding="utf-8")))
        values.update({k: v for k, v in overrides.items() if v is not None})
        known = {f.name for f in fields(Settings)}
        unknown = set(values) - known
        if unknown:
            raise ValueError(f"unknown settings: {sorted(unknown)}")
        for key in ("data_root", "local_asr_dir"):
            if key in values:
                values[key] = Path(values[key])
        for key in ("paces", "dialogue_pause_ms"):
            if key in values:
                values[key] = tuple(values[key])
        settings = Settings(**values)
        if settings.provider not in PROVIDERS:
            raise ValueError(f"unknown provider {settings.provider!r}; choose from {sorted(PROVIDERS)}")
        return settings
