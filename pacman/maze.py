"""Adapter around the assigned A-Maze-ing package.

The generator must be used as-is: everything that differs from what the
game needs is handled here. Owner: A (task A1).
"""

from dataclasses import dataclass
from enum import IntFlag
import sys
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
    (Wall.NORTH, 0, -1), 
    (Wall.EAST, 1, 0), 
    (Wall.SOUTH, 0, 1), 
    (Wall.WEST, -1, 0)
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
    msg_width_small = (
        f"{level.width} width too small, using 15"
        " as maze needs width >= 14"
    )
    msg_height_small = (
        f"{level.height} height too small,"
        " using 15 as maze meeds height >= 10"
    )
    msg_width_big = (
        f"{level.width} width too big,"
        " using 99 as maze meeds width <= 99"
    )
    msg_height_big = (
        f"{level.height} height too big,"
        " using 99 as maze meeds height <= 99"
    )

    if level.width < 14:
        width = 15
        print(msg_width_small, file=sys.stderr)
    if level.height < 10: 
        height = 15
        print(msg_height_small, file=sys.stderr)
    if level.width >= 100: 
        width = 99
        print(msg_width_big, file=sys.stderr)
    if level.height >= 100:
        height = 99
        print(msg_height_big, file=sys.stderr)

    if level.seed is None:
        seed = 0
    else:
        seed = level.seed
    try:
        from mazegenerator import MazeGenerator
        generator = MazeGenerator(size=(width, height), perfect=False, seed=seed)
        raw = generator.maze
    except Exception as e:
        raise MazeError(f"maze generation failed: {e}") from e
    walls = [list(row) for row in raw]
    return Maze(width, height, walls)