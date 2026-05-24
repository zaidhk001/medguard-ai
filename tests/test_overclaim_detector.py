from backend.overclaim_detector import detect_overclaim


def test_high_risk_phrasing_is_flagged() -> None:
    result = detect_overclaim("This likely indicates bacterial infection.")
    assert result.severity == "high"
    assert result.score == 3
    assert "bacterial" in result.claim_tags


def test_low_risk_soft_claim_is_detected_without_becoming_high() -> None:
    result = detect_overclaim("These findings are consistent with anemia.")
    assert result.severity == "low"
    assert result.score == 1


def test_neutral_language_passes_cleanly() -> None:
    result = detect_overclaim(
        "Available findings may reflect an inflammatory pattern and should be interpreted with clinical context."
    )
    assert result.severity == "none"
    assert result.score == 0
