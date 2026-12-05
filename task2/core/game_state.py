from dataclasses import dataclass, replace

from core.constants import BASE_INIT_HP, TANK_INIT_HP, WALL_INIT_HP, Direction, GameConfig


@dataclass
class TankState:
    player_id: int
    row: int
    col: int
    direction: Direction
    hp: int


@dataclass
class BaseState:
    player_id: int
    row: int
    col: int
    hp: int


@dataclass
class BulletState:
    owner_id: int
    row: int
    col: int
    direction: Direction


@dataclass
class GameState:
    rows: int
    cols: int
    tanks: dict[int, TankState]
    bases: dict[int, BaseState]
    walls: dict[tuple[int, int], int]
    bullets: list[BulletState]
    current_player: int
    turn_count: int
    config: GameConfig | None = None

    def __post_init__(self):
        if any(type(n) is not int or n <= 0 for n in (self.rows, self.cols)):
            raise ValueError("Board dimensions must be positive integers")
        if self.config is None:
            self.config = GameConfig(self.rows, self.cols)
        if (self.config.rows, self.config.cols) != (self.rows, self.cols):
            raise ValueError("Board dimensions must match the configuration")
        for limit in (self.config.max_turns, self.config.max_bullets_per_player):
            if limit is not None and (type(limit) is not int or limit <= 0):
                raise ValueError("An enabled limit must be a positive integer")
        if type(self.current_player) is not int or self.current_player not in (1, 2):
            raise ValueError("Invalid current player")
        if type(self.turn_count) is not int or self.turn_count < 0:
            raise ValueError("Invalid turn count")

        occupied = set(self.walls)
        for (row, col), hp in self.walls.items():
            if not self.contains(row, col) or type(hp) is not int or hp <= 0:
                raise ValueError("Invalid wall")
        for pieces in (self.tanks, self.bases):
            if pieces.keys() != {1, 2}:
                raise ValueError("Both players must retain a tank and a base")
            for pid, piece in pieces.items():
                cell = (piece.row, piece.col)
                if (type(pid) is not int or type(piece.player_id) is not int
                        or piece.player_id != pid or not self.contains(*cell)
                        or type(piece.hp) is not int or piece.hp < 0):
                    raise ValueError("Invalid entity")
                if piece.hp > 0:
                    if cell in occupied:
                        raise ValueError("Live entities cannot overlap")
                    occupied.add(cell)
        if any(not isinstance(t.direction, Direction) for t in self.tanks.values()):
            raise ValueError("Invalid tank facing")
        for bullet in self.bullets:
            if (type(bullet.owner_id) is not int or bullet.owner_id not in (1, 2)
                    or not self.contains(bullet.row, bullet.col)
                    or not isinstance(bullet.direction, Direction)):
                raise ValueError("Invalid projectile")

    def contains(self, row: int, col: int) -> bool:
        return (type(row) is int and type(col) is int
                and 0 <= row < self.rows and 0 <= col < self.cols)

    def clone(self) -> "GameState":
        return replace(
            self,
            tanks={pid: replace(tank) for pid, tank in self.tanks.items()},
            bases={pid: replace(base) for pid, base in self.bases.items()},
            walls=self.walls.copy(),
            bullets=[replace(bullet) for bullet in self.bullets],
        )


def initial_state(config: GameConfig = GameConfig()) -> GameState:
    if (config.rows, config.cols) != (13, 13):
        raise ValueError("Provide explicit placements for a custom board")
    wall_cells = [
        (0, 5), (0, 7), (1, 5), (1, 6), (1, 7),
        (12, 5), (12, 7), (11, 5), (11, 6), (11, 7),
        (6, 5), (6, 6), (6, 7),
        (4, 2), (4, 3), (4, 9), (4, 10),
        (8, 2), (8, 3), (8, 9), (8, 10),
        (6, 1), (6, 2), (6, 10), (6, 11),
    ]
    return GameState(
        rows=config.rows, cols=config.cols,
        tanks={1: TankState(1, 10, 6, Direction.UP, TANK_INIT_HP),
               2: TankState(2, 2, 6, Direction.DOWN, TANK_INIT_HP)},
        bases={1: BaseState(1, 12, 6, BASE_INIT_HP), 2: BaseState(2, 0, 6, BASE_INIT_HP)},
        walls=dict.fromkeys(wall_cells, WALL_INIT_HP), bullets=[], current_player=1,
        turn_count=0, config=config,
    )
