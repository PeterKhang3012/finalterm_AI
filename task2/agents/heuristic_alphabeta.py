from collections import deque
import math
import time
from typing import List, Optional
from core.constants import Action, ACTION_TO_DIRECTION
from core.game_engine import GameEngine
from agents.base_agent import BaseAgent, SearchStats
from agents.evaluator import StateEvaluator


class _SearchTimeout(Exception):
    """Internal exception used to stop deepening cleanly when time budget expires."""
    pass


class HeuristicAlphaBetaAgent(BaseAgent):
    """Configuration 4: Heuristic Minimax + Alpha-Beta + Move Ordering + Iterative Deepening."""

    def __init__(
        self,
        player_id: int,
        max_depth: int = 4,
        time_limit: Optional[float] = 0.25,
        use_move_ordering: bool = True,
        name: str = "HeuristicAlphaBeta",
    ):
        super().__init__(player_id, name=name)
        self.max_depth = max_depth
        self.time_limit = time_limit
        self.use_move_ordering = use_move_ordering
        self.evaluator = StateEvaluator()
        self.last_best_value = None
        self._deadline: Optional[float] = None
        self._recent_sigs = deque(maxlen=10)

    @property
    def time_limit(self) -> Optional[float]:
        return self._time_limit

    @time_limit.setter
    def time_limit(self, value: Optional[float]) -> None:
        if value is not None and (not math.isfinite(value) or value < 0):
            raise ValueError("time_limit must be None or a finite nonnegative number")
        self._time_limit = value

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

        legal_actions = self._filter_redundant_actions(state, self.player_id)
        if not legal_actions:
            self.last_stats.execution_time = time.perf_counter() - start_time
            return Action.STAY
        if len(legal_actions) == 1:
            self.last_stats.execution_time = time.perf_counter() - start_time
            return legal_actions[0]

        # Mode A: Fixed depth (used for fair same-depth benchmarking)
        if self.time_limit is None:
            self._deadline = None
            best_action, best_val = self._search_root(
                state, legal_actions, self.max_depth, pv_action=None
            )
            self._recent_sigs.append(self._state_sig(state))
            self.last_best_value = best_val
            self.last_stats.depth_reached = self.max_depth
            self.last_stats.execution_time = time.perf_counter() - start_time
            return best_action

        # Mode B: Real-time Iterative Deepening with strict time budget
        self._deadline = start_time + self.time_limit
        best_action = legal_actions[0]
        best_val = None
        completed_depth = 0

        for depth in range(1, self.max_depth + 1):
            try:
                cand_action, cand_val = self._search_root(
                    state, legal_actions, depth, pv_action=best_action
                )
                best_action = cand_action
                best_val = cand_val
                completed_depth = depth
                # Stop early if a forced win is already found
                if best_val >= 9000.0:
                    break
            except _SearchTimeout:
                # Discard incomplete depth result and keep previous completed depth
                break

        if completed_depth > 0:
            self._recent_sigs.append(self._state_sig(state))

        self.last_best_value = best_val
        self.last_stats.depth_reached = completed_depth
        self.last_stats.execution_time = time.perf_counter() - start_time
        return best_action

    def _search_root(
        self,
        state,
        legal_actions: List[Action],
        depth: int,
        pv_action: Optional[Action],
    ):
        ordered = self._order_actions(state, self.player_id, legal_actions, pv_action)
        self._iteration_depth = depth
        best_action = ordered[0]
        best_value = -math.inf
        alpha = -math.inf
        beta = math.inf

        for action in ordered:
            self._check_timeout()
            next_state = GameEngine.apply_action(state, self.player_id, action)
            value = self._alphabeta(next_state, depth - 1, alpha, beta, False)
            value = self._repetition_penalty(next_state, value)
            if value > best_value:
                best_value = value
                best_action = action
            if best_value > alpha:
                alpha = best_value

        return best_action, best_value

    def _alphabeta(
        self, state, depth: int, alpha: float, beta: float, is_maximizing: bool
    ) -> float:
        self._check_timeout()
        self.last_stats.record_visit(self._iteration_depth - depth)

        if GameEngine.is_terminal(state):
            return self.evaluator.evaluate_terminal(state, self.player_id, depth)

        if depth == 0:
            return self.evaluator.evaluate_heuristic(state, self.player_id, depth)

        current_pid = self.player_id if is_maximizing else self.opponent_id
        legal_actions = self._filter_redundant_actions(state, current_pid)
        if not legal_actions:
            return self.evaluator.evaluate_heuristic(state, self.player_id, depth)

        ordered = self._order_actions(state, current_pid, legal_actions, pv_action=None)

        if is_maximizing:
            value = -math.inf
            for action in ordered:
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
            for action in ordered:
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

    def _check_timeout(self):
        if self._deadline is not None and time.perf_counter() >= self._deadline:
            raise _SearchTimeout()

    def _filter_redundant_actions(self, state, pid: int) -> List[Action]:
        """Removes blocked move actions that change neither position nor facing direction."""
        raw_actions = GameEngine.get_legal_actions(state, pid)
        tank = state.tanks[pid]
        opp_id = 2 if pid == 1 else 1
        opp_tank = state.tanks[opp_id]
        base1 = state.bases[1]
        base2 = state.bases[2]

        filtered = []
        for action in raw_actions:
            if action in ACTION_TO_DIRECTION:
                target_dir = ACTION_TO_DIRECTION[action]
                dr, dc = target_dir.value
                nr, nc = tank.row + dr, tank.col + dc
                blocked = (
                    not (0 <= nr < state.rows and 0 <= nc < state.cols)
                    or (nr, nc) in state.walls
                    or (nr, nc) == (opp_tank.row, opp_tank.col)
                    or (nr, nc) == (base1.row, base1.col)
                    or (nr, nc) == (base2.row, base2.col)
                )
                if blocked and tank.direction == target_dir:
                    continue
            filtered.append(action)
        return filtered if filtered else raw_actions

    def _order_actions(
        self,
        state,
        pid: int,
        actions: List[Action],
        pv_action: Optional[Action],
    ) -> List[Action]:
        """Fast O(1)-per-action Move Ordering to maximize Alpha-Beta cutoffs."""
        if not self.use_move_ordering:
            return actions

        tank = state.tanks[pid]
        opp_id = 2 if pid == 1 else 1
        opp_tank = state.tanks[opp_id]
        opp_base = state.bases[opp_id]

        def priority(action: Action) -> int:
            if pv_action is not None and action == pv_action:
                return 1000
            if action == Action.FIRE:
                if self.evaluator._is_facing(tank, opp_tank.row, opp_tank.col):
                    return 90
                if self.evaluator._is_facing(tank, opp_base.row, opp_base.col):
                    return 85
                return 45
            if action == Action.STAY:
                return 0

            # Prioritize moves that reduce distance to enemy base/tank
            dr, dc = ACTION_TO_DIRECTION[action].value
            nr, nc = tank.row + dr, tank.col + dc
            curr_dist = self.evaluator.manhattan(tank.row, tank.col, opp_base.row, opp_base.col)
            new_dist = self.evaluator.manhattan(nr, nc, opp_base.row, opp_base.col)
            return 60 if new_dist < curr_dist else 30

        return sorted(actions, key=priority, reverse=True)