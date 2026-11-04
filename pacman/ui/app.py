"""Screen state machine: menu, game, pause, end screens, name input.

Owner: B (tasks B3, B4).
"""
import pygame 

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
        pygame.init()
        pygame.display.set_mode((400, 400))
        running: bool = True

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

        pygame.quit()
        print("UI not implemented yet")
