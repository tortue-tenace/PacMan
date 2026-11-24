"""Screen state machine: menu, game, pause, end screens, name input.

Owner: B (tasks B3, B4).
"""

import sys
from collections.abc import Callable
from enum import Enum, auto
from pathlib import Path

import pygame

from pacman.config import Config
from pacman.entities import Direction
from pacman.game import Game, GameEvent
from pacman.highscore import HighscoreTable, MAX_NAME_LENGTH, is_valid_name
from pacman.maze import MazeError
from pacman.ui.renderer import (TEXT_COLOR, draw_game, draw_text,
                                window_size)
from pacman.ui.sprites import Sprites


MENU_SIZE = (800, 600)
"""Window size of every screen but the game itself."""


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
    CONFIRM_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)
    ENTER_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER)
    MAIN_MENU_OPTIONS = ("Start Game", "View Highscores", "Instructions",
                         "Exit")
    PAUSE_OPTIONS = ("Resume", "Return to main menu")
    CHEAT_KEYS = {
        pygame.K_i: "invincible", pygame.K_g: "freeze_ghosts",
        pygame.K_b: "speed_boost", pygame.K_t: "freeze_timer",
    }
    """Keys toggling a cheat of Game.cheats while playing."""
    CHEAT_LABELS = {
        "invincible": "invincible", "freeze_ghosts": "frozen ghosts",
        "speed_boost": "speed x2", "freeze_timer": "frozen timer",
    }

    def __init__(self, config: Config) -> None:
        """Prepare the application; the window opens in `run`."""
        self.config = config
        self.screen = Screen.MAIN_MENU
        self.game = Game(config)
        self.running = True
        self.selection = 0
        self.player_name = ""
        self.message = ""
        self.highscores = HighscoreTable(
            path=Path(config.highscore_filename), entries=[],
        )
        self.highscores.load()

    def handle_event(self, event: pygame.event.Event) -> None:
        """React to one input event according to the current screen."""
        if event.type == pygame.QUIT:
            self.running = False
            return
        if event.type != pygame.KEYDOWN:
            return

        key = event.key
        if self.screen in (Screen.MAIN_MENU, Screen.PAUSED):
            options = self._menu_options()
            count = len(options)
            if key in (pygame.K_UP, pygame.K_w):
                self.selection = (self.selection - 1) % count
            elif key in (pygame.K_DOWN, pygame.K_s):
                self.selection = (self.selection + 1) % count
            elif key in self.CONFIRM_KEYS:
                choice = options[self.selection]
                if choice == "Resume":
                    self.screen = Screen.PLAYING
                elif choice == "Return to main menu":
                    self.screen = Screen.MAIN_MENU
                elif choice == "Start Game":
                    self._start_game()
                elif choice == "View Highscores":
                    self.screen = Screen.HIGHSCORES
                elif choice == "Instructions":
                    self.screen = Screen.INSTRUCTIONS
                elif choice == "Exit":
                    self.running = False
                self.selection = 0
            elif key == pygame.K_ESCAPE:
                if self.screen == Screen.PAUSED:
                    self.screen = Screen.PLAYING
                else:
                    self.running = False
        elif self.screen == Screen.PLAYING:
            if key in (pygame.K_ESCAPE, pygame.K_p):
                self.screen = Screen.PAUSED
                self.selection = 0
            elif key in self.KEY_TO_DIRECTION:
                self.game.set_direction(self.KEY_TO_DIRECTION[key])
            elif key in self.CHEAT_KEYS:
                self.game.toggle_cheat(self.CHEAT_KEYS[key])
            elif key == pygame.K_l:
                self.game.add_life()
            elif key == pygame.K_n:
                self._play(self.game.skip_level)
        elif self.screen in (Screen.HIGHSCORES, Screen.INSTRUCTIONS):
            if key == pygame.K_ESCAPE or key in self.CONFIRM_KEYS:
                self.screen = Screen.MAIN_MENU
                self.selection = 0
        elif self.screen in (Screen.GAME_OVER, Screen.VICTORY):
            if key in self.CONFIRM_KEYS:
                self.player_name = ""
                self.screen = Screen.NAME_INPUT
            elif key == pygame.K_ESCAPE:
                self.screen = Screen.MAIN_MENU
                self.selection = 0
        elif self.screen == Screen.NAME_INPUT:
            if key == pygame.K_ESCAPE:
                self.screen = Screen.MAIN_MENU
                self.selection = 0
            elif key == pygame.K_BACKSPACE:
                self.player_name = self.player_name[:-1]
            elif key in self.ENTER_KEYS:
                name = self.player_name.strip()
                if is_valid_name(name):
                    state = self.game.state
                    self.highscores.add(name, state.score if state else 0)
                    self.highscores.save()
                    self.screen = Screen.MAIN_MENU
                    self.selection = 0
            else:
                text = getattr(event, "unicode", "")
                if text and all(c.isalnum() or c == " " for c in text):
                    self.player_name = (self.player_name + text)[
                        :MAX_NAME_LENGTH
                    ]

    def _start_game(self) -> None:
        """Create a new game, or stay on the menu if no maze can be built."""
        try:
            self.game = Game(self.config)
        except (MazeError, ValueError) as error:
            self.message = f"Cannot start a game: {error}"
            return
        self.message = ""
        self.screen = Screen.PLAYING

    def _menu_options(self) -> tuple[str, ...]:
        """Options of the menu shown on the current screen."""
        if self.screen == Screen.MAIN_MENU:
            return self.MAIN_MENU_OPTIONS
        return self.PAUSE_OPTIONS

    def _text(self, text: str, y: int, size: int = 30,
              color: tuple[int, int, int] = TEXT_COLOR) -> None:
        """Draw a centered line of text."""
        draw_text(self.window, text, y, size, color)

    def draw(self) -> None:
        """Draw the current screen into the window."""
        self.window.fill((0, 0, 0))
        if self.screen == Screen.PLAYING:
            cheats = tuple(label for name, label in self.CHEAT_LABELS.items()
                           if getattr(self.game.cheats, name))
            draw_game(self.window, self.game.state, self.sprites, cheats)
            return

        titles = {
            Screen.MAIN_MENU: "PAC-MAN", Screen.HIGHSCORES: "TOP 10",
            Screen.INSTRUCTIONS: "INSTRUCTIONS", Screen.PAUSED: "PAUSED",
            Screen.GAME_OVER: "GAME OVER", Screen.VICTORY: "YOU WIN!",
            Screen.NAME_INPUT: "SAVE YOUR SCORE",
        }
        self._text(titles[self.screen], 90, 54, (255, 230, 0))
        if self.screen in (Screen.MAIN_MENU, Screen.PAUSED):
            for index, option in enumerate(self._menu_options()):
                selected = index == self.selection
                self._text(
                    ("> " if selected else "") + option, 200 + index * 55,
                    color=(255, 230, 0) if selected else (240, 240, 240),
                )
            if self.message and self.screen == Screen.MAIN_MENU:
                self._text(self.message, 470, 24, (255, 90, 90))
            self._text("Up / Down: select   Enter: confirm", 540, 24)
        elif self.screen == Screen.HIGHSCORES:
            if not self.highscores.entries:
                self._text("No scores yet", 220)
            for index, entry in enumerate(self.highscores.entries):
                self._text(f"{index + 1}. {entry.name}: {entry.score}",
                           160 + index * 33, 28)
            self._text("Enter / Esc: main menu", 540, 24)
        elif self.screen == Screen.INSTRUCTIONS:
            lines = ["Arrows / WASD: move   P / Esc: pause",
                     "Eat all pacgums before the time runs out.",
                     "Super-pacgums let you eat ghosts for a short time.",
                     "Avoid ghosts. Complete all levels to win.",
                     "Cheats: I invincible   G freeze ghosts   B speed x2",
                     "T freeze timer   L extra life   N next level",
                     "Enter / Esc: main menu"]
            for index, line in enumerate(lines):
                self._text(line, 180 + index * 50, 26)
        else:
            state = self.game.state
            self._text(f"Final score: {state.score if state else 0}", 220, 38)
            if self.screen == Screen.NAME_INPUT:
                self._text("Name (1-10 letters, digits or spaces):", 300)
                self._text(self.player_name + "_", 355, 38, (255, 230, 0))
                self._text("Backspace: erase   Enter: save   Esc: skip",
                           450, 24)
            else:
                if self.screen == Screen.VICTORY:
                    self._text("Congratulations! All levels completed.", 300)
                self._text("Enter: enter your name and save your score", 400)
                self._text("Esc: main menu without saving", 440, 24)

    def update(self, dt: float) -> None:
        """Advance the game and switch screens on game events."""
        if self.screen != Screen.PLAYING:
            return
        self._play(lambda: self.game.update(dt))

    def _play(self, step: Callable[[], list[GameEvent]]) -> None:
        """Run one game step, then switch screens on its events.

        A maze that cannot be generated for the next level stops the game
        and goes back to the main menu with a message.
        """
        try:
            events = step()
        except MazeError as error:
            self.message = f"Game stopped: {error}"
            self.screen = Screen.MAIN_MENU
            self.selection = 0
            return
        for event in events:
            if event == GameEvent.GAME_OVER:
                self.screen = Screen.GAME_OVER
            elif event == GameEvent.VICTORY:
                self.screen = Screen.VICTORY

    def open_window(self) -> None:
        """Open the window, then load the sprites, which need a display.

        Raises:
            OSError, ValueError, pygame.error: If a sprite cannot be loaded.
        """
        self.window = pygame.display.set_mode(MENU_SIZE)
        pygame.display.set_caption("Pac-Man")
        self.sprites = Sprites()

    def _fit_window(self) -> None:
        """Resize the window to the maze while playing, else to MENU_SIZE."""
        size = MENU_SIZE
        state = self.game.state
        if self.screen == Screen.PLAYING and state is not None:
            size = window_size(state.maze)
        if self.window.get_size() != size:
            self.window = pygame.display.set_mode(size)

    def run(self) -> None:
        """Open the window and run until the player exits."""
        pygame.init()
        try:
            try:
                self.open_window()
            except (OSError, ValueError, pygame.error) as e:
                print(f"Error: cannot load the sprites: {e}", file=sys.stderr)
                return
            clock = pygame.time.Clock()
            self.running = True
            while self.running:
                for event in pygame.event.get():
                    self.handle_event(event)
                if not self.running:
                    break
                dt = clock.tick(60) / 1000
                self.update(dt)
                self._fit_window()
                self.draw()
                pygame.display.flip()
        finally:
            pygame.quit()
