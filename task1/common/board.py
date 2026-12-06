class Board:
    EMPTY = -1   

    def __init__(self, n, queens=None):
        self._n = n
        self._queens = list(queens) if queens is not None else [Board.EMPTY] * n

    @property
    def n(self):
        return self._n

    @property
    def queens(self):
        return list(self._queens)          

    def row_of(self, col):
        return self._queens[col]

    # Mutator: place (or move) the queen of column col to row row
    def place(self, col, row):
        self._queens[col] = row

    # Attack rule
    @staticmethod
    def attacks(h1, c1, h2, c2):
        return h1 == h2 or abs(h1 - h2) == abs(c1 - c2)

    def conflicts_at(self, row, col):
        count = 0
        for other in range(self._n):
            r = self._queens[other]
            if other != col and r != Board.EMPTY and Board.attacks(row, col, r, other):
                count += 1
        return count

    # Columns whose queen is currently under attack
    def conflicted_columns(self):
        return [c for c in range(self._n) if self.conflicts_at(self._queens[c], c) > 0]

    # All N queens placed and no pair attacks each other
    def is_valid(self):
        if Board.EMPTY in self._queens:
            return False
        return len(self.conflicted_columns()) == 0

    # Output formatting
    def solution_text(self, limit=None):
        if limit is None or self._n <= limit:
            return str(self._queens)
        return str(self._queens[:limit])[:-1] + ", ...]"

    def __str__(self):
        w = len(str(self._n - 1))                       
        cols = " ".join(str(c).rjust(w) for c in range(self._n))
        lines = [" " * (w + 4) + cols,                     
                 " " * (w + 2) + "+" + "-" * (len(cols) + 1)]
        for row in range(self._n):
            cells = " ".join(("Q" if self._queens[c] == row else ".").rjust(w) for c in range(self._n))
            lines.append(f"{str(row).rjust(w)}  | {cells}")
        return "\n".join(lines)
