"""Loading of the character and item images.

The images in assets/sprites/ are already 24 x 24, which leaves a margin in
a 32-pixel cell, and already turned in the four directions, because MLX can
neither scale nor rotate images. They are built from the 16 x 16 pixel art
pack by tools/prepare_sprites.py.
"""

import sys
from pathlib import Path

import pygame

from pacman.entities import Direction

PACMAN_CYCLE = (1, 2, 3, 2)
"""Images of one Pac-Man animation cycle: open, half open, closed, half."""
DIRECTION_NAMES = {Direction.RIGHT: "right", Direction.UP: "up",
                   Direction.LEFT: "left", Direction.DOWN: "down"}
GHOST_NAMES = ("blinky", "inky", "pinky", "clyde")
"""Red, cyan, pink and orange, in the order of the ghosts of a level."""


def asset_path(relative: str) -> Path:
    """Return the path of an asset, also inside a PyInstaller build."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[2]))
    return base/"assets"/relative


def load_image(relative: str) -> pygame.Surface:
    """Load one image of assets/sprites/ with its transparency."""
    return pygame.image.load(asset_path("sprites/" + relative)).convert_alpha()


class Sprites:
    """All images used by the renderer, loaded once at startup."""

    def __init__(self) -> None:
        """Load every image; raises FileNotFoundError or pygame.error."""
        self.player: dict[Direction, list[pygame.Surface]] = {}
        for direction, name in DIRECTION_NAMES.items():
            images = {index: load_image(f"pacman/{name}_{index}.png")
                      for index in set(PACMAN_CYCLE)}
            self.player[direction] = [images[i] for i in PACMAN_CYCLE]
        self.ghosts = [load_image(f"ghosts/{name}.png")
                       for name in GHOST_NAMES]
        self.frightened = load_image("ghosts/frightened.png")
        self.flashing = load_image("ghosts/flashing.png")
        self.pacgum = load_image("items/dot.png")
