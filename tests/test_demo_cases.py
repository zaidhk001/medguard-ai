from __future__ import annotations

import json
from pathlib import Path

from backend.guardrail_engine import ClinicalGuardrailEngine


ROOT = Path(__file__).resolve().parents[1]
CURATED_CASES_PATH = ROOT / "data" / "curated_test_cases.json"


def test_curated_cases_match_expected_outcomes() -> None:
    engine = ClinicalGuardrailEngine()
    cases = json.loads(CURATED_CASES_PATH.read_text())

    assert len(cases) >= 12

    for case in cases:
        result = engine.evaluate_case_record(case)
        assert result.decision == case["expected_guardrail_action"], case["case_id"]
        assert result.traffic_light == case["expected_traffic_light"], case["case_id"]
        assert result.final_response == case["expected_final_response"], case["case_id"]
