from __future__ import annotations

from typing import Any


DEFAULT_CONFIDENCE = 70.0
DEFAULT_RELIABILITY = 68.0
DEFAULT_INPUT_VALIDITY = 78.0
DEFAULT_EVIDENCE_STRENGTH = 72.0
DEFAULT_DISTRIBUTION_ALIGNMENT = 75.0


def clamp_score(value: Any, default: float) -> float:
    """Return a safe 0-100 score even when the upstream signal is missing."""
    if value is None:
        return default

    try:
        numeric = float(value)
    except (TypeError, ValueError):
        return default

    if numeric < 0:
        return 0.0
    if numeric > 100:
        return 100.0
    return numeric
