from collections import deque
import math
import time
from core.constants import Action
from core.game_engine import GameEngine
from agents.base_agent import BaseAgent, SearchStats
from agents.evaluator import StateEvaluator


class HeuristicMinimaxAgent(BaseAgent):
    """Configuration 3: Depth-limited Minimax using full strategic Eval(s)."""

    def __init__(
        self, player_id: int, max_depth: int = 3, name: str = "HeuristicMinimax"
    ):
        super().__init__(player_id, name=name)
        self.max_depth = max_depth
        self.evaluator = StateEvaluator()
        self.last_best_value = None
        self._recent_sigs = deque(maxlen=10)

    def _state_sig(self, state):
        t = state.tanks[self.player_id]
        return (
            t.row,
            t.col,
            t.direction,
            sum(state.walls.values()),
            state.tanks[self.opponent_id].hp,
            state.bases[self.opponent_id].hp,
        )

    def _repetition_penalty(self, next_state, value: float) -> float:
        if not self._recent_sigs or abs(value) >= 9000.0:
            return value
        sig = self._state_sig(next_state)
        reps = sum(1 for s in self._recent_sigs if s == sig)
        return value - reps * 35.0

    def get_action(self, state) -> Action:
        start_time = time.perf_counter()
        self.last_stats = SearchStats(requested_depth=self.max_depth)
        self.last_best_value = None

        legal_actions = GameEngine.get_legal_actions(state, self.player_id)
        if not legal_actions:
            self.last_stats.execution_time = time.perf_counter() - start_time
            return Action.STAY

        best_action = legal_actions[0]
        best_value = -math.inf

        for action in legal_actions:
            next_state = GameEngine.apply_action(state, self.player_id, action)
            value = self._minimax(next_state, self.max_depth - 1, is_maximizing=False)
            value = self._repetition_penalty(next_state, value)
            if value > best_value:
                best_value = value
                best_action = action

        self._recent_sigs.append(self._state_sig(state))

        self.last_best_value = best_value
        self.last_stats.depth_reached = self.max_depth
        self.last_stats.execution_time = time.perf_counter() - start_time
        return best_action

    def _minimax(self, state, depth: int, is_maximizing: bool) -> float:
        self.last_stats.record_visit(self.max_depth - depth)

        if GameEngine.is_terminal(state):
            return self.evaluator.evaluate_terminal(state, self.player_id, depth)

        if depth == 0:
            return self.evaluator.evaluate_heuristic(state, self.player_id, depth)

        current_pid = self.player_id if is_maximizing else self.opponent_id
        legal_actions = GameEngine.get_legal_actions(state, current_pid)
        if not legal_actions:
            return self.evaluator.evaluate_heuristic(state, self.player_id, depth)

        if is_maximizing:
            best_val = -math.inf
            for action in legal_actions:
                next_state = GameEngine.apply_action(state, current_pid, action)
                val = self._minimax(next_state, depth - 1, is_maximizing=False)
                if val > best_val:
                    best_val = val
            return best_val
        else:
            best_val = math.inf
            for action in legal_actions:
                next_state = GameEngine.apply_action(state, current_pid, action)
                val = self._minimax(next_state, depth - 1, is_maximizing=True)
                if val < best_val:
                    best_val = val
            return best_val