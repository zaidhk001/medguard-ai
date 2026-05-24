from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Mapping


class BaseUpstreamAdapter(ABC):
    """Abstract interface for any upstream clinical model adapter."""

    name: str = "Upstream Clinical Model"

    @abstractmethod
    def generate_draft(self, clinical_case: Mapping[str, Any]) -> str:
        """Generate a draft interpretation from a structured clinical case."""

