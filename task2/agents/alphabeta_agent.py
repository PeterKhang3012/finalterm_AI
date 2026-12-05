from collections import deque
import math
import time
from core.constants import Action
from core.game_engine import GameEngine
from agents.base_agent import BaseAgent, SearchStats
from agents.evaluator import StateEvaluator


class AlphaBetaAgent(BaseAgent):
    """Configuration 2: Alpha-Beta Pruning Search (basic evaluation)."""

    def __init__(self, player_id: int, max_depth: int = 3, name: str = "AlphaBeta"):
        super().__init__(player_id, name=name)
        self.max_depth = max_depth
        self.evaluator = StateEvaluator()
        self.last_best_value = None
        self._recent_poses = deque(maxlen=8)

    def get_action(self, state) -> Action:
        start_time = time.perf_counter()
        self.last_stats = SearchStats(requested_depth=self.max_depth)
        self.last_best_value = None

        legal_actions = GameEngine.get_legal_actions(state, self.player_id)
        if not legal_actions:
            self.last_stats.execution_time = time.perf_counter() - start_time
            return Action.STAY

        ordered_actions = self.evaluator.order_tiebreak_actions(
            state, self.player_id, legal_actions, self._recent_poses
        )
        best_action = ordered_actions[0]
        best_value = -math.inf
        alpha = -math.inf
        beta = math.inf

        for action in ordered_actions:
            next_state = GameEngine.apply_action(state, self.player_id, action)
            value = self._alphabeta(
                next_state, self.max_depth - 1, alpha, beta, is_maximizing=False
            )
            if value > best_value:
                best_value = value
                best_action = action
            if best_value > alpha:
                alpha = best_value

        tank = state.tanks[self.player_id]
        self._recent_poses.append((tank.row, tank.col, tank.direction))

        self.last_best_value = best_value
        self.last_stats.depth_reached = self.max_depth
        self.last_stats.execution_time = time.perf_counter() - start_time
        return best_action

    def _alphabeta(
        self, state, depth: int, alpha: float, beta: float, is_maximizing: bool
    ) -> float:
        self.last_stats.record_visit(self.max_depth - depth)

        if GameEngine.is_terminal(state):
            return self.evaluator.evaluate_terminal(state, self.player_id, depth)

        if depth == 0:
            return self.evaluator.evaluate_basic(state, self.player_id)

        current_pid = self.player_id if is_maximizing else self.opponent_id
        legal_actions = GameEngine.get_legal_actions(state, current_pid)
        if not legal_actions:
            return self.evaluator.evaluate_basic(state, self.player_id)

        if is_maximizing:
            value = -math.inf
            for action in legal_actions:
                next_state = GameEngine.apply_action(state, current_pid, action)
                child_val = self._alphabeta(next_state, depth - 1, alpha, beta, False)
                if child_val > value:
                    value = child_val
                if value > alpha:
                    alpha = value
                if alpha >= beta:
                    self.last_stats.pruned_branches += 1
                    break
            return value
        else:
            value = math.inf
            for action in legal_actions:
                next_state = GameEngine.apply_action(state, current_pid, action)
                child_val = self._alphabeta(next_state, depth - 1, alpha, beta, True)
                if child_val < value:
                    value = child_val
                if value < beta:
                    beta = value
                if alpha >= beta:
                    self.last_stats.pruned_branches += 1
                    break
            return value