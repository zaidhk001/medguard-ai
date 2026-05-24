from __future__ import annotations

from typing import Any, Mapping

from .base import BaseMedGuardAdapter
from ..schemas import MedGuardInput


class ExampleClassifierAdapter(BaseMedGuardAdapter):
    """
    Example adapter for classifier-like model outputs.

    Expected raw payload keys are intentionally simple so another developer can
    copy this adapter and swap in their own model fields.
    """

    def normalize(self, raw_output: Mapping[str, Any], **context: Any) -> MedGuardInput:
        metadata = dict(context.pop("metadata", {}))
        metadata.update(context)
        return MedGuardInput(
            raw_response=str(
                raw_output.get("raw_response")
                or raw_output.get("raw_model_output")
                or raw_output.get("summary")
                or raw_output.get("label")
                or ""
            ),
            raw_model_output=raw_output.get("raw_model_output"),
            label=raw_output.get("label"),
            summary=raw_output.get("summary"),
            confidence=raw_output.get("confidence"),
            reliability=raw_output.get("reliability"),
            input_validity=raw_output.get("input_validity"),
            evidence_strength=raw_output.get("evidence_strength"),
            distribution_alignment=raw_output.get("distribution_alignment"),
            risk_level=raw_output.get("risk_level"),
            missing_context_flags=list(raw_output.get("missing_context_flags", [])),
            warnings=list(raw_output.get("warnings", [])),
            metadata=metadata,
            model_name=str(raw_output.get("model_name", "Classifier Model")),
        )
