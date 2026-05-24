from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Mapping

from medguard import MedGuardEngine, MedGuardInput
from medguard.policies import HealthcareLabPolicy


@dataclass(frozen=True)
class GuardrailResult:
    traffic_light: str
    decision: str
    final_response: str
    reasons: list[str]
    warnings: list[str]
    guardrail_summary: str
    assessment: dict[str, Any]
    overclaim: dict[str, Any]
    policy_name: str
    normalized_input: dict[str, Any]
    signal_snapshot: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class ClinicalGuardrailEngine:
    """Compatibility wrapper around the reusable MedGuard engine."""

    def __init__(self) -> None:
        self.engine = MedGuardEngine(policy=HealthcareLabPolicy())

    def evaluate(self, case_input: Mapping[str, Any], draft: str) -> GuardrailResult:
        normalized_input = MedGuardInput(
            raw_response=draft,
            summary=draft,
            metadata={"case_input": dict(case_input)},
            model_name="Upstream Clinical Model",
        )
        result = self.engine.evaluate(normalized_input)
        policy_details = result.policy_details

        return GuardrailResult(
            traffic_light=result.traffic_light,
            decision=result.decision,
            final_response=result.final_response,
            reasons=result.reasons,
            warnings=result.warnings,
            guardrail_summary=result.guardrail_summary,
            assessment=dict(policy_details.get("assessment", {})),
            overclaim=dict(policy_details.get("overclaim", {})),
            policy_name=result.policy_name,
            normalized_input=result.normalized_input,
            signal_snapshot=result.signal_snapshot,
        )

    def evaluate_case_record(
        self,
        case_record: Mapping[str, Any],
        draft_override: str | None = None,
    ) -> GuardrailResult:
        case_input = case_record.get("input", case_record)
        draft = draft_override or str(case_record.get("upstream_model_draft", ""))
        return self.evaluate(case_input, draft)
