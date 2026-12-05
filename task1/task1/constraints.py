from abc import ABC, abstractmethod

class Constraint(ABC):
    name = "Constraint"

    def __init__(self, mapper):
        self._mapper = mapper           # dùng VariableMapper để đổi ô => số

    @staticmethod
    def at_least_one(variables):
        return [list(variables)]

    @staticmethod
    def at_most_one(variables):
        clauses = []
        for i in range(len(variables)):
            for j in range(i + 1, len(variables)):      # mọi cặp (i, j), i < j
                clauses.append([-variables[i], -variables[j]])
        return clauses

    @abstractmethod
    def clauses(self):
        """Trả về danh sách mệnh đề CNF của ràng buộc này."""


class RowConstraint(Constraint):
    """R1 + R2: mỗi hàng có ĐÚNG 1 hậu."""
    name = "Hàng (R1+R2)"

    def clauses(self):
        n, result = self._mapper.n, []
        for row in range(n):
            cells = [self._mapper.to_var(row, col) for col in range(n)]
            result += self.at_least_one(cells)
            result += self.at_most_one(cells)
        return result


class ColumnConstraint(Constraint):
    """R3: mỗi cột có NHIỀU NHẤT 1 hậu."""
    name = "Cột (R3)"

    def clauses(self):
        n, result = self._mapper.n, []
        for col in range(n):
            cells = [self._mapper.to_var(row, col) for row in range(n)]
            result += self.at_most_one(cells)
        return result


class DiagonalConstraint(Constraint):
    """R4: mỗi đường chéo có NHIỀU NHẤT 1 hậu.

    Chéo "\\" : các ô có  hang - cot  bằng nhau
    Chéo "/"  : các ô có  hang + cot  bằng nhau
    """
    name = "Chéo (R4)"

    def clauses(self):
        n = self._mapper.n
        groups = {} # khoá -> danh sách ô cùng chéo
        for row in range(n):
            for col in range(n):
                var = self._mapper.to_var(row, col)
                groups.setdefault(("\\", row - col), []).append(var)
                groups.setdefault(("/", row + col), []).append(var)
        result = []
        for cells in groups.values():
            result += self.at_most_one(cells)
        return result
