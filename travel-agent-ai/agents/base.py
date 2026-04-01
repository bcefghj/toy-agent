"""
Base class for all agents in the Travel Agent system.
No external framework dependency — pure Python + async.
"""
from abc import ABC, abstractmethod
from typing import Any, Dict


class BaseAgent(ABC):
    """Abstract base for every agent."""

    def __init__(self, name: str, **kwargs):
        self.name = name

    @abstractmethod
    async def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process input and return structured output.

        Args:
            input_data: dict with at least ``query`` key.

        Returns:
            Structured result dict.
        """
        ...
