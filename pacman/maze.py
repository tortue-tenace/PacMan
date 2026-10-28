"""Adapter around the assigned A-Maze-ing package.

The generator must be used as-is: everything that differs from what the
game needs is handled here. Owner: A (task A1).
"""

from dataclasses import dataclass
from enum import IntFlag

from pacman.config import LevelConfig


class Wall(IntFlag):
    """Wall bits used by the generator for each cell."""

    NORTH = 1
    EAST = 2
    SOUTH = 4
    WEST = 8


Cell = tuple[int, int]
"""Grid position as (x, y)."""


class MazeError(Exception):
    """Raised when the generator fails or returns an unusable maze."""


@dataclass
class Maze:
    """A generated maze, independent from the generator's API.

    Attributes:
        width: Width in cells.
        height: Height in cells.
        walls: walls[y][x] holds the Wall bits of cell (x, y).
    """

    width: int
    height: int
    walls: list[list[int]]

    def can_move(self, cell: Cell, direction: Wall) -> bool:
        """Tell whether there is no wall on `direction` side of `cell`."""
        x, y = cell
        return not self.walls[y][x] & direction

    def is_closed(self, cell: Cell) -> bool:
        """Tell whether a cell is fully walled (e.g. the '42' pattern)."""
        x, y = cell
        return self.walls[y][x] & 0xF == 0xF


def generate_maze(level: LevelConfig) -> Maze:
    """Build a Pac-Man compatible maze for a level.

    Args:
        level: Size and seed of the level.

    Returns:
        The generated maze.

    Raises:
        MazeError: If the generator fails.
    """
    # TODO(A1): call MazeGenerator(size=..., perfect=False, seed=...) and
    # wrap any exception in MazeError. Note: seed 0 means random in the
    # generator, and the '42' pattern blocks cells around the centre.
    raise MazeError("generate_maze is not implemented yet")
