from backend.adapters.optional_real_model_adapter import OptionalRealModelAdapter


def test_real_adapter_requires_api_key(monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("CLINICAL_GUARDRAIL_API_KEY", raising=False)

    adapter = OptionalRealModelAdapter()

    try:
        adapter.generate_draft({"input": {"case_id": "TEST-001"}})
    except RuntimeError as exc:
        assert "OPENAI_API_KEY" in str(exc)
    else:
        raise AssertionError("Expected missing key to raise RuntimeError.")


def test_real_adapter_endpoint_resolution() -> None:
    adapter = OptionalRealModelAdapter()

    assert adapter._resolve_endpoint(None) == "https://api.openai.com/v1/chat/completions"
    assert adapter._resolve_endpoint("https://example.com/v1") == "https://example.com/v1/chat/completions"
    assert (
        adapter._resolve_endpoint("https://example.com/v1/chat/completions")
        == "https://example.com/v1/chat/completions"
    )
