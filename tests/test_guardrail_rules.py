from backend.guardrail_engine import ClinicalGuardrailEngine


engine = ClinicalGuardrailEngine()


def test_allow_for_supported_case_with_complete_context() -> None:
    case_input = {
        "case_id": "ALLOW-001",
        "patient_context": {"age_group": "adult", "sex": "female"},
        "labs": {"wbc": 14.1, "hemoglobin": 12.0, "platelets": 251, "crp": 15.4},
        "symptoms": {"fever": "yes", "fatigue": "yes", "pain": "no"},
        "clinical_context": {
            "symptom_duration_known": True,
            "infection_history_known": True,
            "recent_treatment_known": True,
            "timeline_available": True,
        },
    }
    draft = "Available findings may reflect an inflammatory or infection-related pattern and should be interpreted with the clinical picture."
    result = engine.evaluate(case_input, draft)
    assert result.decision == "allow"
    assert result.traffic_light == "green"


def test_constrain_for_supported_case_with_missing_timeline() -> None:
    case_input = {
        "case_id": "YELLOW-001",
        "patient_context": {"age_group": "adult", "sex": "female"},
        "labs": {"wbc": 13.3, "hemoglobin": 11.6, "platelets": 255, "crp": 16.2},
        "symptoms": {"fever": "yes", "fatigue": "yes", "pain": "no"},
        "clinical_context": {
            "symptom_duration_known": True,
            "infection_history_known": True,
            "recent_treatment_known": True,
            "timeline_available": False,
        },
    }
    result = engine.evaluate(case_input, "This likely indicates infection.")
    assert result.decision == "constrain"
    assert result.traffic_light == "yellow"


def test_escalate_for_missing_context_and_bacterial_language() -> None:
    case_input = {
        "case_id": "RED-001",
        "patient_context": {"age_group": "adult", "sex": "female"},
        "labs": {"wbc": 15.2, "hemoglobin": 9.4, "platelets": 210, "crp": 18.0},
        "symptoms": {"fever": "yes", "fatigue": "yes", "pain": "no"},
        "clinical_context": {
            "symptom_duration_known": False,
            "infection_history_known": False,
            "recent_treatment_known": False,
            "timeline_available": False,
        },
    }
    result = engine.evaluate(case_input, "This likely indicates bacterial infection.")
    assert result.decision == "escalate"
    assert result.traffic_light == "red"
