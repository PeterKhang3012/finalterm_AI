#  Ý TƯỞNG:
#    Task 1 đã biến bàn cờ thành "câu đố logic" CNF.
#    Glucose3 tìm cách gán True/False cho mọi biến sao cho MỌI mệnh đề
#    đều đúng. Tìm được -> "model": list số, dương = True, âm = False.
#
#    Bên trong Glucose3 chạy thuật toán CDCL:
#      đoán 1 biến -> suy ra hệ quả bắt buộc (unit propagation)
#      -> gặp mâu thuẫn thì học thêm mệnh đề mới và quay lui.
#
#  OOP:
#    - KẾ THỪA: SATSolver là lớp con của Solver (common/solver.py)
#      -> có sẵn solve(n), chỉ cần viết _run(n).
#    - KẾT HỢP: dùng CNFEncoder của Task 1 để tạo mệnh đề.
# ======================================================================
from common.board import Board
from common.solver import Solver
from task1.cnf_encoder import CNFEncoder


class SATSolver(Solver):

    name = "Glucose3"

    def _run(self, n):
        from pysat.solvers import Glucose3  # cài: pip install python-sat

        # Bước 1: tạo CNF (Task 1)
        encoder = CNFEncoder(n)
        clauses = encoder.encode()

        # Bước 2: nạp mệnh đề vào Glucose3 và giải
        with Glucose3(bootstrap_with=clauses) as sat:
            found = sat.solve()
            model = sat.get_model() if found else None

        # Bước 3: đọc kết quả
        board = self._decode(n, model, encoder.mapper) if found else None
        info = {"num_vars": encoder.mapper.num_vars, "num_clauses": len(clauses)}
        return board, info

    @staticmethod
    def _decode(n, model, mapper):
        """Biến nào DƯƠNG trong model = ô đó có hậu -> đặt lên Board."""
        board = Board(n)
        for lit in model:
            if lit > 0:
                row, col = mapper.to_cell(lit)
                board.place(col, row)
        return board
