class TablePrinter:

    def __init__(self, headers, left_columns=()):
        self._headers = [str(h) for h in headers]
        self._left_columns = set(left_columns)  
        self._rows = []

    def add_row(self, cells):
        if len(cells) != len(self._headers):
            raise ValueError("Number of cells in a row must equal the number of columns")
        self._rows.append([str(c) for c in cells])

    def _widths(self):
        all_rows = [self._headers] + self._rows
        return [max(len(row[i]) for row in all_rows) for i in range(len(self._headers))]

    @staticmethod
    def _line(widths, left, mid, right):
        return left + mid.join("─" * (w + 2) for w in widths) + right

    def _row_text(self, cells, widths):
        parts = []
        for i, (cell, w) in enumerate(zip(cells, widths)):
            parts.append(cell.ljust(w) if i in self._left_columns else cell.rjust(w))
        return "│ " + " │ ".join(parts) + " │"

    def print(self):
        widths = self._widths()
        print(self._line(widths, "┌", "┬", "┐"))
        print(self._row_text(self._headers, widths))
        print(self._line(widths, "├", "┼", "┤"))
        for row in self._rows:
            print(self._row_text(row, widths))
        print(self._line(widths, "└", "┴", "┘"))
