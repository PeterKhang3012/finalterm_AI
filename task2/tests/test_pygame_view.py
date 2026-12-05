import pygame as pg
import pytest

from core.constants import GameConfig
from game_controller import GameController
from ui.pygame_view import PygameView, SIZE


def test_window_controls_and_scaled_hit_targets(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    pg.display.init()
    pg.font.init()
    try:
        window = pg.display.set_mode((SIZE[0]//2, SIZE[1]//2))
        c = GameController()
        view = PygameView(c)
        view.draw()
        def click(key):
            x, y = view.controls[key].center
            event = pg.event.Event(pg.MOUSEBUTTONDOWN, pos=(x//2,y//2), button=1)
            view.frame(window, [event], 0)

        for pid, key in [(1,"Alpha-Beta"),(2,"Heuristic Minimax")]:
            click(("ai",pid))
            click(("select",key))
            click(("plus",pid))
            assert c.selection_keys[pid] == key and c.depths[pid] == 4
            click(("minus",pid))
        click("start")
        assert c.mode == "running" and ("ai",1) not in view.controls
        click("pause")
        assert c.mode == "paused"
        click("pause")
        assert c.mode == "running"
        click("restart")
        assert c.mode == "setup" and c.state.turn_count == 0
        click("quit")
        assert view.closed
    finally:
        pg.quit()


@pytest.mark.parametrize("invalid", [False, True])
def test_result_panel_and_restart_after_decision(monkeypatch, invalid):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    pg.display.init()
    pg.font.init()
    try:
        window = pg.display.set_mode(SIZE)
        controller = GameController(GameConfig(max_turns=1))
        if invalid:
            controller.agents[1].get_action = lambda snapshot: "FIRE"
        view = PygameView(controller)
        view.draw()
        view.click(view.controls["start"].center)
        deadline = pg.time.get_ticks() + 3000
        while controller.mode == "running":
            assert pg.time.get_ticks() < deadline
            view.frame(window, [], pg.time.get_ticks())
        assert controller.mode == ("error" if invalid else "finished")
        assert controller.state.turn_count == (0 if invalid else 1)
        assert "pause" not in view.controls and "restart" in view.controls
        view.click(view.controls["restart"].center)
        assert controller.mode == "setup" and controller.state.turn_count == 0
    finally:
        pg.quit()
