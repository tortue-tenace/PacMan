"""Screen state machine: menu, game, pause, end screens, name input.

Owner: B (tasks B3, B4).
"""

from enum import Enum, auto

from pacman.config import Config


class Screen(Enum):
    """Screens of the application."""

    MAIN_MENU = auto()
    HIGHSCORES = auto()
    INSTRUCTIONS = auto()
    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()
    VICTORY = auto()
    NAME_INPUT = auto()


class App:
    """Owns the window, the main loop and the current screen."""

    def __init__(self, config: Config) -> None:
        """Prepare the application; the window opens in `run`."""
        self.config = config
        self.screen = Screen.MAIN_MENU

    def run(self) -> None:
        """Open the window and run until the player exits."""
        # TODO(B3): choose the graphical library, then the main loop.
        print("UI not implemented yet")
