# ======================================================================
#  Biến mệnh đề:  x(hang, cot) = True  <=>  ô đó có hậu.
#  PySAT chỉ nhận biến là số nguyên dương, nên đánh số:
#
#        id = hang * N + cot + 1
#
#  Ví dụ N = 4:
#        cot:   0   1   2   3
#   hang 0:     1   2   3   4
#   hang 1:     5   6   7   8
#   hang 2:     9  10  11  12
#   hang 3:    13  14  15  16
#
#  Số âm = phủ định:  -6  nghĩa là  NOT x(1,1)  (ô (1,1) trống).
#
#  OOP: tách việc "đánh số" ra 1 lớp riêng (Single Responsibility)
#  -> các lớp ràng buộc và SAT solver dùng chung, không ai phải tự tính.
# ======================================================================


class VariableMapper:

    def __init__(self, n):
        self._n = n

    @property
    def n(self):
        return self._n

    @property
    def num_vars(self):
        return self._n * self._n

    def to_var(self, row, col):
        return row * self._n + col + 1

    def to_cell(self, var_id):
        var_id = abs(var_id) - 1
        return var_id // self._n, var_id % self._n

    def literal_to_text(self, lit):
        r, c = self.to_cell(lit)
        return ("NOT " if lit < 0 else "") + f"x({r},{c})"
