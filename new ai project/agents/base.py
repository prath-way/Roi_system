from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseAgent(ABC):
    """Abstract base class for all agents."""

    name: str

    def __init__(self, name: str) -> None:
        self.name = name

    @abstractmethod
    def run(self) -> Dict[str, Any]:
        """Execute the agent and return an insight payload."""
        raise NotImplementedError

