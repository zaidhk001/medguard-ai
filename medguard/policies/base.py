from __future__ import annotations

from abc import ABC, abstractmethod

from ..result_types import MedGuardResult
from ..schemas import MedGuardInput


class BasePolicy(ABC):
    name: str = "base"

    @abstractmethod
    def evaluate(self, normalized_input: MedGuardInput) -> MedGuardResult:
        ...
