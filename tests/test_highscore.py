"""Highscores survive broken files and keep only a valid top 10."""

import json
from pathlib import Path

import pytest

from pacman.highscore import HighscoreTable, is_valid_name


def table(path: Path) -> HighscoreTable:
    """Return a loaded table bound to `path`."""
    scores = HighscoreTable(path=path, entries=[])
    scores.load()
    return scores


def test_missing_file_gives_empty_table(tmp_path: Path) -> None:
    """No file yet is the normal first launch."""
    assert table(tmp_path / "scores.json").entries == []


@pytest.mark.parametrize("text", ["", "{", "42", '{"a": 1}', '"text"'])
def test_unusable_file_gives_empty_table(tmp_path: Path, text: str) -> None:
    """A corrupted file never crashes the game."""
    path = tmp_path / "scores.json"
    path.write_text(text, encoding="utf-8")
    assert table(path).entries == []


def test_invalid_entries_are_skipped(tmp_path: Path) -> None:
    """Only the valid entries of a hand-edited file are kept."""
    path = tmp_path / "scores.json"
    path.write_text(json.dumps([
        {"name": "Alice", "score": 50},
        {"name": "Way too long name", "score": 10},
        {"name": "Bob", "score": -3},
        {"name": "Eve!", "score": 10},
        {"name": "Carol", "score": "12"},
        "junk",
        {"name": "Dan", "score": 70},
    ]), encoding="utf-8")
    assert [e.name for e in table(path).entries] == ["Dan", "Alice"]


def test_top_ten_round_trip(tmp_path: Path) -> None:
    """The 10 best scores are kept, sorted, and survive a reload."""
    path = tmp_path / "scores.json"
    scores = table(path)
    for score in range(12):
        scores.add(f"P{score}", score * 10)
    scores.save()
    reloaded = table(path).entries
    assert [e.score for e in reloaded] == list(range(110, 10, -10))


@pytest.mark.parametrize("name, score", [("", 1), ("   ", 1), ("A" * 11, 1),
                                         ("Eve!", 1), ("Bob", -1)])
def test_add_rejects_invalid_values(tmp_path: Path, name: str,
                                    score: int) -> None:
    """add() raises ValueError instead of storing a bad entry."""
    scores = table(tmp_path / "scores.json")
    with pytest.raises(ValueError):
        scores.add(name, score)
    assert scores.entries == []


def test_save_error_does_not_crash(tmp_path: Path,
                                   capsys: pytest.CaptureFixture[str]) -> None:
    """Saving into a directory path only prints a warning."""
    scores = HighscoreTable(path=tmp_path, entries=[])
    scores.add("Alice", 10)
    scores.save()
    assert "cannot save" in capsys.readouterr().err


def test_valid_names() -> None:
    """Names have 1 to 10 letters, digits or spaces."""
    assert is_valid_name("Alice 42")
    assert not is_valid_name("Alice_42")
