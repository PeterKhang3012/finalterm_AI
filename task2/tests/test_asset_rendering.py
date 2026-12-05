import pygame as pg

from core.constants import Direction
from game_controller import GameController
from ui.pygame_view import CELL, SIZE, PygameView
from ui.sprites import base, bricks, ground_cover, projectile, steel, tank


def test_atlas_assets_load_independently_of_working_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    images = [base(1), base(2), ground_cover(False), projectile(2, Direction.RIGHT)]
    images.extend(tank(pid, direction) for pid in (1, 2) for direction in Direction)
    images.extend(skin(hp) for skin in (bricks, steel) for hp in (1, 2, 3))
    for image in images:
        assert image.get_size() == (32, 32)
        assert image.get_bounding_rect().width > 0


def test_square_battlefield_fits_and_displays_native_steel_skin():
    view = PygameView(GameController())
    view.board((CELL, CELL))
    rect = pg.Rect(43 + 6*CELL, 65 + 6*CELL, CELL-1, CELL-1)
    assert 65 + 13*CELL < SIZE[1]
    expected = pg.transform.scale(steel(3), rect.size)
    assert pg.image.tobytes(view.canvas.subsurface(rect), "RGB") == pg.image.tobytes(expected, "RGB")
