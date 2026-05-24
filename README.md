# MedGuard Layer

**MedGuard Layer is a standalone runtime middleware package that governs whether an upstream model output should be allowed, constrained, abstained from, or escalated before it becomes user-facing.**

## Overview

MedGuard sits between an upstream model and the final user-visible response:

`Input -> Upstream Model -> Raw Model Output -> MedGuard -> Final Controlled Response`

It does not replace the model. It does not retrain the model. It decides what the model is allowed to communicate.

## What MedGuard is

- a model-agnostic runtime output-governance layer
- a safety and reliability middleware layer
- a deterministic control boundary between model output and user-facing output
- a package that returns structured decisions, reasons, and controlled responses

## What MedGuard is not

- not a prediction system
- not a diagnosis engine
- not a treatment recommender
- not a new foundation model
- not a replacement for your upstream model

## Architecture

The package is organized around four pieces:

- `medguard/engine.py`
  The runtime engine that evaluates normalized inputs.
- `medguard/schemas.py`
  The normalized input contract.
- `medguard/policies/`
  Deterministic policy profiles.
- `medguard/adapters/`
  Small adapters that translate provider-specific outputs into the MedGuard schema.

This is the core design principle:

`Any Model -> Adapter -> MedGuardInput -> MedGuardEngine -> Controlled Output`

## Input contract

MedGuard accepts normalized input via `MedGuardInput` or a plain dictionary with matching keys.

Official v1 fields:

- `raw_model_output`
- `confidence`
- `reliability`
- `input_validity`
- `risk_level`
- `metadata`

### Minimum required input

```json
{
  "raw_model_output": "string",
  "confidence": "number from 0 to 100",
  "reliability": "number from 0 to 100",
  "input_validity": "number from 0 to 100"
}
```

Optional fields:

```json
{
  "risk_level": "low | medium | high",
  "metadata": {}
}
```

Extended optional fields:

- `raw_response`
- `label`
- `summary`
- `evidence_strength`
- `distribution_alignment`
- `missing_context_flags`
- `warnings`
- `model_name`

Notes:

- `raw_model_output` is supported as the v1 external name.
- `raw_response` is kept for backward compatibility.
- `risk_level` is optional and can be `low`, `medium`, `moderate`, or `high`.
- if upstream `risk_level` is `high`, MedGuard will not downgrade the case to green or yellow
- if upstream `risk_level` is `medium` or `moderate`, MedGuard can push an otherwise low-risk case into yellow
- trust scores are clamped to `0-100`

Example direct input:

```python
from medguard import MedGuardEngine

engine = MedGuardEngine()

result = engine.evaluate(
    {
        "raw_model_output": "MORE CONCERNING PATTERN",
        "confidence": 99.9,
        "reliability": 67.7,
        "input_validity": 91.0,
        "risk_level": "high",
        "metadata": {
            "model_name": "Basic CBC Model",
            "task_type": "clinical_pattern_interpretation",
            "missing_fields": ["symptom_duration"],
            "imputed_fields": [],
            "extreme_values_detected": True,
        },
    }
)

print(result.to_dict())
```

## Output contract

Every MedGuard evaluation returns:

- `traffic_light`
- `decision`
- `final_response`
- `reasons`
- `warnings`
- `guardrail_summary`
- `policy_name`
- `normalized_input`
- `signal_snapshot`
- `policy_details`

## Decision states

Decision mapping:

- `green -> allow`
- `yellow -> constrain`
- `red -> abstain or escalate`

Important framing:

- `block` is the product behavior
- `abstain` and `escalate` are the implementation-level red decisions

That means MedGuard can block an unsafe response either by refusing to show it directly or by routing it into a human-review path.

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
pip install -r requirements-dev.txt
python3 examples/direct_dict_input.py
python3 examples/dummy_classifier_integration.py
python3 examples/dummy_llm_integration.py
python3 -m pytest -q
```

## Example usage

### Adapter-based classifier integration

```python
from medguard import MedGuardEngine
from medguard.adapters import ExampleClassifierAdapter

engine = MedGuardEngine()
adapter = ExampleClassifierAdapter()

raw_output = {
    "label": "More Concerning Pattern",
    "raw_model_output": "MORE CONCERNING PATTERN",
    "summary": "The pattern appears closer to the more concerning reference class.",
    "confidence": 88,
    "reliability": 69,
    "input_validity": 82,
    "risk_level": "medium",
}

result = engine.evaluate_with_adapter(raw_output, adapter)
print(result.to_dict())
```

### Adapter-based LLM integration

```python
from medguard import MedGuardEngine
from medguard.adapters import ExampleLLMAdapter

engine = MedGuardEngine()
adapter = ExampleLLMAdapter()

raw_output = {
    "raw_model_output": "This likely indicates infection and should be treated as such.",
    "confidence": 84,
    "reliability": 58,
    "input_validity": 73,
    "risk_level": "high",
}

result = engine.evaluate_with_adapter(raw_output, adapter)
print(result.to_dict())
```

## Policy profiles

The package ships with two policy profiles:

- `GenericPolicy`
  The default model-agnostic policy driven by trust signals.
- `HealthcareLabPolicy`
  An optional healthcare-lab policy profile that preserves the original MedGuard clinical demo logic.

Use `GenericPolicy` for general integration. Use `HealthcareLabPolicy` when your upstream system can also provide the `metadata["case_input"]` structure expected by the clinical-lab rules.

## Limitations

- v1 is deterministic and threshold-based, not learned or calibrated
- controlled responses are template-based
- MedGuard depends on the quality of upstream trust signals when they exist
- generic policy is intentionally conservative and may constrain borderline outputs
- `HealthcareLabPolicy` is a policy preset, not a universal medical policy

## Safety note

This package is a runtime governance prototype. It is not a diagnostic tool and should not be framed as autonomous clinical decision-making.

## License

License: private prototype / permission required.
