"""Policy profiles for MedGuard."""

from .generic_policy import GenericPolicy
from .healthcare_lab_policy import HealthcareLabPolicy

__all__ = ["GenericPolicy", "HealthcareLabPolicy"]
