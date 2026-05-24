# Project Story

## The core problem

Many AI systems produce an answer whenever they can, even when trust signals are weak or context is incomplete.

That creates a deployment problem:

- the model may still output something polished
- the output may sound more certain than it should
- the system may show that response directly to the user

MedGuard exists to interrupt that path.

## The product idea

MedGuard is not another model. It is a runtime control layer that decides whether a model output should be allowed, softened, blocked, or escalated before it becomes user-facing.

The important message is:

**The model still speaks first. MedGuard decides what is safe to let through.**

## Why the package format matters

To be genuinely useful, MedGuard has to be easy for another developer to attach to their own system.

That is why the package is centered on:

- a normalized schema
- a reusable engine
- small adapters
- deterministic policies
- structured outputs

## Why deterministic v1 matters

This version is deliberately simple:

- no hidden ML safety model
- no UI dependency
- no provider lock-in
- no external API requirement

That makes it:

- easier to audit
- easier to integrate
- easier to test
- easier to explain to another developer or reviewer

## Optional healthcare profile

The package includes `HealthcareLabPolicy` as an optional profile to preserve the original MedGuard clinical-lab logic.

That profile is useful as:

- a worked example of domain-specific governance
- a demo policy preset
- a reference for building more specialized policies later

But it is not the whole product. The core product remains the reusable middleware layer.
