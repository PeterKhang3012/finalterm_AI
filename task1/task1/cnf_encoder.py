from task1.variable_mapper import VariableMapper
from task1.constraints import RowConstraint, ColumnConstraint, DiagonalConstraint


class CNFEncoder:

    def __init__(self, n):
        self._mapper = VariableMapper(n)
        self._constraints = [
            RowConstraint(self._mapper),
            ColumnConstraint(self._mapper),
            DiagonalConstraint(self._mapper),
        ]

    @property
    def mapper(self):
        return self._mapper

    def encode(self):
        """Trả về toàn bộ mệnh đề CNF (list các list số nguyên)."""
        clauses = []
        for constraint in self._constraints:          # đa hình: mỗi lớp tự sinh mệnh đề
            clauses += constraint.clauses()
        return clauses

    def statistics(self):
        """Số mệnh đề theo từng nhóm ràng buộc (để ghi báo cáo)."""
        stats = {c.name: len(c.clauses()) for c in self._constraints}
        stats["Tổng"] = sum(stats.values())
        return stats

    @staticmethod
    def expected_total(n):
        """Công thức tính tay, dùng để đối chiếu."""
        return n + n * n * (n - 1) + n * (n - 1) * (2 * n - 1) // 3
