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
        """Insert a score and keep only the best MAX_ENTRIES."""
        # TODO(B2): validate name (alphanumeric and spaces) and score >= 0.


def is_valid_name(name: str) -> bool:
    """Tell whether a player name can be stored."""
    # TODO(B2)
    return False
