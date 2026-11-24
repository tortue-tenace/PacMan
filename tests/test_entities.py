"""Tests A3/A4/A8 for pacman.entities."""

from pacman.entities import (Direction, Ghost, GhostMode, Player, step_ghost,
                             step_player)
from pacman.maze import Maze, Wall


def corridor() -> Maze:
    return Maze(3, 1, [[
        int(Wall.NORTH | Wall.SOUTH | Wall.WEST),
        int(Wall.NORTH | Wall.SOUTH),
        int(Wall.NORTH | Wall.SOUTH | Wall.EAST),
    ]])


def test_player_is_blocked_by_wall() -> None:
    maze = corridor()
    player = Player(position=(0, 0), spawn=(0, 0),
                    next_direction=Direction.LEFT)
    step_player(player, maze, 1.0, 5.0)
    assert player.position == (0, 0)


def test_player_direction_buffer() -> None:
    maze = corridor()
    player = Player(position=(0, 0), spawn=(0, 0), direction=Direction.RIGHT,
                    next_direction=Direction.UP)
    step_player(player, maze, 0.21, 5.0)
    assert player.position == (1, 0)
    assert player.direction == Direction.RIGHT
    assert player.next_direction == Direction.UP


def test_chase_reduces_distance() -> None:
    maze = corridor()
    ghost = Ghost(position=(2, 0), home=(2, 0))
    distances = maze.distances_from((0, 0))
    before = distances[ghost.position]
    step_ghost(ghost, maze, 1.0, 1.0, distances)
    assert distances[ghost.position] < before


def test_frightened_increases_distance() -> None:
    maze = corridor()
    ghost = Ghost(position=(1, 0), home=(2, 0), mode=GhostMode.FRIGHTENED)
    distances = maze.distances_from((0, 0))
    before = distances[ghost.position]
    step_ghost(ghost, maze, 1.0, 1.0, distances)
    assert distances[ghost.position] > before
