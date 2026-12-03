"""Telephone, noise and compression variants, made locally with the project's degradation code.

Uses research/audio_robustness/degrade.py unchanged: deterministic conditions seeded by the
condition name and the clip id, so the same clip and condition always give the same audio.
One condition per family is chosen for each clip by a hash of the clip id. A variant keeps its
parent's split group, so it can never land on the other side of a split.
"""

from __future__ import annotations

import hashlib
import importlib.util
import sys
from pathlib import Path

from . import audio
from .config import DEGRADE_PATH, Settings
from .store import Store

_module = None


def degrade_module():
    global _module
    if _module is None:
        spec = importlib.util.spec_from_file_location("callsense_degrade", DEGRADE_PATH)
        _module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = _module
        spec.loader.exec_module(_module)
    return _module


def choose_conditions(sample_id: str, families: dict[str, list[str]], available: set[str]) -> dict[str, str]:
    """One condition per family, picked by a stable hash of the sample id."""
    chosen = {}
    for family, conditions in sorted(families.items()):
        usable = [c for c in conditions if c in available]
        if usable:
            digest = int(hashlib.sha256(f"{sample_id}:{family}".encode()).hexdigest()[:8], 16)
            chosen[family] = usable[digest % len(usable)]
    return chosen


def make(sample: dict, settings: Settings, store: Store) -> list[dict]:
    """Create any missing variants for a sample that passed quality control. Returns the variant rows added."""
    degrade = degrade_module()
    wav = Path(sample["wav_path"])
    samples = audio.read_wav(wav)
    done = {v["condition"] for v in store.variants(sample["sample_id"])}
    added = []
    for family, condition in choose_conditions(sample["sample_id"], settings.variant_families, set(degrade.CONDITIONS)).items():
        if condition in done:
            continue
        out, info = degrade.CONDITIONS[condition](samples, sample["sample_id"])
        path = settings.dataset_dir / "variants" / condition / f"{sample['sample_id']}.wav"
        audio.write_wav(path, out)
        row = {"variant_id": f"{sample['sample_id']}--{condition}", "sample_id": sample["sample_id"], "family": family,
               "condition": condition, "path": str(path), "sha256": audio.sha256_file(path),
               "duration_seconds": round(len(out) / audio.SR, 3), "info": {**info, "tool": "research/audio_robustness/degrade.py"}}
        store.add_variant(row)
        added.append(row)
    return added
