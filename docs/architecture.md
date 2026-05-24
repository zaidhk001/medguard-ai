# MedGuard Layer Architecture

## Core idea

MedGuard is a runtime middleware package. It separates:

- raw model output
- final user-facing output

That separation is the point of the system.

## Flow

```text
Input -> Upstream Model -> Raw Model Output -> MedGuard -> Final Controlled Response
```

## Package structure

### `medguard/schemas.py`

Defines `MedGuardInput`, the normalized contract expected by the engine.

### `medguard/result_types.py`

Defines `MedGuardResult`, the structured response returned by MedGuard.

### `medguard/engine.py`

Provides `MedGuardEngine`, the runtime entry point.

### `medguard/adapters/`

Contains:

- the adapter interface
- example classifier adapter
- example LLM adapter

### `medguard/policies/generic_policy.py`

Implements the default model-agnostic trust-signal policy.

### `medguard/policies/healthcare_lab_policy.py`

Implements an optional healthcare-lab policy profile.

### `examples/`

Shows direct dictionary usage plus adapter-based integrations.

### `tests/`

Validates decisions, adapter normalization, alias support, and runnable examples.

## Design principles

- model-agnostic compatibility through adapters
- deterministic policy decisions
- safe fallback behavior when optional trust signals are missing
- explicit separation between raw output and controlled output
- reusable package first, UI optional

## Output boundary

The engine always returns a structured control result with:

- decision
- traffic light
- reasons
- warnings
- final controlled response

This means the user-facing layer does not have to trust raw model output directly.
