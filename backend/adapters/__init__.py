"""Adapter interfaces for upstream clinical models."""

from .base_adapter import BaseUpstreamAdapter
from .mock_model_adapter import MockClinicalModelAdapter
from .optional_real_model_adapter import OptionalRealModelAdapter

__all__ = [
    "BaseUpstreamAdapter",
    "MockClinicalModelAdapter",
    "OptionalRealModelAdapter",
]
