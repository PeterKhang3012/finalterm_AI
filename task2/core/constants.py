from dataclasses import dataclass
from enum import Enum
from typing import Optional


class Action(Enum):
    MOVE_UP = "MOVE_UP"
    MOVE_DOWN = "MOVE_DOWN"
    MOVE_LEFT = "MOVE_LEFT"
    MOVE_RIGHT = "MOVE_RIGHT"
    FIRE = "FIRE"
    STAY = "STAY"


class Direction(Enum):
    UP = (-1, 0)
    DOWN = (1, 0)
    LEFT = (0, -1)
    RIGHT = (0, 1)


ACTION_TO_DIRECTION = {
    Action.MOVE_UP: Direction.UP,
    Action.MOVE_DOWN: Direction.DOWN,
    Action.MOVE_LEFT: Direction.LEFT,
    Action.MOVE_RIGHT: Direction.RIGHT,
}

# Standard entity attributes from the specification
TANK_INIT_HP = 6
BASE_INIT_HP = 9
WALL_INIT_HP = 3
DAMAGE_PER_HIT = 1
BULLET_SPEED = 3

# Default symmetric map size
DEFAULT_ROWS = 13
DEFAULT_COLS = 13

# Terminal utility bounds
WIN_SCORE = 10000.0
LOSS_SCORE = -10000.0


@dataclass(frozen=True)
class GameConfig:
    """Optional configuration; defaults follow the original specification strictly."""
    rows: int = DEFAULT_ROWS
    cols: int = DEFAULT_COLS
    max_bullets_per_player: Optional[int] = None
    max_turns: Optional[int] = None