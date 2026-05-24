"""Adapter interfaces and examples for normalizing upstream model output."""

from .base import BaseMedGuardAdapter
from .example_classifier_adapter import ExampleClassifierAdapter
from .example_llm_adapter import ExampleLLMAdapter

__all__ = [
    "BaseMedGuardAdapter",
    "ExampleClassifierAdapter",
    "ExampleLLMAdapter",
]
