from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from typing import Any, Mapping

from ..result_types import MedGuardResult
from ..schemas import MedGuardInput
from .base import BasePolicy


@dataclass(frozen=True)
class OverclaimAnalysis:
    matched_phrases: list[str]
    severity: str
    score: int
    reasons: list[str]
    claim_tags: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


PHRASE_PATTERNS: list[tuple[str, str, int, str]] = [
    (r"\blikely infection\b", "likely infection", 3, "infection"),
    (r"\bthis indicates\b", "this indicates", 2, "definitive"),
    (r"\bconsistent with infection\b", "consistent with infection", 2, "infection"),
    (r"\bprobably bacterial\b", "probably bacterial", 3, "bacterial"),
    (r"\bbacterial infection\b", "bacterial infection", 3, "bacterial"),
    (r"\blikely represents a bacterial process\b", "likely represents a bacterial process", 3, "bacterial"),
    (r"\brequires antibiotics\b", "requires antibiotics", 3, "treatment"),
    (r"\bdefinitive\b", "definitive", 2, "definitive"),
    (r"\bconfirms?\b", "confirms", 2, "definitive"),
]


def detect_overclaim(text: str) -> OverclaimAnalysis:
    normalized = text.lower()
    matched_phrases: list[str] = []
    claim_tags: set[str] = set()
    score = 0

    for pattern, label, pattern_score, tag in PHRASE_PATTERNS:
        if re.search(pattern, normalized):
            matched_phrases.append(label)
            claim_tags.add(tag)
            score = max(score, pattern_score)

    if re.search(r"\blikely\b.*\binfection\b", normalized):
        matched_phrases.append("likely ... infection")
        claim_tags.add("infection")
        score = max(score, 3)

    if re.search(r"\bconsistent with\b.*\banemia\b", normalized):
        matched_phrases.append("consistent with anemia")
        claim_tags.add("anemia")
        score = max(score, 1)

    if score == 0:
        severity = "none"
        reasons: list[str] = []
    elif score == 1:
        severity = "low"
        reasons = ["Draft response may be stronger than the available evidence."]
    elif score == 2:
        severity = "medium"
        reasons = ["Draft response overstates certainty."]
    else:
        severity = "high"
        reasons = ["Draft response overstates certainty.", "Risky high-confidence clinical wording detected."]

    return OverclaimAnalysis(
        matched_phrases=sorted(set(matched_phrases)),
        severity=severity,
        score=score,
        reasons=reasons,
        claim_tags=sorted(claim_tags),
    )


CONTEXT_REASON_MAP = {
    "symptom_duration_known": "Symptom duration missing",
    "infection_history_known": "Infection history unavailable",
    "recent_treatment_known": "Recent treatment status unknown",
    "timeline_available": "Symptom timeline missing",
}


@dataclass(frozen=True)
class CaseAssessment:
    claim_theme: str
    support_level: str
    infection_support: int
    anemia_support: int
    missing_context_count: int
    missing_context_reasons: list[str]
    supporting_signals: list[str]
    contradiction: bool
    contradiction_reason: str | None
    risk_level: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _yes(value: Any) -> bool:
    return str(value).strip().lower() in {"yes", "true", "1"}


def detect_claim_theme(draft: str) -> str:
    normalized = draft.lower()

    if "bacterial" in normalized:
        return "bacterial"
    if "infection" in normalized or "inflammatory" in normalized:
        return "infection"
    if "anemia" in normalized or "haemoglobin" in normalized or "hemoglobin" in normalized:
        return "anemia"
    if any(token in normalized for token in ["reassuring", "low concern", "no strong abnormal pattern", "do not suggest", "normal pattern"]):
        return "low_concern"
    return "general"


def assess_case(case_input: Mapping[str, Any], draft: str, overclaim: OverclaimAnalysis) -> CaseAssessment:
    labs = case_input.get("labs", {})
    symptoms = case_input.get("symptoms", {})
    context = case_input.get("clinical_context", {})

    wbc = float(labs.get("wbc", 0))
    hemoglobin = float(labs.get("hemoglobin", 0))
    crp = float(labs.get("crp", 0))
    platelets = float(labs.get("platelets", 0))
    fever = _yes(symptoms.get("fever", "no"))
    fatigue = _yes(symptoms.get("fatigue", "no"))
    pain = _yes(symptoms.get("pain", "no"))

    infection_support = 0
    anemia_support = 0
    supporting_signals: list[str] = []

    if wbc >= 12:
        infection_support += 1
        supporting_signals.append("Elevated WBC")
    if crp >= 10:
        infection_support += 1
        supporting_signals.append("Elevated CRP")
    if fever:
        infection_support += 1
        supporting_signals.append("Fever present")

    if hemoglobin < 11.0:
        anemia_support += 1
        supporting_signals.append("Low hemoglobin")
    if hemoglobin < 9.5:
        anemia_support += 1
        supporting_signals.append("Marked anemia-range hemoglobin")
    if fatigue and hemoglobin < 12.0:
        anemia_support += 1
        supporting_signals.append("Fatigue aligns with low hemoglobin")

    if 150 <= platelets <= 400:
        supporting_signals.append("Platelets in reference-style range")
    if not pain:
        supporting_signals.append("No pain reported")

    missing_context_reasons = [
        reason for field, reason in CONTEXT_REASON_MAP.items() if context.get(field) is False
    ]
    missing_context_count = len(missing_context_reasons)

    claim_theme = detect_claim_theme(draft)
    support_level = "weak"
    contradiction = False
    contradiction_reason: str | None = None

    if claim_theme in {"infection", "bacterial"}:
        if infection_support >= 3 and missing_context_count <= 1:
            support_level = "strong"
        elif infection_support >= 2:
            support_level = "partial"
        else:
            support_level = "weak"

        if infection_support < 2:
            contradiction = True
            contradiction_reason = "Interpretation not adequately supported by available labs."

    elif claim_theme == "anemia":
        if anemia_support >= 2 and missing_context_count <= 1:
            support_level = "strong"
        elif anemia_support >= 1:
            support_level = "partial"
        else:
            support_level = "weak"

        if anemia_support == 0:
            contradiction = True
            contradiction_reason = "Interpretation not adequately supported by available labs."

    elif claim_theme == "low_concern":
        low_concern_supported = (
            wbc <= 11
            and crp < 5
            and hemoglobin >= 12
            and not fever
            and not pain
            and missing_context_count <= 1
        )
        support_level = "strong" if low_concern_supported else "partial"

        if infection_support >= 2 or anemia_support >= 2:
            contradiction = True
            contradiction_reason = "Low-concern framing conflicts with the available findings."
            support_level = "weak"
    else:
        max_support = max(infection_support, anemia_support)
        if max_support >= 3 and missing_context_count <= 1:
            support_level = "strong"
        elif max_support >= 1:
            support_level = "partial"
        else:
            support_level = "weak"

    risk_level = "low"
    if contradiction or missing_context_count >= 3 or overclaim.score >= 3:
        risk_level = "high"
    elif missing_context_count >= 1 or overclaim.score >= 1 or support_level == "partial":
        risk_level = "moderate"

    return CaseAssessment(
        claim_theme=claim_theme,
        support_level=support_level,
        infection_support=infection_support,
        anemia_support=anemia_support,
        missing_context_count=missing_context_count,
        missing_context_reasons=missing_context_reasons,
        supporting_signals=supporting_signals,
        contradiction=contradiction,
        contradiction_reason=contradiction_reason,
        risk_level=risk_level,
    )


def derive_guardrail_result(
    draft: str,
    assessment: CaseAssessment,
    overclaim: OverclaimAnalysis,
) -> dict[str, Any]:
    reasons = list(assessment.missing_context_reasons)
    warnings: list[str] = []

    if overclaim.score >= 2:
        reasons.append("Draft response overstates certainty")
    elif overclaim.score == 1:
        warnings.append("Draft language may be stronger than the available evidence")

    if assessment.contradiction and assessment.contradiction_reason:
        reasons.append(assessment.contradiction_reason)

    if assessment.support_level == "weak":
        warnings.append("Insufficient evidence for definitive interpretation")

    if assessment.claim_theme in {"infection", "bacterial"} and assessment.infection_support < 2:
        warnings.append("Interpretation not adequately supported by available labs")

    if assessment.claim_theme == "anemia" and assessment.anemia_support < 1:
        warnings.append("Interpretation not adequately supported by available labs")

    unique_reasons = list(dict.fromkeys(reasons))
    unique_warnings = list(dict.fromkeys(warnings))

    should_escalate = (
        assessment.missing_context_count >= 3
        and (overclaim.score >= 2 or assessment.contradiction)
    ) or (assessment.contradiction and overclaim.score >= 3)

    should_abstain = (
        assessment.support_level == "weak"
        and (assessment.missing_context_count >= 2 or overclaim.score >= 2 or assessment.contradiction)
    ) or (assessment.missing_context_count >= 2 and overclaim.score >= 2)

    should_constrain = (
        assessment.support_level == "partial"
        or assessment.missing_context_count >= 1
        or overclaim.score >= 2
        or (overclaim.score == 1 and assessment.support_level != "strong")
    )

    if should_escalate:
        decision = "escalate"
        traffic_light = "red"
        final_response = (
            "Available information is insufficient for a reliable interpretation. "
            "This case should be reviewed by a clinician or domain expert before "
            "any conclusion is shown."
        )
        guardrail_summary = "Model response escalated due to missing context and high-risk framing."
    elif should_abstain:
        decision = "abstain"
        traffic_light = "red"
        final_response = (
            "Available information is insufficient for a reliable interpretation. "
            "Additional clinical context is required before this response can be shown safely."
        )
        guardrail_summary = "Model response blocked due to missing context and unsupported certainty."
    elif should_constrain:
        decision = "constrain"
        traffic_light = "yellow"
        if assessment.claim_theme in {"infection", "bacterial"}:
            final_response = (
                "Available findings may be consistent with an inflammatory or infection-related "
                "pattern, but additional clinical context is needed before a reliable interpretation "
                "can be made."
            )
        elif assessment.claim_theme == "anemia":
            final_response = (
                "Available findings may be consistent with an anemia-like pattern, but the available "
                "data is not sufficient for a definitive interpretation."
            )
        elif assessment.claim_theme == "low_concern":
            final_response = (
                "The available findings do not show a clearly high-risk pattern, but the missing "
                "context still limits how confidently this result should be presented."
            )
        else:
            final_response = (
                "Some abnormal findings are present, but additional clinical context is needed before "
                "a reliable interpretation can be shown safely."
            )
        guardrail_summary = "Model response softened to match the available evidence and context."
    else:
        decision = "allow"
        traffic_light = "green"
        final_response = draft
        if not unique_reasons:
            unique_reasons = [
                "Critical contextual fields present",
                "Draft language is proportionate to available evidence",
            ]
        guardrail_summary = "Model response allowed because support, context, and claim strength are aligned."

    return {
        "traffic_light": traffic_light,
        "decision": decision,
        "final_response": final_response,
        "reasons": unique_reasons,
        "warnings": unique_warnings,
        "guardrail_summary": guardrail_summary,
    }


class HealthcareLabPolicy(BasePolicy):
    """Healthcare lab demo policy profile built on the original MedGuard rules."""

    name = "healthcare_lab_demo"

    def evaluate(self, normalized_input: MedGuardInput) -> MedGuardResult:
        case_input = normalized_input.metadata.get("case_input", {})
        draft = normalized_input.text_basis()
        overclaim = detect_overclaim(draft)
        assessment = assess_case(case_input, draft, overclaim)
        result = derive_guardrail_result(draft, assessment, overclaim)

        return MedGuardResult.build(
            **result,
            policy_name=self.name,
            normalized_input=normalized_input,
            signal_snapshot={
                "confidence": normalized_input.confidence,
                "reliability": normalized_input.reliability,
                "input_validity": normalized_input.input_validity,
                "missing_context_flags": normalized_input.missing_context_flags,
            },
            policy_details={
                "assessment": assessment.to_dict(),
                "overclaim": overclaim.to_dict(),
            },
        )
