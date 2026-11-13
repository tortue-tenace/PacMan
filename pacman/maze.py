"""Adapter around the assigned A-Maze-ing package.

The generator must be used as-is: everything that differs from what the
game needs is handled here. Owner: A (task A1).
"""

from dataclasses import dataclass
from enum import IntFlag
import sys
from mazegenerator import MazeGenerator
from pacman.config import LevelConfig


class Wall(IntFlag):
    """Wall bits used by the generator for each cell."""

    NORTH = 1
    EAST = 2
    SOUTH = 4
    WEST = 8


Cell = tuple[int, int]
"""Grid position as (x, y)."""

DIRECTIONS: list[tuple[Wall, int, int]] = [
    (1, 0, -1), 
    (2, 1, 0), 
    (4, 0, 1), 
    (8, -1, 0)
    ]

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
 
    width = level.width
    height = level.height
    message = f"{level.width}x{level.height} too small, using 15x15"
    if level.width < 14 or level.height < 10: 
        width = 15
        height = 15
        print(message, file=sys.stderr)
    if level.seed is None:
        seed = 0
    else:
        seed = level.seed
    try:
        generator = MazeGenerator(size=(width, height), perfect=False, seed=seed)
        raw = generator.maze
    except Exception as e:
        raise MazeError(f"maze generation failed {e}") from e
    walls = [list(raw) for raw in raw]
    return Maze(width, height, walls)