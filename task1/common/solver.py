import time
from abc import ABC, abstractmethod

class SolveResult:
    def __init__(self, solver_name, n, board, elapsed, info=None):
        self.solver_name = solver_name
        self.n = n
        self.board = board              
        self.elapsed = elapsed         
        self.info = info or {}          

    @property
    def success(self):
        return self.board is not None and self.board.is_valid()


class Solver(ABC):
    name = "Solver"

    def solve(self, n):
        start = time.perf_counter()
        board, info = self._run(n)                     
        elapsed = time.perf_counter() - start
        return SolveResult(self.name, n, board, elapsed, info)

    @abstractmethod
    def _run(self, n):
        """Abstract hook that subclasses MUST implement. Returns (Board or None, info dict)."""
