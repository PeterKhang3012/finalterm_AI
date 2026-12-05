from abc import ABC, abstractmethod
from dataclasses import dataclass
from core.constants import Action


@dataclass
class SearchStats:
    """Stores performance metrics for a single move decision."""
    nodes_explored: int = 0
    execution_time: float = 0.0
    depth_reached: int = 0
    pruned_branches: int = 0
    requested_depth: int = 0
    explored_depth: int = 0

    @property
    def completed_depth(self) -> int:
        return self.depth_reached

    def record_visit(self, ply: int) -> None:
        self.nodes_explored += 1
        self.explored_depth = max(self.explored_depth, ply)


class BaseAgent(ABC):
    """Abstract base class for all Tank Battle agents (internal and external)."""

    def __init__(self, player_id: int, name: str = "BaseAgent"):
        self.player_id = player_id
        self.opponent_id = 2 if player_id == 1 else 1
        self.name = name
        self.last_stats = SearchStats()

    @property
    def max_depth(self) -> int:
        return self._max_depth

    @max_depth.setter
    def max_depth(self, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError("max_depth must be a positive integer")
        self._max_depth = value

    @abstractmethod
    def get_action(self, state) -> Action:
        """Select one legal action given the current GameState."""
        pass
