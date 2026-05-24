from __future__ import annotations

from typing import Any, Mapping, Protocol

from .policies.generic_policy import GenericPolicy
from .result_types import MedGuardResult
from .schemas import MedGuardInput


class PolicyProtocol(Protocol):
    name: str

    def evaluate(self, normalized_input: MedGuardInput) -> MedGuardResult:
        ...


class AdapterProtocol(Protocol):
    def normalize(self, raw_output: Any, **context: Any) -> MedGuardInput:
        ...


class MedGuardEngine:
    """Generic runtime governance engine for normalized model outputs."""

    def __init__(self, policy: PolicyProtocol | None = None) -> None:
        self.policy = policy or GenericPolicy()

    def evaluate(self, normalized_input: MedGuardInput | Mapping[str, Any]) -> MedGuardResult:
        if isinstance(normalized_input, MedGuardInput):
            payload = normalized_input
        else:
            payload = MedGuardInput.from_mapping(normalized_input)
        return self.policy.evaluate(payload)

    def evaluate_with_adapter(
        self,
        raw_output: Any,
        adapter: AdapterProtocol,
        **context: Any,
    ) -> MedGuardResult:
        normalized = adapter.normalize(raw_output, **context)
        return self.evaluate(normalized)
