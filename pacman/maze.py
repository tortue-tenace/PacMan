"""Adapter around the assigned A-Maze-ing package.

The generator is used as-is. Everything that differs from what the game
needs is handled in this module. This module has no graphical dependency.
"""

from collections import deque
from dataclasses import dataclass
from enum import IntFlag
import random

from pacman.config import LevelConfig


class Wall(IntFlag):
    """Wall bits used by the generator for each cell."""

    NORTH = 1
    EAST = 2
    SOUTH = 4
    WEST = 8


Cell = tuple[int, int]
"""Grid position represented as ``(x, y)``."""


DIRECTIONS: list[tuple[Wall, int, int]] = [
    (Wall.NORTH, 0, -1),
    (Wall.EAST, 1, 0),
    (Wall.SOUTH, 0, 1),
    (Wall.WEST, -1, 0),
]

OPPOSITE_WALL: dict[Wall, Wall] = {
    Wall.NORTH: Wall.SOUTH,
    Wall.EAST: Wall.WEST,
    Wall.SOUTH: Wall.NORTH,
    Wall.WEST: Wall.EAST,
}


class MazeError(Exception):
    """Raised when the generator fails or returns an unusable maze."""


@dataclass
class Maze:
    """Generated maze independent from the external generator API.

    Attributes:
        width: Width in cells.
        height: Height in cells.
        walls: ``walls[y][x]`` contains the wall bits of cell ``(x, y)``.
    """

    width: int
    height: int
    walls: list[list[int]]

    def in_bounds(self, cell: Cell) -> bool:
        """Return whether ``cell`` is inside the maze grid."""
        x, y = cell
        return 0 <= x < self.width and 0 <= y < self.height

    def can_move(self, cell: Cell, direction: Wall) -> bool:
        """Return whether ``cell`` has no wall in ``direction``."""
        if not self.in_bounds(cell):
            return False
        x, y = cell
        return not bool(self.walls[y][x] & direction)

    def is_closed(self, cell: Cell) -> bool:
        """Return whether a cell is fully walled."""
        if not self.in_bounds(cell):
            return True
        x, y = cell
        return self.walls[y][x] & 0xF == 0xF

    def neighbors(self, cell: Cell) -> list[Cell]:
        """Return cells reachable from ``cell`` in one move."""
        if not self.in_bounds(cell) or self.is_closed(cell):
            return []

        x, y = cell
        result: list[Cell] = []
        for wall, dx, dy in DIRECTIONS:
            target = (x + dx, y + dy)
            if not self.in_bounds(target) or self.is_closed(target):
                continue
            if not self.can_move(cell, wall):
                continue
            if not self.can_move(target, OPPOSITE_WALL[wall]):
                continue
            result.append(target)
        return result

    def open_cells(self) -> list[Cell]:
        """Return every cell that is not fully walled."""
        return [
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if not self.is_closed((x, y))
        ]

    def distances_from(self, start: Cell) -> dict[Cell, int]:
        """Return shortest distances from ``start`` to reachable cells."""
        if not self.in_bounds(start) or self.is_closed(start):
            return {}

        distances: dict[Cell, int] = {start: 0}
        queue: deque[Cell] = deque([start])
        while queue:
            cell = queue.popleft()
            for neighbor in self.neighbors(cell):
                if neighbor not in distances:
                    distances[neighbor] = distances[cell] + 1
                    queue.append(neighbor)
        return distances

    def nearest_open_cell(
        self,
        cell: Cell,
        excluded: set[Cell] | None = None,
    ) -> Cell:
        """Return the nearest non-closed cell not present in ``excluded``."""
        excluded = excluded or set()
        candidates = [c for c in self.open_cells() if c not in excluded]
        if not candidates:
            raise MazeError("maze has no available open cell")

        x, y = cell
        return min(
            candidates,
            key=lambda candidate: (
                abs(candidate[0] - x) + abs(candidate[1] - y),
                candidate[1],
                candidate[0],
            ),
        )

    def corner_targets(self) -> list[Cell]:
        """Return the four geometric corner coordinates."""
        return [
            (0, 0),
            (self.width - 1, 0),
            (0, self.height - 1),
            (self.width - 1, self.height - 1),
        ]

    def corners(self, excluded: set[Cell] | None = None) -> list[Cell]:
        """Return four unique open cells nearest to the four corners."""
        used = set(excluded or set())
        result: list[Cell] = []
        for corner in self.corner_targets():
            selected = self.nearest_open_cell(corner, used)
            result.append(selected)
            used.add(selected)
        return result

    def center(self, excluded: set[Cell] | None = None) -> Cell:
        """Return the nearest available open cell to the maze centre."""
        return self.nearest_open_cell(
            (self.width // 2, self.height // 2),
            excluded,
        )

    def validate(self) -> None:
        """Raise ``MazeError`` if the maze is malformed."""
        width, height, walls = self.width, self.height, self.walls

        if width < 1 or height < 1:
            raise MazeError(f"invalid size {width}x{height}")
        if len(walls) != height or any(len(row) != width for row in walls):
            raise MazeError(f"grid does not match size {width}x{height}")

        for y, row in enumerate(walls):
            for x, value in enumerate(row):
                if isinstance(value, bool) or not isinstance(value, int):
                    raise MazeError(
                        f"cell ({x}, {y}) has a non-integer wall value")
                if value < 0 or value & ~0xF:
                    raise MazeError(
                        f"cell ({x}, {y}) has invalid wall bits {value}")

        for x in range(width):
            if not walls[0][x] & Wall.NORTH:
                raise MazeError(f"cell ({x}, 0) has no north wall")
            if not walls[height - 1][x] & Wall.SOUTH:
                raise MazeError(f"cell ({x}, {height - 1}) has no south wall")

        for y in range(height):
            if not walls[y][0] & Wall.WEST:
                raise MazeError(f"cell (0, {y}) has no west wall")
            if not walls[y][width - 1] & Wall.EAST:
                raise MazeError(f"cell ({width - 1}, {y}) has no east wall")

        for y in range(height):
            for x in range(width):
                if x + 1 < width and (
                    bool(walls[y][x] & Wall.EAST)
                    != bool(walls[y][x + 1] & Wall.WEST)
                ):
                    raise MazeError(
                        "inconsistent wall between "
                        f"({x}, {y}) and ({x + 1}, {y})"
                    )
                if y + 1 < height and (
                    bool(walls[y][x] & Wall.SOUTH)
                    != bool(walls[y + 1][x] & Wall.NORTH)
                ):
                    raise MazeError(
                        "inconsistent wall between "
                        f"({x}, {y}) and ({x}, {y + 1})"
                    )

        cells = self.open_cells()
        if not cells:
            raise MazeError("maze has no open cell")
        reachable = self.distances_from(cells[0])
        missing = len(cells) - len(reachable)
        if missing:
            raise MazeError(f"{missing} open cells are unreachable")


def generate_maze(level: LevelConfig) -> Maze:
    """Build and validate a Pac-Man-compatible maze for one level."""
    seed = (
        random.SystemRandom().randint(1, 2**31 - 1)
        if level.seed is None
        else level.seed
    )

    try:
        from mazegenerator import MazeGenerator

        generator = MazeGenerator(
            size=(level.width, level.height),
            perfect=False,
            seed=seed,
        )
        raw = generator.maze
        walls = [list(row) for row in raw]
    except Exception as error:
        raise MazeError(f"maze generation failed: {error}") from error

    maze = Maze(level.width, level.height, walls)
    maze.validate()
    return maze
