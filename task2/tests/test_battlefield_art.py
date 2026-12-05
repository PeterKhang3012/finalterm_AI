import pygame as pg

from game_controller import GameController
from ui.pygame_view import FOLIAGE, STEEL_SKIN, PygameView
from ui.sprites import bricks, steel


def test_default_board_skins_only_decorate_existing_cells():
    controller = GameController()
    state = controller.state
    before = state.clone()
    assert STEEL_SKIN <= state.walls.keys()
    assert FOLIAGE.isdisjoint(state.walls)
    view = PygameView(controller)
    view.board()
    assert state == before


def test_board_draws_current_wall_hp_then_restores_ground():
    controller = GameController()
    view = PygameView(controller)
    for (row, col), texture in [((6, 6), steel), ((4, 2), bricks)]:
        rect = pg.Rect(43 + col*50, 65 + row*46, 49, 45)
        images = set()
        for hp in (3, 2, 1):
            controller.state.walls[row,col] = hp
            view.board()
            actual = pg.image.tobytes(view.canvas.subsurface(rect), "RGB")
            expected = pg.transform.scale(texture(hp), rect.size)
            assert actual == pg.image.tobytes(expected, "RGB")
            images.add(actual)
        del controller.state.walls[row,col]
        view.board()
        images.add(pg.image.tobytes(view.canvas.subsurface(rect), "RGB"))
        assert len(images) == 4
