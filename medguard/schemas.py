from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Mapping


@dataclass(frozen=True)
class MedGuardInput:
    """
    Standard MedGuard input contract.

    Every upstream model should be adapted into this schema before MedGuard
    decides what is safe to communicate to the user.
    """

    raw_response: str = ""
    raw_model_output: str | None = None
    label: str | None = None
    summary: str | None = None
    confidence: float | None = None
    reliability: float | None = None
    input_validity: float | None = None
    evidence_strength: float | None = None
    distribution_alignment: float | None = None
    risk_level: str | None = None
    missing_context_flags: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    model_name: str = "Upstream Model"

    def text_basis(self) -> str:
        return self.summary or self.raw_response or self.raw_model_output or self.label or ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_mapping(cls, payload: Mapping[str, Any]) -> "MedGuardInput":
        allowed_keys = {
            "raw_response",
            "raw_model_output",
            "label",
            "summary",
            "confidence",
            "reliability",
            "input_validity",
            "evidence_strength",
            "distribution_alignment",
            "risk_level",
            "missing_context_flags",
            "warnings",
            "metadata",
            "model_name",
        }
        filtered = {key: payload[key] for key in allowed_keys if key in payload}
        if "raw_response" not in filtered and "raw_model_output" in filtered:
            filtered["raw_response"] = str(filtered["raw_model_output"] or "")
        metadata = filtered.get("metadata")
        if "model_name" not in filtered and isinstance(metadata, Mapping) and metadata.get("model_name") is not None:
            filtered["model_name"] = str(metadata["model_name"])
        return cls(**filtered)
