from functools import lru_cache
from pathlib import Path

import pygame as pg

from core.constants import Direction


TILE = 32
ATLAS = Path(__file__).resolve().parents[1] / "assets" / "battlefield.png"
ANGLES = {Direction.UP: 0, Direction.LEFT: 90, Direction.DOWN: 180, Direction.RIGHT: 270}


@lru_cache(maxsize=1)
def _atlas():
    return pg.image.load(str(ATLAS))


@lru_cache(maxsize=16)
def _tile(col, row):
    return _atlas().subsurface((col * TILE, row * TILE, TILE, TILE))


@lru_cache(maxsize=12)
def tank(pid, direction):
    col = {1: 0, 2: 1, 0: 2}[pid]
    return pg.transform.rotate(_tile(col, 0), ANGLES[direction])


def base(pid):
    return _tile(pid - 1, 1)


def bricks(hp):
    return _tile(3 - hp, 2)


def steel(hp):
    return _tile(3 - hp, 3)


@lru_cache(maxsize=2)
def ground_cover(mirrored):
    return pg.transform.flip(_tile(3, 0), mirrored, False)


@lru_cache(maxsize=8)
def projectile(pid, direction):
    return pg.transform.rotate(_tile(2, 1), ANGLES[direction])
