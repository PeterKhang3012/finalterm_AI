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
        self._tabu = deque()                    
        return super()._run(n)                  

    def _select_variable(self, csp, current, conflicted):
        if self._rng.random() < self._walk_prob:
            var = super()._select_variable(csp, current, conflicted)
        else:
            candidates = [x for x in conflicted if x not in self._tabu] or conflicted
            scores = {x: csp.conflicts(x, current[x], current) for x in candidates}
            worst = max(scores.values())
            var = self._rng.choice([x for x, s in scores.items() if s == worst])

        self._tabu.append(var)                  # remember the variable just selected
        if len(self._tabu) > self._tabu_size:
            self._tabu.popleft()                # forget the oldest variable
        return var
