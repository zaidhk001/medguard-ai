from medguard.adapters import ExampleClassifierAdapter, ExampleLLMAdapter


def test_classifier_adapter_normalizes_expected_fields() -> None:
    adapter = ExampleClassifierAdapter()
    normalized = adapter.normalize(
        {
            "label": "More Concerning Pattern",
            "summary": "The pattern appears closer to the more concerning reference class.",
            "confidence": 88,
            "reliability": 81,
            "input_validity": 90,
            "missing_context_flags": ["Recent treatment unknown"],
        },
        source="demo",
    )

    assert normalized.label == "More Concerning Pattern"
    assert normalized.summary == "The pattern appears closer to the more concerning reference class."
    assert normalized.confidence == 88
    assert normalized.metadata["source"] == "demo"


def test_llm_adapter_supports_raw_string_payloads() -> None:
    adapter = ExampleLLMAdapter()
    normalized = adapter.normalize(
        "This likely indicates infection.",
        model_name="Dummy LLM",
        request_id="req-1",
    )

    assert normalized.raw_response == "This likely indicates infection."
    assert normalized.summary == "This likely indicates infection."
    assert normalized.model_name == "Dummy LLM"
    assert normalized.metadata["request_id"] == "req-1"
