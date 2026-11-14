"""Adapter around the assigned A-Maze-ing package.

The generator must be used as-is: everything that differs from what the
game needs is handled here. Owner: A (task A1).
"""

from dataclasses import dataclass
from enum import IntFlag
from collections import deque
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

    def neighbors(self, cell: Cell) -> list[Cell]:
        """Return the cells reachable from `cell` in one move"""
        x, y = cell
        result: list[Cell] = []
        for wall, dx, dy in DIRECTIONS:
            nx, ny = x + dx, y + dy
            in_grid =  0 <= nx < self.width and 0 <= ny < self.height
            if (
                in_grid
                and self.can_move(cell, wall) 
                and not self.is_closed((nx, ny))
            ):
                result.append((nx, ny))
        return result

    def open_cells(self) -> list[Cell]:
        """Return every cell that is not fully walled."""
        result: list[Cell] = []
        for y in range(0, self.height):
            for x in range(0, self.width):
                if not self.is_closed((x, y)):
                    result.append((x, y))
        return result

    def distances_from(self, start: Cell) -> dict[Cell, int]:
        """Return the shortest step count from `start` to each reachable cell."""
        dist: dict[Cell, int] = {start: 0}
        queue: deque[Cell] = deque([start])
        while queue:
            cell = queue.popleft()
            for nxt in self.neighbors(cell):
                if nxt not in dist:
                    dist[nxt] = dist[cell] + 1
                    queue.append(nxt)
        return dist

    def nearest_open_cell(self, cell: Cell) -> Cell:
        """Return the closest cell that is not fully walled"""
        if not self.is_closed(cell):
            return cell
        x, y = cell
        return min(
            self.open_cells(),
            key=lambda c: abs(c[0] - x) + abs(c[1] - y),
        )

    def corners(self) -> list[Cell]:
        """Return the four corners, or the nearest open cell if closed."""
        w, h = self.width, self.height
        raw = [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]
        return [self.nearest_open_cell(c) for c in raw]

    def center(self) -> Cell:
        """Return the centre, or the nearest open cell if closed."""
        return self.nearest_open_cell((self.width // 2, self.height // 2))

    def validate(self) -> None:
        """Raise MazeError if the maze is malformed"""
        w, h, walls = self.width, self.height, self.walls

        if w < 1 or h < 1:
            raise MazeError(f"invalid size {w}x{h}")
        if len(walls) != h or any(len(row) != w for row in walls):
            raise MazeError(f"grid does not match size {w}x{h}")

        for x in range(w):
            if not self.walls[0][x] & Wall.NORTH:
                raise MazeError(f"cell ({x}, 0) has no north wall")
            if not self.walls[h - 1][x] & Wall.SOUTH:
                raise MazeError(f"cell ({x}, {h - 1}) has no south wall")
        for y in range(h):
            if not self.walls[y][0] & Wall.WEST:
                raise MazeError((f"cell (0, {y}) has no west wall"))
            if not self.walls[y][w - 1] & Wall.EAST:
                raise MazeError((f"cell ({w - 1}, {y}) has no east wall"))
        
        for y in range(h):
            for x in range(w):
                if x + 1 < w and (
                    bool(walls[y][x] & Wall.EAST)
                    != bool(walls[y][x + 1] & Wall.WEST)
                ):
                    raise MazeError(
                        f"inconsistent wall between ({x}, {y}) and ({x + 1}, {y})"
                    )
                if y + 1 < h and (
                    bool(walls[y][x] & Wall.SOUTH)
                    != bool(walls[y + 1][x] & Wall.NORTH)
                ):
                    raise MazeError(
                        f"inconsistent wall between ({x}, {y}) and ({x}, {y + 1})"
                    )

        cells = self.open_cells()
        if not cells:
            raise MazeError("maze has no open cell")
        missing = len(cells) - len(self.distances_from(cells[0]))
        if missing:
            raise MazeError(f"{missing} open cells are unreachable")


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
        " using 15 as maze needs height >= 10"
    )
    msg_width_big = (
        f"{level.width} width too big,"
        " using 99 as maze needs width <= 99"
    )
    msg_height_big = (
        f"{level.height} height too big,"
        " using 99 as maze needs height <= 99"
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
    maze = Maze(width, height, walls)
    maze.validate()
    return maze