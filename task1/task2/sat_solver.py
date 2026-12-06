import time
from common.board import Board
from common.solver import Solver
from task1.cnf_encoder import CNFEncoder


class SATSolver(Solver):
    name = "Glucose3"

    def _run(self, n):
        from pysat.solvers import Glucose3            

        # Step 1: build the CNF (Task 1) – encoding time is measured separately
        start = time.perf_counter()
        encoder = CNFEncoder(n)
        clauses = encoder.encode()
        encode_time = time.perf_counter() - start

        # Step 2: load the clauses into Glucose3 and solve – this is the "solver running time"
        start = time.perf_counter()
        with Glucose3(bootstrap_with=clauses) as sat:
            found = sat.solve()
            model = sat.get_model() if found else None
        solve_time = time.perf_counter() - start

        # Step 3: decode the model
        board = self._decode(n, model, encoder.mapper) if found else None
        info = {
            "num_vars": encoder.mapper.num_vars,
            "num_clauses": len(clauses),
            "encode_time": encode_time,     # CNF encoding time (seconds)
            "solve_time": solve_time,       # Glucose3 load + solve time (seconds)
        }
        return board, info

    @staticmethod
    def _decode(n, model, mapper):
        """A POSITIVE literal in the model means that cell holds a queen -> place it on the Board."""
        board = Board(n)
        for lit in model:
            if lit > 0:
                row, col = mapper.to_cell(lit)
                board.place(col, row)
        return board
