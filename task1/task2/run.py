from common.table_printer import TablePrinter
from common.task_runner import TaskRunner
from task2.sat_solver import SATSolver


class Task2Experiment(TaskRunner):

    title = "Task 2 – Solving with Glucose3"
    HEADERS = ["N", "Variables", "Clauses", "Encoding (s)", "Glucose3 solve (s)",
               "Valid", "Solution (col → row)"]
    SOLUTION_LIMIT = 6        

    def __init__(self, sizes=(4, 8, 16, 32, 50, 64, 100), example_n=8):
        self._sizes = sizes           
        self._example_n = example_n    
        self._solver = SATSolver()     

    def run(self):
        self.print_heading(self.title)
        self.show_example()
        self.run_experiment()

    def show_example(self):
        result = self._solver.solve(self._example_n)
        print(f"SAMPLE SOLUTION (N = {self._example_n})")
        print(result.board)
        print(f"\nSolution (col → row): {result.board.solution_text()}")
        print(f"Valid: {'Yes' if result.success else 'No'}  |  "
              f"Clauses: {result.info['num_clauses']}  |  "
              f"Encoding: {result.info['encode_time']:.6f} s  |  "
              f"Glucose3 solve: {result.info['solve_time']:.6f} s\n")

    def run_experiment(self):
        print("GLUCOSE3 EXPERIMENT WITH INCREASING N")
        table = TablePrinter(self.HEADERS, left_columns=[6])
        for n in self._sizes:
            result = self._solver.solve(n)
            table.add_row([
                n,
                result.info["num_vars"],
                result.info["num_clauses"],
                f"{result.info['encode_time']:.6f}",
                f"{result.info['solve_time']:.6f}",
                "Yes" if result.success else "No",
                result.board.solution_text(self.SOLUTION_LIMIT) if result.board else "UNSAT",
            ])
        table.print()


if __name__ == "__main__":
    Task2Experiment().run()
