"""Game configuration: defaults and loading from a commented JSON file.

Owner: B (task B1).
"""
import json
import pydantic
from pydantic import BaseModel, Field

class LevelConfig(BaseModel):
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


class Config(BaseModel):
    """Validated game configuration with safe defaults."""

    highscore_filename: str = "highscores.json"
    lives: int = 3
    points_per_pacgum: int = 10
    points_per_super_pacgum: int = 50
    points_per_ghost: int = 200
    level_max_time: int = 90
    frightened_duration: int = 7
    ghost_respawn_delay: int = 5
    levels: list[LevelConfig] = Field(default_factory=_default_levels)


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
        with open(path) as f:
            text: str = "".join(l for l in f if not l.lstrip().startswith("#"))
        json_dict = json.loads(text)
        config = Config.model_validate(json_dict)
    except (FileNotFoundError, PermissionError, json.JSONDecodeError, pydantic.ValidationError) as e:
        raise ConfigError(e)
    print(config)
    return config

load_config("/home/thattal/PacMan/config.json")