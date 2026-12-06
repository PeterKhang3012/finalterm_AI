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
