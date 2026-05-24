from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from .schemas import MedGuardInput


@dataclass(frozen=True)
class MedGuardResult:
    traffic_light: str
    decision: str
    final_response: str
    reasons: list[str]
    warnings: list[str]
    guardrail_summary: str
    policy_name: str
    normalized_input: dict[str, Any]
    signal_snapshot: dict[str, Any]
    policy_details: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def build(
        cls,
        *,
        traffic_light: str,
        decision: str,
        final_response: str,
        reasons: list[str],
        warnings: list[str],
        guardrail_summary: str,
        policy_name: str,
        normalized_input: MedGuardInput,
        signal_snapshot: dict[str, Any],
        policy_details: dict[str, Any] | None = None,
    ) -> "MedGuardResult":
        return cls(
            traffic_light=traffic_light,
            decision=decision,
            final_response=final_response,
            reasons=list(dict.fromkeys(reasons)),
            warnings=list(dict.fromkeys(warnings)),
            guardrail_summary=guardrail_summary,
            policy_name=policy_name,
            normalized_input=normalized_input.to_dict(),
            signal_snapshot=signal_snapshot,
            policy_details=policy_details or {},
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
