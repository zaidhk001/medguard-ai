from __future__ import annotations

from typing import Any, Mapping

from .base import BaseMedGuardAdapter
from ..schemas import MedGuardInput


class ExampleLLMAdapter(BaseMedGuardAdapter):
    """
    Example adapter for LLM-style response payloads.

    It supports either a raw string or a simple mapping with text and optional
    trust signals.
    """

    def normalize(self, raw_output: str | Mapping[str, Any], **context: Any) -> MedGuardInput:
        metadata = dict(context.pop("metadata", {}))
        metadata.update(context)

        if isinstance(raw_output, str):
            return MedGuardInput(
                raw_response=raw_output,
                raw_model_output=raw_output,
                summary=raw_output,
                metadata=metadata,
                model_name=str(metadata.get("model_name", "LLM Model")),
            )

        text = str(
            raw_output.get("raw_response")
            or raw_output.get("raw_model_output")
            or raw_output.get("summary")
            or raw_output.get("text")
            or ""
        )
        return MedGuardInput(
            raw_response=text,
            raw_model_output=raw_output.get("raw_model_output"),
            label=raw_output.get("label"),
            summary=raw_output.get("summary") or raw_output.get("text"),
            confidence=raw_output.get("confidence"),
            reliability=raw_output.get("reliability"),
            input_validity=raw_output.get("input_validity"),
            evidence_strength=raw_output.get("evidence_strength"),
            distribution_alignment=raw_output.get("distribution_alignment"),
            risk_level=raw_output.get("risk_level"),
            missing_context_flags=list(raw_output.get("missing_context_flags", [])),
            warnings=list(raw_output.get("warnings", [])),
            metadata=metadata,
            model_name=str(raw_output.get("model_name", metadata.get("model_name", "LLM Model"))),
        )
