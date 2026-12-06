import random
from common.board import Board
from common.solver import Solver
from task3.csp import NQueensCSP


class MinConflictsSolver(Solver):
    name = "Min-Conflicts"

    def __init__(self, max_steps=10_000, seed=None):
        self._max_steps = max_steps
        self._rng = random.Random(seed)    # same seed -> same initial state

    def _initial_assignment(self, csp):
        return {var: self._rng.choice(csp.domain(var)) for var in csp.variables}

    def _select_variable(self, csp, current, conflicted):
        return self._rng.choice(conflicted)

    def _select_value(self, csp, current, var):
        scores = {v: csp.conflicts(var, v, current) for v in csp.domain(var)}
        best = min(scores.values())
        return self._rng.choice([v for v, s in scores.items() if s == best])

    def _run(self, n):
        csp = NQueensCSP(n)
        current = csp.make_assignment(self._initial_assignment(csp))  # (1) with counters
        for step in range(self._max_steps):
            conflicted = csp.conflicted_variables(current)
            if not conflicted:                                        # (2) solution found
                return self._to_board(n, current), {"steps": step}
            var = self._select_variable(csp, current, conflicted)     # (3)
            value = self._select_value(csp, current, var)             # (4)
            current.assign(var, value)                                # (5) + update counters
        return None, {"steps": self._max_steps}                       # (6) failure

    @staticmethod
    def _to_board(n, assignment):
        return Board(n, [assignment[col] for col in range(n)])
