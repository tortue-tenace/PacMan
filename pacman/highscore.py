"""Persistent top-10 highscores stored in a JSON file.

Owner: B (task B2).
"""

import json
import sys
from pathlib import Path

from pydantic import BaseModel, Field, ValidationError, field_validator

MAX_ENTRIES = 10
MAX_NAME_LENGTH = 10


def _warn(message: str) -> None:
    """Print a highscore warning on stderr."""
    print(f"highscores: {message}", file=sys.stderr)


class HighscoreEntry(BaseModel):
    """One line of the highscore table.

    Building an entry with an invalid name or a negative score raises
    ValidationError, which is a ValueError.
    """

    name: str = Field(strict=True)
    score: int = Field(ge=0, strict=True)

    @field_validator("name")
    @classmethod
    def _check_name(cls, name: str) -> str:
        """Reject names that is_valid_name refuses."""
        if not is_valid_name(name):
            raise ValueError(f"1 to {MAX_NAME_LENGTH} letters, digits or "
                             "spaces expected")
        return name


class HighscoreTable(BaseModel):
    """Loads, updates and saves the highscores."""

    path: Path
    entries: list[HighscoreEntry]

    def load(self) -> None:
        """Read the file; a missing or invalid file gives an empty table.

        Invalid entries are skipped with a warning, the others are kept.
        """
        try:
            with open(self.path, encoding="utf-8") as file:
                data = json.load(file)
        except FileNotFoundError:
            data = []
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
            _warn(f"cannot read {self.path} ({error}), starting empty")
            data = []
        if not isinstance(data, list):
            _warn(f"{self.path} does not contain a list, starting empty")
            data = []
        entries = []
        for item in data:
            try:
                entries.append(HighscoreEntry.model_validate(item))
            except ValidationError:
                _warn(f"invalid entry {item!r} ignored")
        entries.sort(key=lambda entry: entry.score, reverse=True)
        self.entries = entries[:MAX_ENTRIES]

    def save(self) -> None:
        """Write the table to disk without crashing on errors."""
        try:
            with open(self.path, "w", encoding="utf-8") as file:
                json.dump([entry.model_dump() for entry in self.entries],
                          file, indent=2)
        except OSError as error:
            _warn(f"cannot save {self.path} ({error})")

    def add(self, name: str, score: int) -> None:
        """Insert a score and keep only the best MAX_ENTRIES.

        Raises:
            ValueError: If the name is invalid or the score is negative.
        """
        self.entries.append(HighscoreEntry(name=name, score=score))
        self.entries.sort(key=lambda entry: entry.score, reverse=True)
        self.entries = self.entries[:MAX_ENTRIES]


def is_valid_name(name: str) -> bool:
    """Tell whether a player name can be stored."""
    return (
        0 < len(name.strip())
        and len(name) <= MAX_NAME_LENGTH
        and all(c.isalnum() or c == " " for c in name)
    )
