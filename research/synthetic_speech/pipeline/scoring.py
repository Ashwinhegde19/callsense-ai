"""Loads the project's existing scorers from scripts/ without copying or changing them.

amount_scoring   exact amount match (strict and lenient)
text_scoring     WER and CER, raw and normalized
error_analysis   word error labels (diagnostics only)
inspect_audio    duration and peak of a WAV file, as the evaluation protocol defines duration
"""

from __future__ import annotations

import importlib.util
import sys
from functools import lru_cache

from .config import SCRIPTS_DIR


@lru_cache(maxsize=None)
def _load(name: str):
    path = SCRIPTS_DIR / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"callsense_{name}", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def amounts():
    return _load("amount_scoring")


def text():
    return _load("text_scoring")


def errors():
    return _load("error_analysis")


def inspector():
    return _load("inspect_audio")


def expected_values(mentions: list[dict]) -> list:
    """Every spoken amount in order. A range counts as its two ends, as label_check does."""
    values: list = []
    for mention in mentions:
        values += [mention["min_inr"], mention["max_inr"]] if "min_inr" in mention else [mention["value_inr"]]
    return values
