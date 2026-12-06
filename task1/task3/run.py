from common.table_printer import TablePrinter
from common.task_runner import TaskRunner
from task3.min_conflicts import MinConflictsSolver
from task3.heuristic_min_conflicts import HeuristicMinConflictsSolver


class Task3Experiment(TaskRunner):

    title = "Task 3 – Min-Conflicts"
    HEADERS = ["Algorithm", "N", "Success", "Avg. steps", "Avg. time (s)"]

    def __init__(self, sizes=(8, 16, 32, 64, 100, 200, 500), repeats=20,
                 max_steps=1_000, example_n=8):
        self._sizes = sizes            # N values to test
        self._repeats = repeats        # runs per N (the algorithm is stochastic)
        self._max_steps = max_steps    # step limit before giving up
        self._example_n = example_n    # N of the sample solution
        # POLYMORPHISM: two different solver classes used through the same interface
        self._algorithms = [MinConflictsSolver, HeuristicMinConflictsSolver]

    def run(self):
        self.print_heading(self.title)
        self.show_example()
        self.run_experiment()

    # 1) Sample solution
    def show_example(self):
        result = HeuristicMinConflictsSolver(max_steps=self._max_steps, seed=0).solve(self._example_n)
        print(f"SAMPLE SOLUTION (N = {self._example_n}, heuristic variant)")
        print(result.board)
        print(f"Valid: {'Yes' if result.success else 'No'}  |  "
              f"Steps: {result.info['steps']}  |  "
              f"Time: {result.elapsed:.4f} s\n")

    # 2) Experiment: each (algorithm, N) pair is run `repeats` times and averaged
    def run_experiment(self):
        print(f"COMPARISON OF THE TWO ALGORITHMS ({self._repeats} runs per N, "
              f"max_steps = {self._max_steps})")
        table = TablePrinter(self.HEADERS, left_columns=[0])
        for n in self._sizes:
            for algorithm in self._algorithms:
                # run t uses seed = t for both algorithms
                results = [algorithm(max_steps=self._max_steps, seed=t).solve(n)
                           for t in range(self._repeats)]
                success = sum(1 for r in results if r.success)
                avg_steps = sum(r.info["steps"] for r in results) / self._repeats
                avg_time = sum(r.elapsed for r in results) / self._repeats
                table.add_row([algorithm.name, n, f"{success}/{self._repeats}",
                               f"{avg_steps:.1f}", f"{avg_time:.4f}"])
        table.print()


if __name__ == "__main__":
    Task3Experiment().run()
