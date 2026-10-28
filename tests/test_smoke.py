"""Smoke tests for the shared contracts."""

from mazegenerator import MazeGenerator

from pacman.config import Config
from pacman.maze import Maze, Wall


def test_default_config_has_ten_levels() -> None:
    """The default config is playable on its own."""
    config = Config()
    assert len(config.levels) >= 10
    assert config.levels[0].seed == 42


def test_generator_matches_wall_encoding() -> None:
    """The assigned package uses the bits our Wall enum expects."""
    grid = MazeGenerator(size=(21, 15), perfect=False, seed=42).maze
    maze = Maze(width=21, height=15, walls=grid)
    assert not maze.can_move((0, 0), Wall.NORTH)
    assert not maze.can_move((0, 0), Wall.WEST)
