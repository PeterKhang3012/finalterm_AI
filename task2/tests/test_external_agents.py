import time
from threading import Event
from types import SimpleNamespace

import pytest

from agents import registry
from agents.base_agent import BaseAgent, SearchStats
from agents.registry import AgentRegistry
from core.constants import Action, GameConfig
from core.game_engine import GameEngine
from game_controller import GameController


def advance(controller, until):
    deadline = time.monotonic() + 3
    while not until():
        assert time.monotonic() < deadline, controller.result
        controller.step()
        time.sleep(0.001)


@pytest.mark.parametrize("seats", [(1,), (2,), (1, 2)])
def test_sentry_match_and_fresh_restart(seats):
    c = GameController(GameConfig(max_turns=6), AgentRegistry(["sentry"]))
    for pid in seats:
        c.configure(pid, "Guest: sentry", 3)
    c.start()
    advance(c, lambda: c.mode == "running")
    original = c.agents.copy()
    assert original[1] is not original[2]
    for turn in range(6):
        parent = c.state.clone()
        advance(c, lambda: c.state.turn_count == turn + 1)
        pid, action = c.last_action
        assert c.state == GameEngine.apply_action(parent, pid, action)
        if pid in seats:
            assert action == Action.FIRE and c.last_stats[pid] is None
        else:
            assert c.last_stats[pid].nodes_explored > 0
    assert c.result == "Draw"
    c.restart()
    c.start()
    advance(c, lambda: c.mode == "running")
    assert all(c.agents[pid] is not original[pid] for pid in (1, 2))


def test_no_import_before_approval_and_selection(monkeypatch):
    calls = []
    monkeypatch.setattr(registry, "import_module", lambda name: calls.append(name))
    with pytest.raises(ValueError):
        AgentRegistry(["path.to.team"])
    approved = AgentRegistry(["sentry"])
    c = GameController(registry=approved)
    with pytest.raises(ValueError):
        c.configure(1, "Guest: unknown", 3)
    with pytest.raises(ValueError):
        AgentRegistry().load_external("Guest: sentry", 1)
    c.configure(1, "Guest: sentry", 3)
    c.configure(1, "Minimax", 3)
    c.start()
    assert not calls


class TestSeatAgent(BaseAgent):
    __test__ = False

    def get_action(self, state):
        return Action.STAY


@pytest.mark.parametrize("module", [
    SimpleNamespace(),
    SimpleNamespace(create_agent=lambda: None),
    SimpleNamespace(create_agent=lambda pid: object()),
    SimpleNamespace(create_agent=lambda pid: TestSeatAgent(3-pid)),
])
def test_incompatible_module_stays_in_setup(monkeypatch, module):
    monkeypatch.setattr(registry, "import_module", lambda name: module)
    c = GameController(registry=AgentRegistry(["team"]))
    c.configure(2, "Guest: team", 3)
    before = c.state.clone()
    c.start()
    advance(c, lambda: c.mode == "setup")
    assert c.state == before and "P2 Guest: team" in c.error
    c.configure(2, "Minimax", 3)
    c.start()
    assert c.mode == "running" and c.error is None


def test_missing_approved_module_is_recoverable():
    c = GameController(registry=AgentRegistry(["missing_team_fixture"]))
    c.configure(1, "Guest: missing_team_fixture", 3)
    c.start()
    advance(c, lambda: c.mode == "setup")
    assert c.state.turn_count == 0 and "No module named" in c.error


@pytest.mark.parametrize("seconds", [0.01, "not measured"])
def test_external_statistics_require_a_fresh_valid_record(monkeypatch, seconds):
    class ReportingSeat(BaseAgent):
        def get_action(self, state):
            if state.turn_count == 0:
                self.last_stats = SearchStats(nodes_explored=7, execution_time=seconds)
            return Action.STAY

    monkeypatch.setattr(registry, "import_module", lambda name: SimpleNamespace(create_agent=ReportingSeat))
    c = GameController(registry=AgentRegistry(["reporter"]))
    c.configure(1, "Guest: reporter", 3)
    c.start()
    advance(c, lambda: c.state.turn_count == 1)
    if isinstance(seconds, float):
        assert c.last_stats[1].nodes_explored == 7
    else:
        assert c.last_stats[1] is None
    advance(c, lambda: c.state.turn_count == 3)
    assert c.last_stats[1] is None


@pytest.mark.parametrize("raises", [False, True])
def test_external_failure_isolated_from_board(monkeypatch, raises):
    class BrokenSeat(BaseAgent):
        def get_action(self, snapshot):
            snapshot.walls.clear()
            snapshot.tanks[1].hp = 0
            if raises:
                raise RuntimeError("decision failed")
            return "STAY"

    monkeypatch.setattr(registry, "import_module", lambda name: SimpleNamespace(create_agent=BrokenSeat))
    c = GameController(registry=AgentRegistry(["team"]))
    c.configure(1, "Guest: team", 3)
    before = c.state.clone()
    c.start()
    advance(c, lambda: c.mode == "error")
    assert c.state == before and c.last_action is None and c.last_stats[1] is None
    assert "P1" in c.error


def test_restart_while_factory_is_busy(monkeypatch):
    entered, release, returned = Event(), Event(), Event()
    def factory(pid):
        entered.set()
        assert release.wait(2)
        returned.set()
        return TestSeatAgent(pid)

    monkeypatch.setattr(registry, "import_module", lambda name: SimpleNamespace(create_agent=factory))
    c = GameController(registry=AgentRegistry(["slow"]))
    c.configure(1, "Guest: slow", 3)
    c.start()
    assert entered.wait(1) and c.mode == "loading"
    c.restart()
    c.configure(1, "Alpha-Beta", 3)
    release.set()
    assert returned.wait(1)
    c.start()
    advance(c, lambda: c.state.turn_count == 1)
    assert c.last_stats[1].nodes_explored > 0


def test_pause_and_resume_external_decision(monkeypatch):
    entered, release = Event(), Event()

    class WaitingSeat(BaseAgent):
        def get_action(self, snapshot):
            snapshot.walls.clear()
            entered.set()
            assert release.wait(2)
            return Action.STAY

    monkeypatch.setattr(registry, "import_module", lambda name: SimpleNamespace(create_agent=WaitingSeat))
    c = GameController(registry=AgentRegistry(["waiting"]))
    c.configure(1, "Guest: waiting", 3)
    before = c.state.clone()
    c.start()
    advance(c, entered.is_set)
    c.pause()
    release.set()
    c.step()
    assert c.mode == "paused" and c.state == before
    c.resume()
    advance(c, lambda: c.state.turn_count == 1)
    assert c.state == GameEngine.apply_action(before, 1, Action.STAY)
