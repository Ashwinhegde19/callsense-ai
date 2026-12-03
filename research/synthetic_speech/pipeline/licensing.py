"""The licence gate: no request is made for a use that licenses.json does not mark "cleared"."""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATUSES = ("cleared", "pending", "not_cleared")


class NotPermitted(Exception):
    pass


def load(path: str | Path | None = None) -> dict:
    registry = json.loads(Path(path or HERE / "licenses.json").read_text(encoding="utf-8"))
    for use, entry in registry["uses"].items():
        if entry["status"] not in STATUSES:
            raise ValueError(f"licenses.json: use {use!r} has unknown status {entry['status']!r}")
    return registry


def status(registry: dict, use: str) -> str:
    """Status of one use. A use that is not listed is not cleared."""
    return registry["uses"].get(use, {}).get("status", "not_cleared")


def require(registry: dict, provider: str, models: tuple[str, ...], use: str) -> None:
    """Raise NotPermitted unless every model is listed for the provider and the use is cleared."""
    listed = registry["models"].get(provider, [])
    missing = [model for model in models if model not in listed]
    if missing:
        raise NotPermitted(f"no licence record for {', '.join(missing)} on {provider}")
    found = status(registry, use)
    if found != "cleared":
        basis = registry["uses"].get(use, {}).get("basis", "no record")
        raise NotPermitted(f"use '{use}' is {found}: {basis}")


def sample_fields(registry: dict, use: str) -> dict:
    """Licence columns written on every sample at planning time."""
    evaluation = status(registry, "asr_evaluation")
    return {
        "license": registry["license_label"],
        "intended_use": use,
        "permission_status": evaluation,  # the protocol's column: may the project use the clip for evaluation
        "training_permission": status(registry, "asr_training"),
    }
