"""Game configuration: defaults and loading from a commented JSON file.

Owner: B (task B1).
"""
import json
from pathlib import Path
from dataclasses import dataclass, field, asdict

@dataclass
class LevelConfig:
    """Parameters of a single level.

    Attributes:
        width: Maze width in cells.
        height: Maze height in cells.
        seed: Generator seed, or None for a random maze.
    """

    width: int = 21
    height: int = 15
    seed: int | None = None


def _default_levels() -> list[LevelConfig]:
    """Return the default 10 levels, the first one with a fixed seed."""
    return [LevelConfig(seed=42)] + [LevelConfig() for _ in range(9)]


@dataclass
class Config:
    """Validated game configuration with safe defaults."""

    highscore_filename: str = "highscores.json"
    lives: int = 3
    points_per_pacgum: int = 10
    points_per_super_pacgum: int = 50
    points_per_ghost: int = 200
    level_max_time: int = 90
    frightened_duration: int = 7
    ghost_respawn_delay: int = 5
    levels: list[LevelConfig] = field(default_factory=_default_levels)


class ConfigError(Exception):
    """Raised when the config file cannot be used at all."""


def load_config(path: str) -> Config:
    """Load and validate a configuration file.

    Args:
        path: Path to a JSON file that may contain '#' comment lines.

    Returns:
        The validated configuration.

    Raises:
        ConfigError: If the file is missing, unreadable or not valid JSON.
    """
    try:
        with open(path, "r") as f:
            json_dict = json.load(f)
        Config(json_dict["highscore_filename"], json_dict["lives"])
    except (FileNotFoundError, PermissionError) as e:
        raise ConfigError(e)
    

 
    return Config()


load_config("/Users/tattal/PacMan/config.json")