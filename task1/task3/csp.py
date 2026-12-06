class Assignment:
    def __init__(self, n, values):
        self._n = n
        self._values = {}                      # {column: row}
        self._row = [0] * n                    # number of queens on each row
        self._diag1 = [0] * (2 * n - 1)        # main diagonal "\": index r - c + (n - 1)
        self._diag2 = [0] * (2 * n - 1)        # anti-diagonal "/": index r + c
        for var, value in values.items():
            self.assign(var, value)

    def __getitem__(self, var):
        return self._values[var]

    def __contains__(self, var):
        return var in self._values

    def as_dict(self):
        return dict(self._values)

    def _update_counters(self, col, row, delta):
        self._row[row] += delta
        self._diag1[row - col + self._n - 1] += delta
        self._diag2[row + col] += delta

    def assign(self, var, value):
        """Assign var = value (move the queen of column var to row value) and update the counters."""
        if var in self._values:
            self._update_counters(var, self._values[var], -1)   # remove the queen from its old cell
        self._values[var] = value
        self._update_counters(var, value, +1)                   # place the queen on its new cell

    def attackers(self, col, row):
        """Number of queens in OTHER columns attacking cell (row, col) – O(1), only 3 additions."""
        count = self._row[row] + self._diag1[row - col + self._n - 1] + self._diag2[row + col]
        if self._values.get(col) == row:       
            count -= 3
        return count


class NQueensCSP:

    def __init__(self, n):
        self._n = n
        self._variables = list(range(n))                              # X
        self._domains = {x: list(range(n)) for x in self._variables}  # D

    # Accessors for X (variables) and D (domains)
    @property
    def n(self):
        return self._n

    @property
    def variables(self):
        return list(self._variables)

    def domain(self, var):
        return list(self._domains[var])

    def neighbors(self, var):
        return [x for x in self._variables if x != var]

    # C: binary constraint between two variables
    @staticmethod
    def satisfies(xi, vi, xj, vj):
        """True if the queen of column xi on row vi and the queen of column xj on row vj do NOT attack each other."""
        different_row = vi != vj
        different_diagonal = abs(vi - vj) != abs(xi - xj)
        return different_row and different_diagonal

    # Build an assignment with incremental counters
    def make_assignment(self, values):
        return Assignment(self._n, values)

    # CONFLICTS(var, v, current, csp) (Lecture 08, p. 30)
    def conflicts(self, var, value, assignment):
        return assignment.attackers(var, value)

    def conflicted_variables(self, assignment):
        return [x for x in self._variables if self.conflicts(x, assignment[x], assignment) > 0]

    def is_complete(self, assignment):
        return all(x in assignment for x in self._variables)

    def is_solution(self, assignment):
        return self.is_complete(assignment) and not self.conflicted_variables(assignment)
