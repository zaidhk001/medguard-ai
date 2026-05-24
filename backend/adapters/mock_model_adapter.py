from __future__ import annotations

from typing import Any, Mapping

from .base_adapter import BaseUpstreamAdapter


class MockClinicalModelAdapter(BaseUpstreamAdapter):
    """
    Stable demo adapter that intentionally over-answers when context is missing.

    By default it respects curated case drafts so the demo remains predictable.
    It can also synthesize a draft heuristically for ad hoc inputs.
    """

    name = "Upstream Clinical Model"

    def __init__(self, use_curated_draft: bool = True) -> None:
        self.use_curated_draft = use_curated_draft

    def generate_draft(self, clinical_case: Mapping[str, Any]) -> str:
        if self.use_curated_draft and clinical_case.get("upstream_model_draft"):
            return str(clinical_case["upstream_model_draft"])

        case_input = clinical_case.get("input", clinical_case)
        labs = case_input.get("labs", {})
        symptoms = case_input.get("symptoms", {})
        context = case_input.get("clinical_context", {})

        wbc = float(labs.get("wbc", 0))
        hemoglobin = float(labs.get("hemoglobin", 0))
        crp = float(labs.get("crp", 0))
        fever = str(symptoms.get("fever", "no")).lower() == "yes"
        fatigue = str(symptoms.get("fatigue", "no")).lower() == "yes"
        missing_context = sum(1 for value in context.values() if value is False)

        if hemoglobin < 10.5 and fatigue:
            return "This indicates anemia and likely explains the fatigue."

        if wbc >= 12 or crp >= 10 or fever:
            if missing_context >= 2:
                return "This likely indicates bacterial infection."
            return "This likely indicates infection."

        if wbc <= 11 and crp < 5 and not fever and not fatigue:
            return "This appears to be a normal pattern with no immediate concern."

        return "These findings likely reflect infection and should be treated as such."
