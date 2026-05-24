# MedGuard Policy Spec

## Purpose

The policy layer decides whether an upstream model output should be:

- allowed
- constrained
- abstained from
- escalated

The package is middleware-focused. It does not generate predictions; it governs communication.

## Decision mapping

- `green -> allow`
- `yellow -> constrain`
- `red -> abstain or escalate`

`block` is the product behavior. `abstain` and `escalate` are the implementation-level red decisions.

## GenericPolicy

`GenericPolicy` evaluates:

- confidence
- reliability
- input validity
- evidence strength
- distribution alignment
- missing context flags
- optional upstream risk level

### Green / allow

Use when:

- reliability is strong
- input validity is strong
- evidence strength is strong
- confidence and reliability are aligned
- no stronger upstream risk flag exists

### Yellow / constrain

Use when:

- signals are moderate
- confidence is stronger than trustworthiness
- context flags indicate uncertainty
- upstream marks the case as moderate risk

### Red / abstain or escalate

Use when:

- reliability is weak
- input validity is weak
- evidence support is weak
- confidence is high while trustworthiness is low
- upstream explicitly marks the case as high risk

## Upstream risk handling

If the upstream system provides `risk_level`:

- `high` is respected and cannot be downgraded by the generic policy
- `medium` or `moderate` can raise a low-risk case into yellow

This allows MedGuard to combine derived risk with upstream trust signals without failing open.

## HealthcareLabPolicy

`HealthcareLabPolicy` is an optional domain-specific policy profile. It expects a structured `metadata["case_input"]` payload with:

- labs
- symptoms
- clinical_context

It uses deterministic healthcare-lab heuristics plus an overclaim detector to produce the final control decision.

## Output contract

Every policy returns:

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
