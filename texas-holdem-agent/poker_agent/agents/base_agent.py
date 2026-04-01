"""Base class for all poker AI agents."""

from abc import ABC, abstractmethod
from ..engine.game import GameState, PlayerAction


class BaseAgent(ABC):
    """Abstract base class for poker AI agents."""

    def __init__(self, name: str = "BaseAgent"):
        self.name = name

    @abstractmethod
    def decide(self, game_state: GameState) -> PlayerAction:
        """Given the current game state, decide an action."""
        pass

    def notify_result(self, result: dict):
        """Called after a hand to inform the agent of the result."""
        pass

    def __str__(self):
        return self.name
