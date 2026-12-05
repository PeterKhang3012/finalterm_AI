# Chạy (đứng ở thư mục nqueens/):   python -m task3.run
# So sánh Min-Conflicts chuẩn với bản có heuristic chọn biến.
#
# SO SÁNH CÔNG BẰNG: ở lần chạy thứ t, CẢ HAI thuật toán dùng cùng seed = t
# -> xuất phát từ CÙNG 1 phép gán ban đầu. Khác biệt chỉ do cách chọn biến.

from task3.min_conflicts import MinConflictsSolver
from task3.heuristic_min_conflicts import HeuristicMinConflictsSolver

SIZES = [8, 16, 32, 64, 100]     # các giá trị N cần thử
REPEATS = 20                     # số lần chạy cho mỗi N
MAX_STEPS = 10_000               # số bước tối đa trước khi bỏ cuộc
ALGORITHMS = [MinConflictsSolver, HeuristicMinConflictsSolver]
HEADERS = ["Thuật toán", "N", "Thành công", "Số bước TB", "Thời gian TB (s)"]


def print_table(headers, rows):
    """In danh sách rows thành bảng có khung, các cột thẳng hàng."""
    widths = [max(len(str(x)) for x in [h] + [r[i] for r in rows]) for i, h in enumerate(headers)]

    def line(left, mid, right):
        return left + mid.join("─" * (w + 2) for w in widths) + right

    def row_text(cells):
        parts = []
        for i, (c, w) in enumerate(zip(cells, widths)):
            # cột đầu (tên thuật toán) căn trái, các cột số căn phải
            parts.append(str(c).ljust(w) if i == 0 else str(c).rjust(w))
        return "│ " + " │ ".join(parts) + " │"

    print(line("┌", "┬", "┐"))
    print(row_text(headers))
    print(line("├", "┼", "┤"))
    for r in rows:
        print(row_text(r))
    print(line("└", "┴", "┘"))


def main():
    # ---- Phần 1: lời giải mẫu ----
    result = HeuristicMinConflictsSolver(seed=0).solve(8)
    print("LỜI GIẢI MẪU (N = 8, bản heuristic)")
    print(result.board)
    print(f"Hợp lệ: {'Có' if result.success else 'Không'}  |  "
          f"Số bước: {result.info['steps']}  |  "
          f"Thời gian: {result.elapsed:.4f} s\n")

    # ---- Phần 2: thực nghiệm, in bảng ----
    print(f"SO SÁNH 2 THUẬT TOÁN ({REPEATS} lần chạy / mỗi N, max_steps = {MAX_STEPS})")
    rows = []
    for n in SIZES:
        for algorithm in ALGORITHMS:
            # lần chạy thứ t dùng seed = t cho cả 2 thuật toán (đa hình: cùng gọi solve)
            results = [algorithm(max_steps=MAX_STEPS, seed=t).solve(n) for t in range(REPEATS)]
            success = sum(1 for r in results if r.success)
            avg_steps = sum(r.info["steps"] for r in results) / REPEATS
            avg_time = sum(r.elapsed for r in results) / REPEATS
            rows.append([algorithm.name, n, f"{success}/{REPEATS}", f"{avg_steps:.1f}", f"{avg_time:.4f}"])

    print_table(HEADERS, rows)


if __name__ == "__main__":
    main()
