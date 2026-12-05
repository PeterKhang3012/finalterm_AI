# ======================================================================
#  (theo Lecture 08, trang 4–6)
#  Một CSP gồm 3 thành phần:
#    X = {X0, ..., X(N-1)}  : tập BIẾN       -> mỗi cột là 1 biến
#    D = {D0, ..., D(N-1)}  : tập MIỀN GIÁ TRỊ -> Di = {0, ..., N-1} (hàng đặt hậu)
#    C                      : tập RÀNG BUỘC  -> mỗi cặp cột (Xi, Xj), i != j:
#                               Xi != Xj                 (khác hàng)
#                               |Xi - Xj| != |i - j|     (khác đường chéo)
#    (Khác cột thì tự đúng vì mỗi cột chỉ có 1 biến = 1 quân hậu.)
# ======================================================================


class Assignment:
    def __init__(self, n, values):
        self._n = n
        self._values = {}                      # {cột: hàng}
        self._row = [0] * n                    # số hậu trên mỗi hàng
        self._diag1 = [0] * (2 * n - 1)        # chéo "\": chỉ số h - c + (n - 1)
        self._diag2 = [0] * (2 * n - 1)        # chéo "/": chỉ số h + c
        for var, value in values.items():
            self.assign(var, value)

    # đọc giá trị: current[var] 
    def __getitem__(self, var):
        return self._values[var]

    def __contains__(self, var):
        return var in self._values

    def as_dict(self):
        return dict(self._values)

    #cập nhật 3 mảng đếm 
    def _update_counters(self, col, row, delta):
        self._row[row] += delta
        self._diag1[row - col + self._n - 1] += delta
        self._diag2[row + col] += delta

    #Gán var = value (dời hậu cột var sang hàng value) và cập nhật bộ đếm
    def assign(self, var, value):
        if var in self._values:
            self._update_counters(var, self._values[var], -1)   # bỏ hậu ở chỗ cũ
        self._values[var] = value
        self._update_counters(var, value, +1)                   # đặt hậu ở chỗ mới

    def attackers(self, col, row):
        count = self._row[row] + self._diag1[row - col + self._n - 1] + self._diag2[row + col]
        if self._values.get(col) == row:       
            count -= 3
        return count

class NQueensCSP:
    def __init__(self, n):
        self._n = n
        self._variables = list(range(n))                              # X
        self._domains = {x: list(range(n)) for x in self._variables}  # D

    #truy cập X, D 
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

    #C: ràng buộc nhị phân giữa 2 biến (True nếu hậu cột xi ở hàng vi và hậu cột xj ở hàng vj KHÔNG ăn nhau)
    @staticmethod
    def satisfies(xi, vi, xj, vj):
        khac_hang = vi != vj
        khac_cheo = abs(vi - vj) != abs(xi - xj)
        return khac_hang and khac_cheo

    # tạo phép gán có bộ đếm
    def make_assignment(self, values):
        return Assignment(self._n, values)

    # CONFLICTS(var, v, current, csp)  (trang 30)
    def conflicts(self, var, value, assignment):
        return assignment.attackers(var, value)

    #Các biến đang vi phạm ít nhất 1 ràng buộc
    def conflicted_variables(self, assignment):
        return [x for x in self._variables if self.conflicts(x, assignment[x], assignment) > 0]

    def is_complete(self, assignment):
        return all(x in assignment for x in self._variables)

    #Solution = complete + consistent (trang 6)
    def is_solution(self, assignment):
        return self.is_complete(assignment) and not self.conflicted_variables(assignment)
