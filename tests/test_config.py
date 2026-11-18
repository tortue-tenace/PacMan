"""Broken configuration files must never stop the game."""

import json
from pathlib import Path
from typing import Any

import pytest

from pacman.config import Config, ConfigError, load_config


def load(tmp_path: Path, text: str) -> Config:
    """Write `text` to a config file and load it."""
    path = tmp_path / "config.json"
    path.write_text(text, encoding="utf-8")
    return load_config(str(path))


def load_dict(tmp_path: Path, data: Any) -> Config:
    """Write `data` as JSON to a config file and load it."""
    return load(tmp_path, json.dumps(data))


def test_example_config_is_valid(capsys: pytest.CaptureFixture[str]) -> None:
    """The shipped config.json loads without any warning."""
    config = load_config("config.json")
    assert len(config.levels) >= 10
    assert capsys.readouterr().err == ""


def test_comments_and_unknown_keys(tmp_path: Path) -> None:
    """'#' lines and unknown keys are ignored."""
    config = load(tmp_path, '# comment\n{\n  # lives\n  "lives": 5,\n'
                            '  "foo": 1\n}\n')
    assert config.lives == 5


@pytest.mark.parametrize("value", [-5, 0, 100, "abc", "3", True, None, 3.5])
def test_invalid_lives_fall_back(tmp_path: Path, value: Any,
                                 capsys: pytest.CaptureFixture[str]) -> None:
    """An invalid value is replaced by its default with a warning."""
    config = load_dict(tmp_path, {"lives": value, "points_per_ghost": 300})
    assert config.lives == 3
    assert config.points_per_ghost == 300
    err = capsys.readouterr().err
    assert "Config.lives" in err and repr(value) in err


def test_invalid_level_field_keeps_the_rest(tmp_path: Path) -> None:
    """Only the invalid field of a level falls back."""
    levels = [{"width": 25, "height": 19}] * 9 + [{"width": 3, "height": 19}]
    config = load_dict(tmp_path, {"levels": levels})
    assert (config.levels[0].width, config.levels[0].height) == (25, 19)
    assert (config.levels[9].width, config.levels[9].height) == (21, 19)


@pytest.mark.parametrize("levels", ["abc", [], [{"width": 25}] * 3,
                                    [{"width": 25}] * 9 + ["abc"]])
def test_unusable_levels_fall_back(tmp_path: Path, levels: Any) -> None:
    """A list that is not usable gives the 10 default levels."""
    config = load_dict(tmp_path, {"levels": levels})
    assert config.levels == Config().levels


def test_empty_highscore_filename(tmp_path: Path) -> None:
    """An empty file name falls back to the default one."""
    config = load_dict(tmp_path, {"highscore_filename": ""})
    assert config.highscore_filename == "highscores.json"


@pytest.mark.parametrize("text", ["", "# only comments\n", "[1, 2]", "{",
                                  "42"])
def test_unusable_file_raises(tmp_path: Path, text: str) -> None:
    """A file that is not a JSON object raises ConfigError."""
    with pytest.raises(ConfigError):
        load(tmp_path, text)


def test_missing_file_or_directory_raises(tmp_path: Path) -> None:
    """A missing file or a directory raises ConfigError."""
    for path in (tmp_path / "missing.json", tmp_path):
        with pytest.raises(ConfigError):
            load_config(str(path))
