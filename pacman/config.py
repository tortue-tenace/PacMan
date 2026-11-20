"""Game configuration: defaults and loading from a commented JSON file.

Owner: B (task B1).
"""

import json
import sys
from typing import Any

from pydantic import (BaseModel, Field, ModelWrapValidatorHandler,
                      ValidationError, model_validator)
from typing_extensions import Self

MIN_WIDTH, MAX_WIDTH = 14, 39
"""The generator needs 14 x 10 cells for its '42' pattern."""
MIN_HEIGHT, MAX_HEIGHT = 10, 22
"""39 x 22 cells of 32 pixels, plus the HUD, fit in a 1280 x 800 screen."""
MIN_LEVELS = 10
"""The subject requires at least 10 levels."""


def _warn(message: str) -> None:
    """Print a configuration warning on stderr."""
    print(f"config: {message}", file=sys.stderr)


def _describe(value: Any) -> str:
    """Return a short readable form of a default value for warnings."""
    if isinstance(value, list):
        return f"the {len(value)} default entries"
    return repr(value)


class _FallbackModel(BaseModel):
    """Model whose invalid fields fall back to their defaults."""

    @model_validator(mode="wrap")
    @classmethod
    def _fallback_invalid_fields(
            cls, value: Any, handler: ModelWrapValidatorHandler[Self]
    ) -> Self:
        """Replace each invalid field by its default and warn about it.

        A value that is not an object cannot be repaired, so its
        ValidationError is raised again.
        """
        try:
            return handler(value)
        except ValidationError as exc:
            if not isinstance(value, dict):
                raise
            cleaned = dict(value)
            handled: set[str] = set()
            for error in exc.errors():
                name = str(error["loc"][0])
                field = cls.model_fields.get(name)
                if name in handled or field is None:
                    continue
                handled.add(name)
                default = field.get_default(call_default_factory=True)
                _warn(f"{cls.__name__}.{name} = {error['input']!r} is "
                      f"invalid ({error['msg']}), using {_describe(default)}")
                cleaned.pop(name, None)
            return handler(cleaned)


class LevelConfig(_FallbackModel):
    """Parameters of a single level.

    Attributes:
        width: Maze width in cells.
        height: Maze height in cells.
        seed: Generator seed, or None for a random maze.
    """

    width: int = Field(default=21, ge=MIN_WIDTH, le=MAX_WIDTH, strict=True)
    height: int = Field(default=15, ge=MIN_HEIGHT, le=MAX_HEIGHT,
                        strict=True)
    seed: int | None = Field(default=None, ge=0, strict=True)


def _default_levels() -> list[LevelConfig]:
    """Return the default 10 levels, the first one with a fixed seed."""
    return [LevelConfig(seed=42)] + [LevelConfig() for _ in range(9)]


class Config(_FallbackModel):
    """Validated game configuration with safe defaults.

    Integers are strict: true, "3" or 3.0 are rejected, not converted.
    """

    highscore_filename: str = Field(default="highscores.json", min_length=1,
                                    strict=True)
    lives: int = Field(default=3, ge=1, le=9, strict=True)
    points_per_pacgum: int = Field(default=10, ge=0, le=10_000, strict=True)
    points_per_super_pacgum: int = Field(default=50, ge=0, le=10_000,
                                         strict=True)
    points_per_ghost: int = Field(default=200, ge=0, le=10_000, strict=True)
    level_max_time: int = Field(default=90, ge=10, le=600, strict=True)
    frightened_duration: int = Field(default=7, ge=1, le=30, strict=True)
    ghost_respawn_delay: int = Field(default=5, ge=1, le=30, strict=True)
    levels: list[LevelConfig] = Field(default_factory=_default_levels,
                                      min_length=MIN_LEVELS)


class ConfigError(Exception):
    """Raised when the config file cannot be used at all."""


def load_config(path: str) -> Config:
    """Load and validate a configuration file.

    Invalid values are replaced by their defaults with a warning on
    stderr; unknown keys are ignored.

    Args:
        path: Path to a JSON file that may contain '#' comment lines.

    Returns:
        The validated configuration.

    Raises:
        ConfigError: If the file is unreadable, is not valid JSON or its
            root is not a JSON object.
    """
    try:
        with open(path, encoding="utf-8") as file:
            text = "".join(line for line in file
                           if not line.lstrip().startswith("#"))
        data = json.loads(text)
    except (OSError, UnicodeDecodeError) as error:
        raise ConfigError(f"{path}: cannot read the file ({error})") from error
    except json.JSONDecodeError as error:
        raise ConfigError(f"{path}: invalid JSON ({error})") from error
    if not isinstance(data, dict):
        raise ConfigError(f"{path}: the root must be a JSON object")
    try:
        return Config.model_validate(data)
    except ValidationError as error:
        raise ConfigError(f"{path}: {error}") from error
