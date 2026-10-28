"""Persistent top-10 highscores stored in a JSON file.

Owner: B (task B2).
"""

from dataclasses import dataclass

MAX_ENTRIES = 10
MAX_NAME_LENGTH = 10


@dataclass
class HighscoreEntry:
    """One line of the highscore table."""

    name: str
    score: int


class HighscoreTable:
    """Loads, updates and saves the highscores."""

    def __init__(self, path: str) -> None:
        """Bind the table to a file; nothing is read yet."""
        self.path = path
        self.entries: list[HighscoreEntry] = []

    def load(self) -> None:
        """Read the file; a missing or invalid file gives an empty table."""
        # TODO(B2)

    def save(self) -> None:
        """Write the table to disk without crashing on errors."""
        # TODO(B2)

    def add(self, name: str, score: int) -> None:
        """Insert a score and keep only the best MAX_ENTRIES."""
        # TODO(B2): validate name (alphanumeric and spaces) and score >= 0.


def is_valid_name(name: str) -> bool:
    """Tell whether a player name can be stored."""
    # TODO(B2)
    return False
