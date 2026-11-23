"""Moving entities: the player and the ghosts.

Owner: A (tasks A3, A4).
"""

from dataclasses import dataclass
from enum import Enum

from pacman.maze import DIRECTIONS, Cell, Maze, Wall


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
    spawn: Cell
    direction: Direction | None = None
    next_direction: Direction | None = None
    move_timer: float = 0.0
    invisible_timer: float = 0.0

PLAYER_SPEED = 5.0
GHOST_SPEED_CHASE = PLAYER_SPEED * 0.9
GHOST_SPEED_FRIGHTENED = PLAYER_SPEED * 0.5
GHOST_SPEED_EATEN = PLAYER_SPEED * 2.0

DELTAS: dict[Wall, tuple[int, int]] = {}
for wall, dx, dy in DIRECTIONS:
    DELTAS[wall] = (dx, dy)

class GhostMode(Enum):
    """Behaviour state of a ghost."""

    CHASE = "chase"
    FRIGHTENED = "frightened"
    EATEN = "eaten"
    RESPAWNING = "respawning"


@dataclass
class Ghost:
    """An autonomous ghost that starts in one corner of the maze."""

    position: Cell
    home: Cell
    mode: GhostMode = GhostMode.CHASE
    timer: float = 0.0
    move_timer: float = 0.0
    previous: Cell | None = None


def _try_move(maze: Maze, position: Cell, direction: Direction) -> Cell | None:
    """Return the cell reached by moving in`direction`, or None if blocked"""
    dx, dy = DELTAS[direction.value]
    target = (position[0] + dx, position[1] + dy)
    if target in maze.neighbors(position):
        return target
    return None

def step_player(player: Player, maze: Maze, dt: float, speed: float) -> None:
    """Advance the player by `dt` seconds."""
    if speed <= 0:
        return 
    interval = 1.0 / speed
    player.move_timer += dt 
    while player.move_timer >= interval:
        player.move_timer -= interval
        if player.next_direction is not None:
            target = _try_move(maze, player.position, player.next_direction)
            if target is not None:
                player.direction = player.next_direction
                player.position = target
                continue
        if player.direction is not None:
            target = _try_move(maze, player.position, player.direction)
            if target is not None:
                player.position = target

def _next_cell(maze: Maze, ghost: Ghost, distances: dict[Cell, int] ) -> Cell:
    """Pick the cell the ghost moves to, avoiding U-turns when possible"""
    options = maze.neighbors(ghost.position)
    forward = [c for c in options if c != ghost.previous]
    if forward:
        options = forward
    if not options:
        return ghost.position
    if ghost.mode == GhostMode.FRIGHTENED:
        return max(options, key=lambda c: distances.get(c, 0))
    return min(options, key=lambda c: distances.get(c, 0))


def step_ghost(ghost: Ghost, maze: Maze, dt: float, speed: float, distances: dict[Cell, int]) -> None:
    """Advance the ghost by `dt` seconds."""
    if speed <= 0 or ghost.mode == GhostMode.RESPAWNING:
        return 
    interval = 1.0 / speed
    ghost.move_timer += dt 
    while ghost.move_timer >= interval:
        ghost.move_timer -= interval
        nxt = _next_cell(maze, ghost, distances)
        ghost.previous = ghost.position
        ghost.position = nxt

class GhostMode(Enum):
    """Behaviour state of a ghost."""

    CHASE = "chase"
    FRIGHTENED = "frightened"
    EATEN = "eaten"
    RESPAWNING = "respawning"


@dataclass
class Ghost:
    """An autonomous ghost that starts in one corner of the maze."""

