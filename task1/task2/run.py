from task2.sat_solver import SATSolver

SIZES = [4, 8, 16, 32, 50, 64, 100]  # các giá trị N cần thử
HEADERS = ["N", "Số biến", "Số mệnh đề", "Hợp lệ", "Thời gian (s)"]


def print_table(headers, rows):
    widths = [max(len(str(x)) for x in [h] + [r[i] for r in rows]) for i, h in enumerate(headers)]

    def line(left, mid, right):
        return left + mid.join("─" * (w + 2) for w in widths) + right

    def row_text(cells):
        return "│ " + " │ ".join(str(c).rjust(w) for c, w in zip(cells, widths)) + " │"

    print(line("┌", "┬", "┐"))
    print(row_text(headers))
    print(line("├", "┼", "┤"))
    for r in rows:
        print(row_text(r))
    print(line("└", "┴", "┘"))


def main():
    solver = SATSolver()

    # lời giải mẫu 
    result = solver.solve(8)
    print("LỜI GIẢI MẪU VỚI N = 8)")
    print(result.board)
    print(f"Hợp lệ: {'Có' if result.success else 'Không'}  |  "
          f"Số mệnh đề: {result.info['num_clauses']}  |  "
          f"Thời gian: {result.elapsed:.4f} s\n")

    #thực nghiệm, in bảng 
    print("THỰC NGHIỆM GLUCOSE3 VỚI N>=4 TĂNG DẦN")
    rows = []
    for n in SIZES:
        result = solver.solve(n)
        rows.append([
            n,
            result.info["num_vars"],
            result.info["num_clauses"],
            "Có" if result.success else "Không",
            f"{result.elapsed:.4f}",
        ])
    print_table(HEADERS, rows)


if __name__ == "__main__":
    main()