"""Persistent top-10 highscores stored in a JSON file.

Owner: B (task B2).
"""
from pathlib import Path
from pydantic import BaseModel, ValidationError
import sys, os
import json

MAX_ENTRIES = 10
MAX_NAME_LENGTH = 10


class HighscoreEntry(BaseModel):
    """One line of the highscore table."""

    name: str
    score: int


class HighscoreTable(BaseModel):
    """Loads, updates and saves the highscores."""

    path: Path
    entries: list[HighscoreEntry]

    def load(self) -> None:
        """Read the file; a missing or invalid file gives an empty table."""
        try:
            with open(self.path, 'r') as f:
                data = json.load(f)
            entries = [HighscoreEntry.model_validate(e) for e in data]
        except (OSError, json.JSONDecodeError, ValidationError) as e:
            entries = []
        entries.sort(key=lambda e: e.score, reverse=True)
        self.entries = entries[:MAX_ENTRIES]

    def save(self) -> None:
        """Write the table to disk without crashing on errors."""
        try:
            with open(self.path, 'w') as f:
                json.dump([e.model_dump() for e in self.entries], f, indent=2)
        except (OSError, ValidationError, json.JSONDecodeError) as e:
            print(e, file=sys.stderr)

    def add(self, name: str, score: int) -> None:
        """Insert a score and keep only the best MAX_ENTRIES.

        Raises:
            ValueError: If the name is invalid or the score is negative.
        """
        if not is_valid_name(name):
            raise ValueError(f"invalid player name: {name!r}")
        if score < 0:
            raise ValueError(f"score must be >= 0, got {score}")
        self.entries.append(HighscoreEntry(name=name, score=score))
        self.entries.sort(key=lambda e: e.score, reverse=True)
        self.entries = self.entries[:MAX_ENTRIES]


def is_valid_name(name: str) -> bool:
    """Tell whether a player name can be stored."""
    return (
        0 < len(name.strip())
        and len(name) <= MAX_NAME_LENGTH
        and all(c.isalnum() or c == " " for c in name)
    )

