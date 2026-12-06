from common.table_printer import TablePrinter
from common.task_runner import TaskRunner
from task1.cnf_encoder import CNFEncoder


class Task1Demo(TaskRunner):

    title = "Task 1 – Encoding N-Queens as CNF"

    def __init__(self, example_n=4, example_limit=12, sizes=(4, 8, 16, 32, 64)):
        self._example_n = example_n          # N used to print sample clauses
        self._example_limit = example_limit  # number of sample clauses to print
        self._sizes = sizes                  # N values in the statistics table

    def run(self):
        self.print_heading(self.title)
        self._show_example()
        self._show_statistics()

    # 1) Print the first clauses in readable form, e.g. [-1, -2] -> NOT x(0,0) OR NOT x(0,1)
    def _show_example(self):
        encoder = CNFEncoder(self._example_n)
        clauses = encoder.encode()
        print(f"N = {self._example_n}: {len(clauses)} clauses. "
              f"First {self._example_limit} clauses:")
        for clause in clauses[:self._example_limit]:
            text = " OR ".join(encoder.mapper.literal_to_text(lit) for lit in clause)
            print(f"   {str(clause):16} = {text}")

    # 2) Clause count per constraint group, cross-checked against the closed-form formula
    def _show_statistics(self):
        print("\nNUMBER OF VARIABLES AND CLAUSES BY N")
        table = TablePrinter(["N", "Variables", "Row (R1+R2)", "Column (R3)",
                              "Diagonal (R4)", "Total", "Formula"])
        for n in self._sizes:
            encoder = CNFEncoder(n)
            s = encoder.statistics()
            table.add_row([n, encoder.mapper.num_vars, s["Row (R1+R2)"], s["Column (R3)"],
                           s["Diagonal (R4)"], s["Total"], CNFEncoder.expected_total(n)])
        table.print()


if __name__ == "__main__":
    Task1Demo().run()
