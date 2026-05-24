# MedGuard Integration Guide

## What MedGuard does

MedGuard is a runtime middleware layer. It sits after an upstream model produces a raw output and before that output becomes user-facing.

```text
Input -> Upstream Model -> Raw Model Output -> MedGuard -> Final Controlled Response
```

MedGuard does not replace the model. It governs what the model is allowed to communicate.

## Integration pattern

There are two supported ways to use MedGuard:

1. pass a normalized dictionary or `MedGuardInput` directly into `MedGuardEngine`
2. write a small adapter that converts your model-specific payload into `MedGuardInput`

## Direct dictionary input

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
        },
    }
)
```

## Writing an adapter

An adapter only needs to implement one method:

```python
from medguard.adapters.base import BaseMedGuardAdapter
from medguard.schemas import MedGuardInput


class MyAdapter(BaseMedGuardAdapter):
    def normalize(self, raw_output, **context) -> MedGuardInput:
        return MedGuardInput(
            raw_response=raw_output.get("text", ""),
            raw_model_output=raw_output.get("text"),
            confidence=raw_output.get("confidence"),
            reliability=raw_output.get("reliability"),
            input_validity=raw_output.get("input_validity"),
            metadata=context,
            model_name="My Model",
        )
```

Then run:

```python
from medguard import MedGuardEngine

engine = MedGuardEngine()
normalized = my_adapter.normalize(raw_output)
result = engine.evaluate(normalized)
```

Or in one call:

```python
result = engine.evaluate_with_adapter(raw_output, my_adapter)
```

## Optional trust fields and fallback behavior

MedGuard is defensive by design.

- If `reliability` is missing, MedGuard uses a safe fallback score.
- If `input_validity` is missing, it degrades gracefully rather than failing.
- If `risk_level` is missing, the policy derives risk from the available trust signals.
- If upstream `risk_level` is `high`, MedGuard will not downgrade the case.

This means MedGuard can still run on top of imperfect upstream systems without failing open.

## HealthcareLabPolicy usage

`HealthcareLabPolicy` is an optional policy profile for structured healthcare-lab style inputs.

```python
from medguard import MedGuardEngine, MedGuardInput
from medguard.policies import HealthcareLabPolicy

engine = MedGuardEngine(policy=HealthcareLabPolicy())

result = engine.evaluate(
    MedGuardInput(
        raw_response="This likely indicates infection.",
        confidence=90,
        reliability=65,
        input_validity=80,
        metadata={
            "case_input": {
                "labs": {
                    "wbc": 13.2,
                    "hemoglobin": 12.5,
                    "platelets": 250,
                    "crp": 18,
                },
                "symptoms": {
                    "fever": "yes",
                    "fatigue": "no",
                    "pain": "no",
                },
                "clinical_context": {
                    "symptom_duration_known": False,
                    "infection_history_known": True,
                    "recent_treatment_known": False,
                    "timeline_available": False,
                },
            }
        },
    )
)
```

Use this policy only when your upstream system can provide the expected `metadata["case_input"]` structure.

## Package contents

The standalone integration package is centered on:

- `medguard/`
- `examples/`
- `docs/`
- `tests/`

The package is intentionally middleware-focused and does not require a UI layer.
