from collections import Counter

from core.constants import ACTION_TO_DIRECTION, BULLET_SPEED, DAMAGE_PER_HIT, Action
from core.game_state import BulletState, GameState


class GameEngine:
    @staticmethod
    def _lost(state: GameState, pid: int) -> bool:
        return state.tanks[pid].hp <= 0 or state.bases[pid].hp <= 0

    @classmethod
    def winner(cls, state: GameState) -> int | None:
        lost_one, lost_two = cls._lost(state, 1), cls._lost(state, 2)
        if lost_one == lost_two:
            return None
        return 2 if lost_one else 1

    @classmethod
    def is_terminal(cls, state: GameState) -> bool:
        cap = state.config.max_turns
        return (cls._lost(state, 1) or cls._lost(state, 2)
                or (cap is not None and state.turn_count >= cap))

    @classmethod
    def get_legal_actions(cls, state: GameState, pid: int) -> list[Action]:
        if type(pid) is not int or pid not in (1, 2):
            raise ValueError("Unknown player")
        if pid != state.current_player or cls.is_terminal(state):
            return []
        actions = list(Action)
        cap = state.config.max_bullets_per_player
        if cap is not None and sum(b.owner_id == pid for b in state.bullets) >= cap:
            actions.remove(Action.FIRE)
        return actions

    @classmethod
    def apply_action(cls, state: GameState, pid: int, action: Action) -> GameState:
        if action not in cls.get_legal_actions(state, pid):
            raise ValueError("Illegal action for this turn")
        child = state.clone()
        tank = child.tanks[pid]
        if action in ACTION_TO_DIRECTION:
            tank.direction = ACTION_TO_DIRECTION[action]
            dr, dc = tank.direction.value
            dest = tank.row + dr, tank.col + dc
            solids = cls._pieces_by_cell(child)
            if child.contains(*dest) and dest not in solids and dest not in child.walls:
                tank.row, tank.col = dest
                remaining = [b for b in child.bullets if (b.row, b.col) != dest]
                hits = len(child.bullets) - len(remaining)
                tank.hp = max(0, tank.hp - hits * DAMAGE_PER_HIT)
                child.bullets = remaining
        elif action == Action.FIRE:
            child.bullets.append(BulletState(pid, tank.row, tank.col, tank.direction))

        for _ in range(BULLET_SPEED):
            if cls.is_terminal(child) or not child.bullets:
                break
            cls._advance_one_cell(child, pid)
        child.turn_count += 1
        child.current_player = 3 - pid
        return child

    @staticmethod
    def _pieces_by_cell(state):
        return {(piece.row, piece.col): piece for pieces in (state.tanks, state.bases)
                for piece in pieces.values() if piece.hp > 0}

    @classmethod
    def _advance_one_cell(cls, state: GameState, pid: int) -> None:
        pieces = cls._pieces_by_cell(state)
        hits = Counter()
        remaining = []
        for bullet in state.bullets:
            if bullet.owner_id == pid:
                dr, dc = bullet.direction.value
                bullet.row += dr
                bullet.col += dc
                cell = bullet.row, bullet.col
                if not state.contains(*cell):
                    continue
                if cell in state.walls or cell in pieces:
                    hits[cell] += 1
                    continue
            remaining.append(bullet)
        state.bullets = remaining
        for cell, count in hits.items():
            damage = count * DAMAGE_PER_HIT
            if cell in pieces:
                piece = pieces[cell]
                piece.hp = max(0, piece.hp - damage)
            else:
                state.walls[cell] -= damage
                if state.walls[cell] <= 0:
                    del state.walls[cell]
