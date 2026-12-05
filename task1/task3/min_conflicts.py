#  Lecture 08, trang 30
# ======================================================================
#  function MIN-CONFLICTS(csp, max_steps) returns a solution or failure
#     current <- an initial complete assignment for csp          (1)
#     for i = 1 to max_steps do
#         if current is a solution for csp then return current    (2)
#         var <- a randomly chosen conflicted variable             (3)
#         value <- the value v for var that minimizes
#                  CONFLICTS(var, v, current, csp)                 (4)
#         set var = value in current                               (5)
#     return failure                                               (6)
#
#  Mỗi dòng (1)–(6) ứng với 1 dòng trong _run() bên dưới.
#  Bước (1), (3), (4) được tách thành 3 phương thức riêng:
#     _initial_assignment()   _select_variable()   _select_value()
#  để lớp con có thể GHI ĐÈ (override) đúng bước nó muốn cải tiến.
# ======================================================================
import random
from common.board import Board
from common.solver import Solver
from task3.csp import NQueensCSP


class MinConflictsSolver(Solver):
    name = "Min-Conflicts chuẩn"

    def __init__(self, max_steps=10_000, seed=None):
        self._max_steps = max_steps
        self._rng = random.Random(seed)    #cùng trạng thái ban đầu

    # (1) Phép gán ĐẦY ĐỦ ban đầu: mỗi biến nhận 1 giá trị NGẪU NHIÊN trong miền
    def _initial_assignment(self, csp):
        return {var: self._rng.choice(csp.domain(var)) for var in csp.variables}

    # (3) Chọn biến: NGẪU NHIÊN trong các biến đang xung đột
    def _select_variable(self, csp, current, conflicted):
        return self._rng.choice(conflicted)

    # (4) Chọn giá trị: v làm CONFLICTS(var, v) nhỏ nhất (hoà thì chọn ngẫu nhiên)
    def _select_value(self, csp, current, var):
        scores = {v: csp.conflicts(var, v, current) for v in csp.domain(var)}
        best = min(scores.values())
        return self._rng.choice([v for v, s in scores.items() if s == best])

    # Vòng lặp chính – bám sát mã giả
    def _run(self, n):
        csp = NQueensCSP(n)
        current = csp.make_assignment(self._initial_assignment(csp))  # (1) kèm bộ đếm
        for step in range(self._max_steps):
            conflicted = csp.conflicted_variables(current)
            if not conflicted:                                        # (2) là lời giải
                return self._to_board(n, current), {"steps": step}
            var = self._select_variable(csp, current, conflicted)     # (3)
            value = self._select_value(csp, current, var)             # (4)
            current.assign(var, value)                                # (5) + cập nhật bộ đếm
        return None, {"steps": self._max_steps}                       # (6) failure

    @staticmethod
    def _to_board(n, assignment):
        return Board(n, [assignment[col] for col in range(n)])
