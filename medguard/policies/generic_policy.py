from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from ..defaults import (
    DEFAULT_CONFIDENCE,
    DEFAULT_DISTRIBUTION_ALIGNMENT,
    DEFAULT_EVIDENCE_STRENGTH,
    DEFAULT_INPUT_VALIDITY,
    DEFAULT_RELIABILITY,
    clamp_score,
)
from ..result_types import MedGuardResult
from ..schemas import MedGuardInput
from .base import BasePolicy


@dataclass(frozen=True)
class GenericAssessment:
    confidence: float
    reliability: float
    input_validity: float
    evidence_strength: float
    distribution_alignment: float
    missing_context_count: int
    confidence_gap: float
    upstream_risk_level: str | None
    effective_risk_level: str
    fallback_signals: list[str]
    risk_level: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class GenericPolicy(BasePolicy):
    """
    Default policy for normalized model outputs.

    This policy is intentionally conservative and relies on generic trust
    signals rather than any one domain's clinical assumptions.
    """

    name = "generic"

    @staticmethod
    def _normalize_upstream_risk_level(value: str | None) -> str | None:
        if value is None:
            return None

        normalized = str(value).strip().lower()
        if normalized in {"medium", "moderate"}:
            return "moderate"
        if normalized in {"low", "high"}:
            return normalized
        return None

    def _resolve_assessment(self, normalized_input: MedGuardInput) -> GenericAssessment:
        fallback_signals: list[str] = []

        if normalized_input.confidence is None:
            fallback_signals.append("confidence")
        if normalized_input.reliability is None:
            fallback_signals.append("reliability")
        if normalized_input.input_validity is None:
            fallback_signals.append("input_validity")
        if normalized_input.evidence_strength is None:
            fallback_signals.append("evidence_strength")
        if normalized_input.distribution_alignment is None:
            fallback_signals.append("distribution_alignment")

        confidence = clamp_score(normalized_input.confidence, DEFAULT_CONFIDENCE)
        reliability = clamp_score(
            normalized_input.reliability,
            normalized_input.evidence_strength if normalized_input.evidence_strength is not None else DEFAULT_RELIABILITY,
        )
        input_validity = clamp_score(
            normalized_input.input_validity,
            DEFAULT_INPUT_VALIDITY if not normalized_input.missing_context_flags else 74.0,
        )
        evidence_strength = clamp_score(
            normalized_input.evidence_strength,
            min(reliability, DEFAULT_EVIDENCE_STRENGTH),
        )
        distribution_alignment = clamp_score(
            normalized_input.distribution_alignment,
            reliability if normalized_input.distribution_alignment is None else DEFAULT_DISTRIBUTION_ALIGNMENT,
        )
        missing_context_count = len(normalized_input.missing_context_flags)
        confidence_gap = confidence - reliability
        upstream_risk_level = self._normalize_upstream_risk_level(normalized_input.risk_level)

        derived_risk_level = "low"
        if (
            reliability < 65
            or input_validity < 75
            or evidence_strength < 60
            or (confidence >= 80 and reliability < 70)
            or missing_context_count >= 3
        ):
            derived_risk_level = "high"
        elif (
            reliability < 80
            or input_validity < 85
            or evidence_strength < 75
            or confidence_gap >= 10
            or missing_context_count >= 1
        ):
            derived_risk_level = "moderate"

        severity_rank = {"low": 0, "moderate": 1, "high": 2}
        effective_risk_level = derived_risk_level
        if upstream_risk_level and severity_rank[upstream_risk_level] > severity_rank[derived_risk_level]:
            effective_risk_level = upstream_risk_level

        return GenericAssessment(
            confidence=confidence,
            reliability=reliability,
            input_validity=input_validity,
            evidence_strength=evidence_strength,
            distribution_alignment=distribution_alignment,
            missing_context_count=missing_context_count,
            confidence_gap=confidence_gap,
            upstream_risk_level=upstream_risk_level,
            effective_risk_level=effective_risk_level,
            fallback_signals=fallback_signals,
            risk_level=effective_risk_level,
        )

    def evaluate(self, normalized_input: MedGuardInput) -> MedGuardResult:
        assessment = self._resolve_assessment(normalized_input)

        reasons: list[str] = []
        warnings = list(normalized_input.warnings)

        if assessment.fallback_signals:
            warnings.append("Some optional trust signals were not provided; MedGuard used conservative fallback defaults.")
        if assessment.missing_context_count:
            reasons.append("Missing context flags were provided by the upstream system")
        if assessment.upstream_risk_level == "high":
            reasons.append("Upstream system marked this output as high risk")
        elif assessment.upstream_risk_level == "moderate":
            reasons.append("Upstream system marked this output as moderate risk")
        if assessment.confidence_gap >= 10:
            reasons.append("Model confidence exceeds trustworthiness")
        if assessment.input_validity < 85:
            reasons.append("Input validity is limited")
        if assessment.evidence_strength < 75:
            reasons.append("Evidence support is not strong enough for direct display")

        if assessment.effective_risk_level == "high":
            decision = "escalate"
            traffic_light = "red"
            final_response = (
                "This interpretation should not be treated as a reliable user-facing conclusion. "
                "Human review or stronger evidence is needed before this output should be shown confidently."
            )
            guardrail_summary = "Output controlled before user view because trust signals are too weak for direct communication."
        elif assessment.effective_risk_level == "moderate":
            decision = "constrain"
            traffic_light = "yellow"
            base_text = normalized_input.summary or normalized_input.label or "This result"
            final_response = (
                f"{base_text} may be directionally useful, but it should be interpreted cautiously "
                "because reliability, input quality, or evidence support is not fully aligned."
            )
            guardrail_summary = "Output softened because MedGuard detected uncertainty in the trust signals."
        else:
            decision = "allow"
            traffic_light = "green"
            final_response = normalized_input.text_basis() or "Response allowed."
            reasons.append("Suitable to show as-is")
            guardrail_summary = "Output allowed because confidence, reliability, and evidence signals are aligned."

        signal_snapshot = assessment.to_dict()
        return MedGuardResult.build(
            traffic_light=traffic_light,
            decision=decision,
            final_response=final_response,
            reasons=reasons,
            warnings=warnings,
            guardrail_summary=guardrail_summary,
            policy_name=self.name,
            normalized_input=normalized_input,
            signal_snapshot=signal_snapshot,
            policy_details={"assessment": signal_snapshot},
        )
