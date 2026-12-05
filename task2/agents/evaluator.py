from core.constants import Direction, WIN_SCORE, LOSS_SCORE
from core.game_engine import GameEngine


class StateEvaluator:
    """Provides utility, tie-breaking, and heuristic evaluation for Tank Battle."""

    def __init__(self):
        self.w_tank_hp = 120.0
        self.w_base_hp = 100.0
        self.w_critical_hp = 180.0
        self.w_aim_clear = 55.0
        self.w_aim_blocked_thin = 20.0
        self.w_facing_bonus = 18.0
        self.w_distance = 4.5
        self.w_bullet_hit_tank = 95.0
        self.w_bullet_hit_base = 85.0
        self.w_wall_pressure = 8.0
        self._dist_cache = {}

    @staticmethod
    def manhattan(r1: int, c1: int, r2: int, c2: int) -> int:
        return abs(r1 - r2) + abs(c1 - c2)

    @staticmethod
    def order_tiebreak_actions(state, player_id: int, legal_actions, recent_poses=()):
        """Deterministic root ordering so tied states avoid ramming walls or looping."""
        opp_id = 3 - player_id
        t_old = state.tanks[player_id]

        def key_fn(action):
            ns = GameEngine.apply_action(state, player_id, action)
            t_new = ns.tanks[player_id]
            opp_base = ns.bases[opp_id]
            opp_tank = ns.tanks[opp_id]

            changed_world = (
                ns.walls != state.walls
                or len(ns.bullets) != len(state.bullets)
                or opp_tank.hp != state.tanks[opp_id].hp
                or opp_base.hp != state.bases[opp_id].hp
            )
            moved = (t_new.row, t_new.col) != (t_old.row, t_old.col)
            turned = t_new.direction != t_old.direction
            is_noop = not (moved or turned or changed_world)

            pose = (t_new.row, t_new.col, t_new.direction)
            repeats = 0 if changed_world else sum(1 for p in recent_poses if p == pose)
            dist_base = abs(t_new.row - opp_base.row) + abs(t_new.col - opp_base.col)
            dist_tank = abs(t_new.row - opp_tank.row) + abs(t_new.col - opp_tank.col)

            return (
                0 if is_noop else 1,
                -repeats,
                1 if (moved or changed_world) else 0,
                -(dist_base * 2 + dist_tank),
            )

        return sorted(legal_actions, key=key_fn, reverse=True)

    def _get_dist_grid(self, state, goal_r: int, goal_c: int):
        """Cached wall-aware shortest-path grid (Dial's bucket algorithm)."""
        key = (state.rows, state.cols, goal_r, goal_c, tuple(sorted(state.walls.items())))
        grid = self._dist_cache.get(key)
        if grid is not None:
            return grid

        rows, cols = state.rows, state.cols
        walls = state.walls
        inf = 999
        dist = [[inf] * cols for _ in range(rows)]
        dist[goal_r][goal_c] = 0
        max_b = rows * cols + 100
        buckets = [[] for _ in range(max_b)]
        buckets[0].append((goal_r, goal_c))

        for d in range(max_b):
            bucket = buckets[d]
            while bucket:
                r, c = bucket.pop()
                if d != dist[r][c]:
                    continue
                for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols:
                        w_hp = walls.get((nr, nc), 0)
                        step_cost = 1 if w_hp == 0 else (6 + w_hp)
                        nd = d + step_cost
                        if nd < dist[nr][nc] and nd < max_b:
                            dist[nr][nc] = nd
                            buckets[nd].append((nr, nc))

        if len(self._dist_cache) > 64:
            self._dist_cache.clear()
        self._dist_cache[key] = dist
        return dist

    def path_distance(self, state, r1: int, c1: int, r2: int, c2: int) -> int:
        if not state.walls:
            return self.manhattan(r1, c1, r2, c2)
        return self._get_dist_grid(state, r2, c2)[r1][c1]

    def evaluate_terminal(self, state, player_id: int, depth_remaining: int = 0) -> float:
        opp_id = 2 if player_id == 1 else 1
        my_dead = state.tanks[player_id].hp <= 0 or state.bases[player_id].hp <= 0
        opp_dead = state.tanks[opp_id].hp <= 0 or state.bases[opp_id].hp <= 0

        if opp_dead and not my_dead:
            return WIN_SCORE + depth_remaining * 10.0
        if my_dead and not opp_dead:
            return LOSS_SCORE - depth_remaining * 10.0
        return 0.0

    def evaluate_basic(self, state, player_id: int) -> float:
        opp_id = 2 if player_id == 1 else 1
        my_tank = state.tanks[player_id]
        opp_tank = state.tanks[opp_id]
        my_base = state.bases[player_id]
        opp_base = state.bases[opp_id]

        if opp_tank.hp <= 0 or opp_base.hp <= 0:
            return WIN_SCORE
        if my_tank.hp <= 0 or my_base.hp <= 0:
            return LOSS_SCORE

        return float((my_tank.hp - opp_tank.hp) + (my_base.hp - opp_base.hp))

    def evaluate_heuristic(self, state, player_id: int, depth_remaining: int = 0) -> float:
        opp_id = 2 if player_id == 1 else 1
        my_tank = state.tanks[player_id]
        opp_tank = state.tanks[opp_id]
        my_base = state.bases[player_id]
        opp_base = state.bases[opp_id]

        if my_tank.hp <= 0 or my_base.hp <= 0 or opp_tank.hp <= 0 or opp_base.hp <= 0:
            return self.evaluate_terminal(state, player_id, depth_remaining)

        score = 0.0

        # 1. Material (HP) advantage
        score += self.w_tank_hp * (my_tank.hp - opp_tank.hp)
        score += self.w_base_hp * (my_base.hp - opp_base.hp)

        # 2. Critical HP awareness
        if opp_tank.hp <= 2:
            score += self.w_critical_hp * (3 - opp_tank.hp)
        if opp_base.hp <= 2:
            score += self.w_critical_hp * (3 - opp_base.hp)
        if my_tank.hp <= 2:
            score -= self.w_critical_hp * (3 - my_tank.hp)
        if my_base.hp <= 2:
            score -= self.w_critical_hp * (3 - my_base.hp)

        # 3. Line-of-sight and aiming alignment
        score += self._aim_score(state, my_tank, opp_tank.row, opp_tank.col)
        score += self._aim_score(state, my_tank, opp_base.row, opp_base.col) * 1.1
        score -= self._aim_score(state, opp_tank, my_tank.row, my_tank.col)
        score -= self._aim_score(state, opp_tank, my_base.row, my_base.col) * 1.1

        # 4. Wall-aware positioning and distance pressure
        dist_to_opp_base = self.path_distance(state, my_tank.row, my_tank.col, opp_base.row, opp_base.col)
        dist_to_opp_tank = self.path_distance(state, my_tank.row, my_tank.col, opp_tank.row, opp_tank.col)
        opp_dist_to_my_base = self.path_distance(state, opp_tank.row, opp_tank.col, my_base.row, my_base.col)

        score -= self.w_distance * (0.6 * dist_to_opp_base + 0.4 * dist_to_opp_tank)
        score += self.w_distance * 0.6 * opp_dist_to_my_base

        # 5. Base shield wall integrity (only active when walls exist)
        if state.walls:
            my_shield = sum(
                hp for (wr, wc), hp in state.walls.items()
                if self.manhattan(wr, wc, my_base.row, my_base.col) <= 2
            )
            opp_shield = sum(
                hp for (wr, wc), hp in state.walls.items()
                if self.manhattan(wr, wc, opp_base.row, opp_base.col) <= 2
            )
            score += self.w_wall_pressure * (my_shield - opp_shield)

        # 6. Active bullet threat and opportunity
        score += self._bullet_score(state, player_id, opp_id)

        return score

    def _count_walls_between(self, state, r1: int, c1: int, r2: int, c2: int) -> int:
        walls_count = 0
        if r1 == r2:
            step = 1 if c2 > c1 else -1
            for c in range(c1 + step, c2, step):
                if (r1, c) in state.walls:
                    walls_count += 1
        elif c1 == c2:
            step = 1 if r2 > r1 else -1
            for r in range(r1 + step, r2, step):
                if (r, c1) in state.walls:
                    walls_count += 1
        return walls_count

    def _is_facing(self, tank, target_r: int, target_c: int) -> bool:
        dr, dc = tank.direction.value
        if tank.row == target_r:
            return (target_c > tank.col and dc == 1) or (target_c < tank.col and dc == -1)
        if tank.col == target_c:
            return (target_r > tank.row and dr == 1) or (target_r < tank.row and dr == -1)
        return False

    def _aim_score(self, state, tank, target_r: int, target_c: int) -> float:
        if tank.row != target_r and tank.col != target_c:
            return 0.0
        walls_between = self._count_walls_between(state, tank.row, tank.col, target_r, target_c)
        facing = self._is_facing(tank, target_r, target_c)
        if walls_between == 0:
            return self.w_aim_clear + (self.w_facing_bonus if facing else 0.0)
        if walls_between == 1:
            return self.w_aim_blocked_thin + (self.w_facing_bonus * 0.5 if facing else 0.0)
        return 0.0

    def _bullet_score(self, state, player_id: int, opp_id: int) -> float:
        score = 0.0
        my_tank = state.tanks[player_id]
        opp_tank = state.tanks[opp_id]
        my_base = state.bases[player_id]
        opp_base = state.bases[opp_id]

        for bullet in state.bullets:
            dr, dc = bullet.direction.value
            r, c = bullet.row, bullet.col
            for step in range(1, 7):
                r += dr
                c += dc
                if not (0 <= r < state.rows and 0 <= c < state.cols):
                    break
                if (r, c) in state.walls:
                    break
                urgency = 1.0 if step <= 3 else 0.5
                if bullet.owner_id == opp_id:
                    if (r, c) == (my_tank.row, my_tank.col):
                        score -= self.w_bullet_hit_tank * urgency
                        break
                    if (r, c) == (my_base.row, my_base.col):
                        score -= self.w_bullet_hit_base * urgency
                        break
                elif bullet.owner_id == player_id:
                    if (r, c) == (opp_tank.row, opp_tank.col):
                        score += self.w_bullet_hit_tank * urgency
                        break
                    if (r, c) == (opp_base.row, opp_base.col):
                        score += self.w_bullet_hit_base * urgency
                        break
        return score