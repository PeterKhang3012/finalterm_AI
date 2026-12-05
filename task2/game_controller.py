from concurrent.futures import Future
from copy import copy
from math import isfinite
from threading import Thread

from agents.base_agent import SearchStats
from agents.registry import AgentRegistry, DEPTHS, make_agent
from core.constants import Action, GameConfig
from core.game_engine import GameEngine
from core.game_state import initial_state


class GameController:
    def __init__(self, config=GameConfig(), registry=None):
        self.config = config
        self.registry = registry or AgentRegistry()
        self.selection_keys = {1: "Minimax", 2: "Alpha-Beta"}
        self.depths = {1: 3, 2: 3}
        self._pending = None
        self.restart()

    def configure(self, pid, key, depth):
        if self.mode != "setup":
            raise ValueError("Restart to change the configuration")
        if pid not in self.selection_keys or type(pid) is not int:
            raise ValueError("Unknown seat")
        if type(depth) is not int or depth not in DEPTHS:
            raise ValueError("Select a depth from 1 to 4")
        agent = None if key in self.registry.external else make_agent(key, pid, depth)
        self.agents[pid] = agent
        self.selection_keys[pid] = key
        self.depths[pid] = depth
        self.error = None

    def restart(self):
        self.state = initial_state(self.config)
        self._loading = None
        self.agents = {}
        self.mode = "setup"
        for pid, key in self.selection_keys.items():
            self.configure(pid, key, self.depths[pid])
        self.last_stats = {1: None, 2: None}
        self.last_action = None
        self.error = None

    def start(self):
        if self.mode != "setup":
            return
        seats = [(pid, key) for pid, key in self.selection_keys.items() if key in self.registry.external]
        self.error = None
        if seats:
            self.mode = "loading"
            self._loading = Future()
            Thread(target=self._load_seats, args=(self._loading, seats), daemon=True).start()
        else:
            self.mode = "running"

    def _load_seats(self, future, seats):
        loaded = {}
        for pid, key in seats:
            try:
                agent = self.registry.load_external(key, pid)
                if any(other is agent for other in loaded.values()):
                    raise ValueError("Factory reused an agent instance")
                loaded[pid] = agent
            except (Exception, SystemExit) as exc:
                future.set_exception(ValueError(f"P{pid} {key}: {exc}"))
                return
        future.set_result(loaded)

    def pause(self):
        if self.mode == "running":
            self.mode = "paused"

    def resume(self):
        if self.mode == "paused":
            self.mode = "running"

    @staticmethod
    def _decide(future, agent, snapshot, external):
        try:
            previous = getattr(agent, "last_stats", None)
            action = agent.get_action(snapshot)
            stats = getattr(agent, "last_stats", None)
            if external:
                stats = GameController._external_stats(stats, previous)
            future.set_result((action, copy(stats)))
        except (Exception, SystemExit) as exc:
            future.set_exception(RuntimeError(str(exc)))

    @staticmethod
    def _external_stats(stats, previous):
        if stats is previous or type(stats) is not SearchStats:
            return None
        counts = (stats.nodes_explored, stats.pruned_branches, stats.requested_depth,
                  stats.completed_depth, stats.explored_depth)
        if any(type(n) is not int or n < 0 for n in counts):
            return None
        seconds = stats.execution_time
        if type(seconds) not in (float, int) or seconds < 0 or not isfinite(seconds):
            return None
        return stats

    def step(self):
        if self.mode == "loading":
            if self._loading.done():
                try:
                    self.agents.update(self._loading.result())
                    self.mode = "running"
                except ValueError as exc:
                    self.error = str(exc)
                    self.mode = "setup"
                self._loading = None
            return
        if self.mode != "running":
            return
        parent = self.state
        pid = parent.current_player
        if self._pending is None:
            if GameEngine.is_terminal(parent):
                self.mode = "finished"
                return
            future = Future()
            self._pending = parent, future
            external = self.selection_keys[pid] in self.registry.external
            Thread(target=self._decide, args=(future, self.agents[pid], parent.clone(), external),
                   daemon=True).start()
            return

        origin, future = self._pending
        if not future.done():
            return
        self._pending = None
        if origin is not parent:
            return
        try:
            action, stats = future.result()
            if not isinstance(action, Action) or action not in GameEngine.get_legal_actions(parent, pid):
                raise ValueError("Agent returned an illegal action")
            self.state = GameEngine.apply_action(parent, pid, action)
        except Exception as exc:
            self.mode = "error"
            self.error = f"P{pid}: {exc}"
            return
        self.last_stats[pid] = stats
        self.last_action = pid, action
        if GameEngine.is_terminal(self.state):
            self.mode = "finished"

    @property
    def result(self):
        if self.mode == "finished":
            winner = GameEngine.winner(self.state)
            return f"Player {winner} wins" if winner else "Draw"
        return self.error or {"setup": "Ready to start", "paused": "Paused",
                              "loading": "Loading approved agents...", "running": "Running..."}[self.mode]
