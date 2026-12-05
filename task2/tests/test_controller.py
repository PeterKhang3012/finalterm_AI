import time
from threading import Event

import pytest

from agents.registry import available_agents, make_agent
from core.constants import Action, Direction, GameConfig
from game_controller import GameController


def poll(controller, until):
    deadline = time.monotonic() + 4
    while not until():
        assert time.monotonic() < deadline, "Decision did not finish"
        controller.step()
        time.sleep(0.001)


def test_registry_and_setup():
    c = GameController()
    assert len(available_agents()) == 4
    assert c.depths == {1: 3, 2: 3}
    for key in available_agents():
        for pid in (1, 2):
            c.configure(pid, key, pid)
            assert c.agents[pid].player_id == pid and c.agents[pid].max_depth == pid
    for key, depth in [("unknown", 3), ("Minimax", 0), ("Minimax", 5)]:
        with pytest.raises(ValueError):
            make_agent(key, 1, depth)
    c.start()
    with pytest.raises(ValueError):
        c.configure(1, "Minimax", 2)


@pytest.mark.parametrize("restart", [False, True])
def test_pending_decision_pause_resume_or_restart(restart):
    c = GameController()
    release, entered, done = Event(), Event(), Event()
    old = c.agents[1]

    def decide(snapshot):
        snapshot.tanks[1].hp = 0
        entered.set()
        assert release.wait(3)
        done.set()
        return Action.STAY

    old.get_action = decide
    c.start()
    c.step()
    assert entered.wait(1)
    c.pause()
    if restart:
        c.restart()
        assert c.mode == "setup" and c.agents[1] is not old
        assert c.last_stats == {1: None, 2: None} and c.last_action is None
    release.set()
    assert done.wait(1)
    c.step()
    assert c.state.turn_count == 0 and c.state.tanks[1].hp == 6
    if restart:
        c.agents[1].get_action = lambda state: Action.MOVE_LEFT
        c.start()
    else:
        c.resume()
    poll(c, lambda: c.state.turn_count == 1)
    assert c.last_action == (1, Action.MOVE_LEFT if restart else Action.STAY)
    assert c.state.tanks[1].hp == 6


@pytest.mark.parametrize("raises", [True, False])
def test_bad_decision_leaves_live_state_unchanged(raises):
    c = GameController()
    before = c.state.clone()
    def bad(snapshot):
        snapshot.walls.clear()
        if raises:
            raise RuntimeError("test error")
        return "STAY"
    c.agents[1].get_action = bad
    c.start()
    poll(c, lambda: c.mode == "error")
    assert "P1" in c.result
    assert c.state == before and c.last_action is None
    c.restart()
    assert c.error is None and c.mode == "setup"


@pytest.mark.parametrize("lethal", [True, False])
def test_terminal_and_stats(lethal):
    c = GameController(GameConfig(max_turns=1))
    if lethal:
        c.state.tanks[2].row = 8
        c.state.tanks[2].hp = 1
        c.state.tanks[1].direction = Direction.UP
    c.start()
    poll(c, lambda: c.mode == "finished")
    assert c.result == ("Player 1 wins" if lethal else "Draw")
    assert c.last_stats[1].nodes_explored > 0 and c.last_stats[2] is None
    assert c.last_stats[1] is not c.agents[1].last_stats
    c.step()
    assert c.state.turn_count == 1
