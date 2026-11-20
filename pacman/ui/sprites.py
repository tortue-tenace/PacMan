"""Loading of the character and item images from the sprite sheets."""

import sys
from pathlib import Path

import pygame

from pacman.entities import Direction

TILE = 32
"""Size in pixels of one character sprite."""
SMALL = 16
"""Size in pixels of one item or face sprite."""
FRAMES = 4
"""Animation frames per row in the character sheets."""

GHOST_ROWS = [0, 1, 2, 3]          # rouge, bleu, rose, orange
FRIGHTENED_ROW = 8
FLASHING_ROW = 9
DEATH_POS = [(0, 1), (1, 1), (2, 1), (3, 1), (0, 2), (1, 2), (2, 2)]
TURN_ROWS = {Direction.RIGHT: 0, Direction.UP: 1,
             Direction.LEFT: 2, Direction.DOWN: 3}
"""Rows of pacman_turns.png, drawn already rotated: MLX cannot rotate."""


def asset_path(relative: str) -> Path:
    """Return the path of an asset, also inside a PyInstaller build."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[2]))
    return base/"assets"/relative


def load_image(relative: str) -> pygame.Surface:
    """Load one image with its transparency."""
    return pygame.image.load(asset_path(relative)).convert_alpha()


def cut(sheet: pygame.Surface, col: int, row: int,
        size: int = TILE) -> pygame.Surface:
    """Return the sprite at (col, row) of a sheet with square cells."""
    return sheet.subsurface((col * size, row * size, size, size))


class Sprites:
    """All images used by the renderer, cut once at startup."""

    def __init__(self) -> None:
        """Load the sheets; raises FileNotFoundError or ValueError."""
        ghosts = load_image("sprites/ghosts.png")
        pacman = load_image("sprites/pacman.png")
        items = load_image("sprites/items.png")
        turns = load_image("sprites/pacman_turns.png")

        self.player = {
            d: [cut(turns, col, row) for col in range(FRAMES)]
            for d, row in TURN_ROWS.items()
        }
        self.player_death = [cut(pacman, c, r) for c, r in DEATH_POS]
        self.ghosts = [[cut(ghosts, col, row) for col in range(FRAMES)]
                       for row in GHOST_ROWS]
        self.frightened = [cut(ghosts, c, FRIGHTENED_ROW)
                           for c in range(FRAMES)]
        self.flashing = [cut(ghosts, c, FLASHING_ROW) for c in range(FRAMES)]
        self.pacgum = cut(items, 0, 1, SMALL)
        self.super_pacgum = cut(items, 1, 1, SMALL)
        self.fruits = [cut(items, col, 0, SMALL) for col in range(8)]
