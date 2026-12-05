from copy import deepcopy
from dataclasses import replace

import pytest

from core.constants import ACTION_TO_DIRECTION, Action, Direction, GameConfig
from core.game_engine import GameEngine
from core.game_state import BaseState, BulletState, GameState, TankState, initial_state


def board(**overrides):
    fields = dict(
        rows=9, cols=9,
        tanks={1: TankState(1, 4, 4, Direction.RIGHT, 6),
               2: TankState(2, 7, 6, Direction.UP, 6)},
        bases={1: BaseState(1, 8, 8, 9), 2: BaseState(2, 0, 0, 9)},
        walls={}, bullets=[], current_player=1, turn_count=0,
    )
    fields.update(overrides)
    return GameState(**fields)


def step(state, action=Action.STAY):
    return GameEngine.apply_action(state, state.current_player, action)


def test_initial_board():
    s = initial_state()
    assert (s.rows, s.cols, s.current_player, s.turn_count, s.bullets) == (13, 13, 1, 0, [])
    assert s.tanks == {1: TankState(1, 10, 6, Direction.UP, 6),
                       2: TankState(2, 2, 6, Direction.DOWN, 6)}
    assert s.bases == {1: BaseState(1, 12, 6, 9), 2: BaseState(2, 0, 6, 9)}
    assert len(s.walls) == 25 and set(s.walls.values()) == {3}
    assert {(12-r, 12-c) for r, c in s.walls} == s.walls.keys()
    assert GameEngine.get_legal_actions(s, 1) == list(Action)
    assert not GameEngine.is_terminal(s) and GameEngine.winner(s) is None


@pytest.mark.parametrize("action,direction", ACTION_TO_DIRECTION.items())
def test_free_move(action, direction):
    s = step(board(), action)
    dr, dc = direction.value
    assert s.tanks[1] == TankState(1, 4+dr, 4+dc, direction, 6)
    assert (s.current_player, s.turn_count) == (2, 1)


@pytest.mark.parametrize("obstacle", ["edge", "wall", "tank", "own base", "enemy base"])
def test_blocked_move_rotates_and_consumes_turn(obstacle):
    s = board(bullets=[BulletState(1, 1, 1, Direction.RIGHT)])
    tank = s.tanks[1]
    if obstacle == "edge":
        tank.row = 0
    elif obstacle == "wall":
        s.walls[3, 4] = 3
    else:
        piece = {"tank": s.tanks[2], "own base": s.bases[1], "enemy base": s.bases[2]}[obstacle]
        piece.row, piece.col = 3, 4
    moved = step(s, Action.MOVE_UP)
    assert moved.tanks[1] == replace(tank, direction=Direction.UP)
    assert moved.current_player == 2 and moved.turn_count == 1
    assert moved.bullets == [BulletState(1, 1, 4, Direction.RIGHT)]
    tank.direction = Direction.UP
    assert step(s, Action.MOVE_UP) == step(s, Action.STAY)


@pytest.mark.parametrize("pid", [1, 2])
def test_only_actor_volley_advances_including_new_shot(pid):
    opponent = 3-pid
    s = board(current_player=pid, bullets=[BulletState(pid, 2, 1, Direction.RIGHT),
                                           BulletState(opponent, 3, 1, Direction.RIGHT)])
    tank = s.tanks[pid]
    dr, dc = tank.direction.value
    fired = step(s, Action.FIRE)
    expected = [BulletState(pid, 2, 4, Direction.RIGHT), BulletState(opponent, 3, 1, Direction.RIGHT),
                BulletState(pid, tank.row+3*dr, tank.col+3*dc, tank.direction)]
    assert fired.bullets == expected
    reply = step(fired)
    assert reply.bullets == [expected[0], replace(expected[1], col=4), expected[2]]
    assert (reply.turn_count, reply.current_player) == (2, pid)


@pytest.mark.parametrize("kind", ["tank", "base", "wall"])
@pytest.mark.parametrize("distance", [1, 2, 3, 4])
def test_first_hit_and_range(kind, distance):
    s = board()
    target = (4, 4+distance)
    if kind == "wall":
        s.walls[target] = 3
    else:
        piece = (s.tanks if kind == "tank" else s.bases)[2]
        piece.row, piece.col, piece.hp = *target, 3
    if distance < 4:
        behind = (4, 5+distance)
        s.walls[behind] = 2
    after = step(s, Action.FIRE)
    hp = (after.walls[target] if kind == "wall" else
          (after.tanks if kind == "tank" else after.bases)[2].hp)
    if distance <= 3:
        assert hp == 2 and not after.bullets and after.walls[behind] == 2
    else:
        assert hp == 3 and after.bullets == [BulletState(1, 4, 7, Direction.RIGHT)]


def test_batched_wall_hits_and_next_substep():
    shots = [BulletState(1, 3, 2, Direction.RIGHT), BulletState(1, 2, 3, Direction.DOWN),
             BulletState(1, 3, 1, Direction.RIGHT)]
    for order in (shots, shots[::-1]):
        s = step(board(walls={(3, 3): 1}, bullets=order))
        assert not s.walls and s.bullets == [BulletState(1, 3, 4, Direction.RIGHT)]


def test_projectiles_ignore_each_other_and_exit():
    s = board(bullets=[BulletState(1, 2, 1, Direction.RIGHT),
                       BulletState(2, 2, 4, Direction.LEFT),
                       BulletState(1, 1, 0, Direction.LEFT)])
    after = step(s)
    assert after.bullets == [BulletState(1, 2, 4, Direction.RIGHT),
                             BulletState(2, 2, 4, Direction.LEFT)]


@pytest.mark.parametrize("entry_hp", [1, 2])
def test_entry_hit_before_volley(entry_hp):
    s = board(bullets=[BulletState(2, 4, 3, Direction.UP),
                       BulletState(1, 0, 1, Direction.LEFT)])
    s.tanks[1].hp, s.bases[2].hp = entry_hp, 1
    after = step(s, Action.MOVE_LEFT)
    assert after.tanks[1].hp == entry_hp-1
    assert after.bases[2].hp == (1 if entry_hp == 1 else 0)
    assert GameEngine.winner(after) == (2 if entry_hp == 1 else 1)
    assert (after.turn_count, after.current_player) == (1, 2)


@pytest.mark.parametrize("second_distance", [1, 2])
def test_double_loss_only_in_same_substep(second_distance):
    s = board(bullets=[BulletState(1, 8, 7, Direction.RIGHT),
                       BulletState(1, 0, second_distance, Direction.LEFT)])
    s.bases[1].hp = s.bases[2].hp = 1
    after = step(s)
    assert after.bases[1].hp == 0
    assert after.bases[2].hp == (0 if second_distance == 1 else 1)
    assert GameEngine.is_terminal(after)
    assert GameEngine.winner(after) == (None if second_distance == 1 else 2)
    assert GameEngine.get_legal_actions(after, 2) == []
    with pytest.raises(ValueError):
        step(after)


def test_caps_and_rejection_do_not_consume_turn():
    s = board(config=GameConfig(9, 9, max_bullets_per_player=1, max_turns=1),
              bullets=[BulletState(1, 2, 0, Direction.LEFT)])
    before = deepcopy(s)
    assert GameEngine.get_legal_actions(s, 2) == []
    assert Action.FIRE not in GameEngine.get_legal_actions(s, 1)
    for pid, action in ((1, Action.FIRE), (2, Action.STAY), (0, Action.STAY), (1, "FIRE")):
        with pytest.raises(ValueError):
            GameEngine.apply_action(s, pid, action)
    assert s == before
    after = step(s)
    assert GameEngine.is_terminal(after) and GameEngine.winner(after) is None
    s.bullets = [BulletState(1, 0, 1, Direction.LEFT)]
    s.bases[2].hp = 1
    assert GameEngine.winner(step(s)) == 1


def test_fire_available_again_after_bullet_exits():
    s = board(config=GameConfig(9, 9, max_bullets_per_player=1),
              bullets=[BulletState(1, 2, 0, Direction.LEFT)])
    assert Action.FIRE in GameEngine.get_legal_actions(step(step(s)), 1)


def test_clone_and_sibling_isolation():
    s = board(walls={(2, 2): 3}, bullets=[BulletState(2, 1, 2, Direction.RIGHT)])
    before = deepcopy(s)
    fired, stayed = step(s, Action.FIRE), step(s)
    assert (step(s), step(s, Action.FIRE)) == (stayed, fired)
    sibling = deepcopy(stayed)
    for isolated in (s.clone(), fired):
        isolated.tanks[1].hp = 0
        isolated.bases[2].col = 3
        isolated.walls.clear()
        isolated.bullets[0].row = 8
        isolated.bullets.clear()
        isolated.turn_count = 77
    assert s == before and stayed == sibling


@pytest.mark.parametrize("changes", [
    {"current_player": 3}, {"turn_count": -1}, {"rows": 0}, {"tanks": {}},
    {"walls": {(4, 4): 1}}, {"walls": {(0, 9): 1}}, {"walls": {(3, 3): 0}},
    {"config": GameConfig(9, 8)}, {"config": GameConfig(9, 9, max_turns=0)},
    {"bullets": [BulletState(3, 0, 0, Direction.UP)]},
])
def test_invalid_fixture_rejected(changes):
    with pytest.raises(ValueError):
        board(**changes)
