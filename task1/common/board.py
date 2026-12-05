class Board:
    EMPTY = -1   # hằng số: cột chưa đặt hậu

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

    # thay đổi bàn cờ
    def place(self, col, row):
        """Đặt (hoặc dời) hậu của cột col sang hàng row."""
        self._queens[col] = row

    #luật cờ 
    @staticmethod
    def attacks(h1, c1, h2, c2):
        return h1 == h2 or abs(h1 - h2) == abs(c1 - c2)

    def conflicts_at(self, row, col):
        """Số hậu ở CỘT KHÁC đang ăn ô (row, col). Bỏ qua cột chưa đặt."""
        count = 0
        for other in range(self._n):
            r = self._queens[other]
            if other != col and r != Board.EMPTY and Board.attacks(row, col, r, other):
                count += 1
        return count

    def conflicted_columns(self):
        """Danh sách các cột có hậu đang bị ăn."""
        return [c for c in range(self._n) if self.conflicts_at(self._queens[c], c) > 0]

    def is_valid(self):
        """Đủ N hậu và không cặp nào ăn nhau."""
        if Board.EMPTY in self._queens:
            return False
        return len(self.conflicted_columns()) == 0

    # hiển thị
    def __str__(self):
        lines = []
        for row in range(self._n):
            lines.append(" ".join("Q" if self._queens[c] == row else "." for c in range(self._n)))
        return "\n".join(lines)
