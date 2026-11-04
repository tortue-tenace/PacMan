"""Screen state machine: menu, game, pause, end screens, name input.

Owner: B (tasks B3, B4).
"""
import pygame

from enum import Enum, auto

from pacman.config import Config

from pacman.entities import Direction

from pacman.game import Game, GameEvent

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

    KEY_TO_DIRECTION = {
    pygame.K_UP: Direction.UP, pygame.K_w: Direction.UP,
    pygame.K_DOWN: Direction.DOWN, pygame.K_s: Direction.DOWN,
    pygame.K_LEFT: Direction.LEFT, pygame.K_a: Direction.LEFT,
    pygame.K_RIGHT: Direction.RIGHT, pygame.K_d: Direction.RIGHT,
}
    def __init__(self, config: Config) -> None:
        """Prepare the application; the window opens in `run`."""
        self.config = config
        self.screen = Screen.MAIN_MENU
        self.game = Game(config)

    def handle_event(self, event: pygame.event.Event) -> None:
        """React to one input event according to the current screen."""
        if event.type != pygame.KEYDOWN:
            return

    def draw(self) -> None:
        """Draw the current screen into the window."""
        self.window.fill((0, 0, 0))

    def update(self, dt: float) -> None:
        """Advance the game and switch screens on game events."""
        if self.screen != Screen.PLAYING:
            return                      # menu, pause... : rien ne bouge
        for event in self.game.update(dt):
            if event == GameEvent.GAME_OVER:
                self.screen = Screen.GAME_OVER
            elif event == GameEvent.VICTORY:
                self.screen = Screen.VICTORY

    def run(self) -> None:
        """Open the window and run until the player exits."""

        FPS = 60
        WINDOW_SIZE = (800, 600)

        pygame.init()
        try:
            self.window = pygame.display.set_mode(WINDOW_SIZE)
            pygame.display.set_caption("Pac-Man")
            clock = pygame.time.Clock()
            running = True
            while running:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        running = False
                    else:
                        self.handle_event(event)
                dt = clock.tick(FPS) / 1000
                self.update(dt)
                self.draw()
                pygame.display.flip()
                clock.tick(FPS)
        finally:
            pygame.quit()

