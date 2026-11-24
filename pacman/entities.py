"""Moving entities for the game engine."""

from dataclasses import dataclass
from enum import Enum

from pacman.maze import DIRECTIONS, Cell, Maze, Wall


class Direction(Enum):
    """Movement directions mapped to their blocking wall."""

    UP = Wall.NORTH
    RIGHT = Wall.EAST
    DOWN = Wall.SOUTH
    LEFT = Wall.WEST


@dataclass
class Player:
    """Player-controlled Pac-Man."""

    position: Cell
    spawn: Cell
    direction: Direction | None = None
    next_direction: Direction | None = None
    move_timer: float = 0.0
    invincible_timer: float = 0.0


PLAYER_SPEED = 5.0
GHOST_SPEED_CHASE = PLAYER_SPEED * 0.75
GHOST_SPEED_FRIGHTENED = PLAYER_SPEED * 0.4
GHOST_SPEED_EATEN = PLAYER_SPEED * 2.0
MAX_STEPS_PER_UPDATE = 100

DELTAS: dict[Wall, tuple[int, int]] = {
    wall: (dx, dy) for wall, dx, dy in DIRECTIONS
}


class GhostMode(Enum):
    """Behaviour state of a ghost."""

    CHASE = "chase"
    FRIGHTENED = "frightened"
    EATEN = "eaten"
    RESPAWNING = "respawning"


@dataclass
class Ghost:
    """Autonomous ghost with a home cell and state machine."""

    position: Cell
    home: Cell
    mode: GhostMode = GhostMode.CHASE
    timer: float = 0.0
    move_timer: float = 0.0
    previous: Cell | None = None

    @property
    def frightened_flashing(self) -> bool:
        """Return whether the UI should flash this frightened ghost."""
        return self.mode == GhostMode.FRIGHTENED and 0.0 < self.timer <= 2.0


def _try_move(
    maze: Maze,
    position: Cell,
    direction: Direction,
) -> Cell | None:
    """Return the reached cell, or ``None`` if movement is blocked."""
    dx, dy = DELTAS[direction.value]
    target = (position[0] + dx, position[1] + dy)
    if target in maze.neighbors(position):
        return target
    return None


def step_player(
    player: Player,
    maze: Maze,
    dt: float,
    speed: float,
) -> list[Cell]:
    """Advance the player and return every newly visited cell."""
    visited: list[Cell] = []
    if dt <= 0 or speed <= 0:
        return visited

    interval = 1.0 / speed
    player.move_timer += dt
    steps = 0

    while player.move_timer >= interval and steps < MAX_STEPS_PER_UPDATE:
        player.move_timer -= interval
        steps += 1
        target: Cell | None = None

        if player.next_direction is not None:
            target = _try_move(maze, player.position, player.next_direction)
            if target is not None:
                player.direction = player.next_direction

        if target is None and player.direction is not None:
            target = _try_move(maze, player.position, player.direction)

        if target is None:
            continue

        player.position = target
        visited.append(target)

    if steps == MAX_STEPS_PER_UPDATE:
        player.move_timer = min(player.move_timer, interval)
    return visited


def _next_cell(
    maze: Maze,
    ghost: Ghost,
    distances: dict[Cell, int],
) -> Cell:
    """Choose the ghost's next cell while avoiding U-turns when possible."""
    options = maze.neighbors(ghost.position)
    forward = [cell for cell in options if cell != ghost.previous]
    if forward:
        options = forward
    if not options:
        return ghost.position

    if ghost.mode == GhostMode.FRIGHTENED:
        return max(
            options,
            key=lambda cell: (distances.get(cell, -1), cell[1], cell[0]),
        )

    return min(
        options,
        key=lambda cell: (distances.get(cell, float("inf")), cell[1], cell[0]),
    )


def step_ghost(
    ghost: Ghost,
    maze: Maze,
    dt: float,
    speed: float,
    distances: dict[Cell, int],
) -> list[tuple[Cell, Cell]]:
    """Advance a ghost and return each traversed edge."""
    traversed: list[tuple[Cell, Cell]] = []
    if dt <= 0 or speed <= 0 or ghost.mode == GhostMode.RESPAWNING:
        return traversed

    interval = 1.0 / speed
    ghost.move_timer += dt
    steps = 0

    while ghost.move_timer >= interval and steps < MAX_STEPS_PER_UPDATE:
        ghost.move_timer -= interval
        steps += 1
        old_position = ghost.position
        next_position = _next_cell(maze, ghost, distances)
        ghost.previous = old_position
        ghost.position = next_position
        traversed.append((old_position, next_position))

    if steps == MAX_STEPS_PER_UPDATE:
        ghost.move_timer = min(ghost.move_timer, interval)
    return traversed
