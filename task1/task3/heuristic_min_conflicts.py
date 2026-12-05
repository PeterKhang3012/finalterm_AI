# =====================================================================
#  HEURISTIC ĐỀ XUẤT: "Max-Conflicts + Tabu + Random walk"
#
#  (a) Chọn biến có SỐ XUNG ĐỘT LỚN NHẤT  
#        - MRV (trang 25): chọn biến "khó" nhất trước (fail-first)
#        - Degree heuristic (trang 26): chọn biến dính tới nhiều ràng buộc nhất
#      Trong tìm kiếm cục bộ, biến "khó" nhất là biến đang vi phạm NHIỀU
#      ràng buộc nhất -> sửa nó trước thì tổng xung đột giảm nhanh nhất.
#
#  (b) Danh sách TABU (trang 31)
#      Nhớ tabu_size biến vừa sửa gần nhất, tạm thời KHÔNG chọn lại
#      -> tránh sửa đi sửa lại 1 biến.
#
#  (c) RANDOM WALK với xác suất p (trang31)
#      Với xác suất p, chọn ngẫu nhiên 
#  KẾT LUẬN : tabu_size = 2, p = 0.2
# ======================================================================
from collections import deque
from task3.min_conflicts import MinConflictsSolver


class HeuristicMinConflictsSolver(MinConflictsSolver):
    name = "Min-Conflicts + heuristic"

    def __init__(self, max_steps=10_000, seed=None, tabu_size=2, walk_prob=0.2):
        super().__init__(max_steps, seed)      
        self._tabu_size = tabu_size
        self._walk_prob = walk_prob
        self._tabu = deque()

    def _run(self, n):
        self._tabu = deque()                    # làm mới tabu mỗi lần giải
        return super()._run(n)                  # vòng lặp giữ nguyên như lớp cha

    def _select_variable(self, csp, current, conflicted):
        # (c) random walk: với xác suất p, chọn ngẫu nhiên như bản chuẩn
        if self._rng.random() < self._walk_prob:
            var = super()._select_variable(csp, current, conflicted)
        else:
            # (b) bỏ các biến đang trong tabu (nếu bỏ hết thì thôi không bỏ)
            candidates = [x for x in conflicted if x not in self._tabu] or conflicted
            # (a) chọn biến xung đột nhiều nhất
            scores = {x: csp.conflicts(x, current[x], current) for x in candidates}
            worst = max(scores.values())
            var = self._rng.choice([x for x, s in scores.items() if s == worst])

        self._tabu.append(var)                  # ghi nhớ biến vừa chọn
        if len(self._tabu) > self._tabu_size:
            self._tabu.popleft()                # quên biến cũ nhất
        return var
