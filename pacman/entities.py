"""Moving entities: the player and the ghosts.

Owner: A (tasks A3, A4).
"""

from dataclasses import dataclass
from enum import Enum

from pacman.maze import Cell, Wall


class Direction(Enum):
    """Movement directions, mapped to the wall that blocks them."""

    UP = Wall.NORTH
    RIGHT = Wall.EAST
    DOWN = Wall.SOUTH
    LEFT = Wall.WEST


@dataclass
class Player:
    """The player-controlled Pac-Man."""

    position: Cell
    direction: Direction | None = None
    next_direction: Direction | None = None


class GhostMode(Enum):
    """Behaviour state of a ghost."""

    CHASE = "chase"
    FRIGHTENED = "frightened"
    EATEN = "eaten"


@dataclass
class Ghost:
    """An autonomous ghost that starts in one corner of the maze."""

    position: Cell
    home: Cell
    mode: GhostMode = GhostMode.CHASE
    timer: float = 0.0
    # TODO(A4): chase / flee / respawn logic.
