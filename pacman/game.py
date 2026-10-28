"""Game logic, independent from any graphical library.

The UI reads `GameState` to draw and receives `GameEvent`s to switch
screens. Owner: A (tasks A2, A5, A6).
"""

from dataclasses import dataclass, field
from enum import Enum, auto

from pacman.config import Config
from pacman.entities import Direction, Ghost, Player
from pacman.maze import Cell, Maze


class GameEvent(Enum):
    """Events sent by the game to the UI."""

    LEVEL_WON = auto()
    LIFE_LOST = auto()
    GAME_OVER = auto()
    VICTORY = auto()


@dataclass
class GameState:
    """Everything the UI needs to draw a frame and the HUD."""

    maze: Maze
    player: Player
    ghosts: list[Ghost]
    pacgums: set[Cell] = field(default_factory=set)
    super_pacgums: set[Cell] = field(default_factory=set)
    score: int = 0
    lives: int = 3
    level: int = 1
    time_left: float = 0.0
    paused: bool = False


class Game:
    """Runs levels, movement, collisions, scoring and progression."""

    def __init__(self, config: Config) -> None:
        """Create a new game from a validated configuration."""
        self.config = config
        self.state: GameState | None = None
        # TODO(A2, A6): build level 1 and its GameState.

    def set_direction(self, direction: Direction) -> None:
        """Queue the player's next direction from keyboard input."""
        # TODO(A3)

    def update(self, dt: float) -> list[GameEvent]:
        """Advance the game by `dt` seconds and return what happened."""
        # TODO(A3-A6): move entities, collisions, scoring, timer, levels.
        return []
