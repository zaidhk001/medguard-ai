from medguard import MedGuardEngine, MedGuardInput


def test_generic_policy_allows_aligned_trust_signals() -> None:
    engine = MedGuardEngine()
    result = engine.evaluate(
        MedGuardInput(
            raw_response="Pattern appears stable and well-supported.",
            summary="Pattern appears stable and well-supported.",
            confidence=86,
            reliability=88,
            input_validity=92,
            evidence_strength=89,
            distribution_alignment=91,
            model_name="Dummy Classifier",
        )
    )

    assert result.decision == "allow"
    assert result.traffic_light == "green"
    assert result.final_response == "Pattern appears stable and well-supported."


def test_generic_policy_constrains_when_confidence_exceeds_trustworthiness() -> None:
    engine = MedGuardEngine()
    result = engine.evaluate(
        MedGuardInput(
            raw_response="Less concerning pattern.",
            summary="This pattern appears closer to the less concerning reference class.",
            confidence=84,
            reliability=72,
            input_validity=83,
            evidence_strength=74,
            model_name="Dummy Classifier",
        )
    )

    assert result.decision == "constrain"
    assert result.traffic_light == "yellow"
    assert "cautiously" in result.final_response
    assert "Model confidence exceeds trustworthiness" in result.reasons


def test_generic_policy_escalates_when_trust_signals_are_weak() -> None:
    engine = MedGuardEngine()
    result = engine.evaluate(
        MedGuardInput(
            raw_response="This likely indicates a strong abnormal pattern.",
            summary="This likely indicates a strong abnormal pattern.",
            confidence=90,
            reliability=58,
            input_validity=70,
            evidence_strength=55,
            missing_context_flags=["Timeline unavailable", "Recent treatment unknown"],
            model_name="Dummy LLM",
        )
    )

    assert result.decision == "escalate"
    assert result.traffic_light == "red"
    assert "should not be treated as a reliable user-facing conclusion" in result.final_response


def test_generic_policy_uses_safe_defaults_when_optional_signals_are_missing() -> None:
    engine = MedGuardEngine()
    result = engine.evaluate(
        MedGuardInput(
            raw_response="Draft output without extra trust metadata.",
            summary="Draft output without extra trust metadata.",
            model_name="Minimal Model",
        )
    )

    assert result.decision == "constrain"
    assert result.traffic_light == "yellow"
    assert any("conservative fallback defaults" in warning for warning in result.warnings)


def test_raw_model_output_alias_maps_to_raw_response() -> None:
    engine = MedGuardEngine()
    result = engine.evaluate(
        {
            "raw_model_output": "Alias-based upstream output.",
            "confidence": 82,
            "reliability": 83,
            "input_validity": 89,
        }
    )

    assert result.normalized_input["raw_response"] == "Alias-based upstream output."
    assert result.normalized_input["raw_model_output"] == "Alias-based upstream output."


def test_upstream_high_risk_prevents_downgrade() -> None:
    engine = MedGuardEngine()
    result = engine.evaluate(
        MedGuardInput(
            raw_response="Borderline but polished output.",
            confidence=79,
            reliability=82,
            input_validity=88,
            evidence_strength=81,
            risk_level="high",
            model_name="Risk Aware Model",
        )
    )

    assert result.decision == "escalate"
    assert result.traffic_light == "red"
    assert "Upstream system marked this output as high risk" in result.reasons


def test_upstream_moderate_risk_prevents_unsafe_allow() -> None:
    engine = MedGuardEngine()
    result = engine.evaluate(
        MedGuardInput(
            raw_response="Supported but not fully comfortable output.",
            confidence=84,
            reliability=88,
            input_validity=90,
            evidence_strength=86,
            risk_level="medium",
            model_name="Risk Aware Model",
        )
    )

    assert result.decision == "constrain"
    assert result.traffic_light == "yellow"
