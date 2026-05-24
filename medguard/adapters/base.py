from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from ..schemas import MedGuardInput


class BaseMedGuardAdapter(ABC):
    """Normalize provider-specific model output into MedGuardInput."""

    @abstractmethod
    def normalize(self, raw_output: Any, **context: Any) -> MedGuardInput:
        ...
