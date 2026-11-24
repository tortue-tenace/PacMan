"""Tests A1/A8 for pacman.maze."""

import pytest

from pacman.maze import Maze, MazeError, Wall


def test_valid_3x3_maze_is_connected() -> None:
    walls = [
        [int(Wall.NORTH | Wall.WEST), int(Wall.NORTH),
         int(Wall.NORTH | Wall.EAST)],
        [int(Wall.WEST), 0, int(Wall.EAST)],
        [int(Wall.SOUTH | Wall.WEST), int(Wall.SOUTH),
         int(Wall.SOUTH | Wall.EAST)],
    ]
    maze = Maze(3, 3, walls)
    maze.validate()
    assert len(maze.open_cells()) == 9
    assert len(maze.distances_from((0, 0))) == 9


def test_asymmetric_wall_is_rejected() -> None:
    maze = Maze(2, 1, [[int(Wall.NORTH | Wall.SOUTH | Wall.WEST | Wall.EAST),
                        int(Wall.NORTH | Wall.SOUTH | Wall.EAST)]])
    with pytest.raises(MazeError, match="inconsistent wall"):
        maze.validate()


def test_disconnected_open_cells_are_rejected() -> None:
    maze = Maze(
        3,
        2,
        [
            [
                int(Wall.NORTH | Wall.SOUTH | Wall.WEST),
                int(Wall.NORTH | Wall.SOUTH),
                int(Wall.NORTH | Wall.SOUTH | Wall.EAST),
            ],
            [
                int(Wall.NORTH | Wall.SOUTH | Wall.WEST),
                int(Wall.NORTH | Wall.SOUTH),
                int(Wall.NORTH | Wall.SOUTH | Wall.EAST),
            ],
        ],
    )

    with pytest.raises(MazeError, match="unreachable"):
        maze.validate()


def test_nearest_open_cell_is_deterministic() -> None:
    closed = 15
    maze = Maze(2, 2, [[closed, 7], [13, 6]])
    assert maze.nearest_open_cell((0, 0)) == (1, 0)
