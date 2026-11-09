"""Screen state machine: menu, game, pause, end screens, name input.

Owner: B (tasks B3, B4).
"""

from enum import Enum, auto
from pathlib import Path

import pygame

from pacman.config import Config
from pacman.entities import Direction, GhostMode
from pacman.game import Game, GameEvent
from pacman.highscore import HighscoreTable, MAX_NAME_LENGTH, is_valid_name
from pacman.maze import Wall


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
        self.running = True
        self.selection = 0
        self.player_name = ""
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
            count = 4 if self.screen == Screen.MAIN_MENU else 2
            if key in (pygame.K_UP, pygame.K_w):
                self.selection = (self.selection - 1) % count
            elif key in (pygame.K_DOWN, pygame.K_s):
                self.selection = (self.selection + 1) % count
            elif key in (pygame.K_RETURN, pygame.K_SPACE):
                if self.screen == Screen.PAUSED:
                    self.screen = (Screen.PLAYING if self.selection == 0
                                   else Screen.MAIN_MENU)
                elif self.selection == 0:
                    self.game = Game(self.config)
                    self.screen = Screen.PLAYING
                elif self.selection == 1:
                    self.screen = Screen.HIGHSCORES
                elif self.selection == 2:
                    self.screen = Screen.INSTRUCTIONS
                else:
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
        elif self.screen in (Screen.HIGHSCORES, Screen.INSTRUCTIONS):
            if key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
                self.screen = Screen.MAIN_MENU
                self.selection = 0
        elif self.screen in (Screen.GAME_OVER, Screen.VICTORY):
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                self.player_name = ""
                self.screen = Screen.NAME_INPUT
        elif self.screen == Screen.NAME_INPUT:
            if key == pygame.K_BACKSPACE:
                self.player_name = self.player_name[:-1]
            elif key == pygame.K_RETURN:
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

    def _text(self, text: str, y: int, size: int = 30,
              color: tuple[int, int, int] = (240, 240, 240)) -> None:
        """Draw a centered line of text."""
        font = pygame.font.Font(None, size)
        surface = font.render(text, True, color)
        rect = surface.get_rect(center=(self.window.get_width() // 2, y))
        self.window.blit(surface, rect)

    def _draw_game(self) -> None:
        """Draw walls, collectibles, entities and the gameplay HUD."""
        state = self.game.state
        if state is None:
            self._text("Game state is not available yet", 260)
            return
        width, height = self.window.get_size()
        self._text(
            f"Score: {state.score}   Lives: {state.lives}   "
            f"Level: {state.level}   Time: {max(0, int(state.time_left))}",
            30, 26,
        )
        maze = state.maze
        cell = min((width - 40) / maze.width,
                   (height - 120) / maze.height)
        left = (width - cell * maze.width) / 2
        top = 75 + (height - 120 - cell * maze.height) / 2
        for y, row in enumerate(maze.walls):
            for x, walls in enumerate(row):
                x0, y0 = left + x * cell, top + y * cell
                x1, y1 = x0 + cell, y0 + cell
                edges = (
                    (Wall.NORTH, (x0, y0), (x1, y0)),
                    (Wall.EAST, (x1, y0), (x1, y1)),
                    (Wall.SOUTH, (x0, y1), (x1, y1)),
                    (Wall.WEST, (x0, y0), (x0, y1)),
                )
                for wall, start, end in edges:
                    if walls & wall:
                        pygame.draw.line(self.window, (40, 80, 230),
                                         start, end, 2)
        for positions, radius in ((state.pacgums, 0.08),
                                  (state.super_pacgums, 0.2)):
            for x, y in positions:
                pygame.draw.circle(
                    self.window, (255, 220, 170),
                    (round(left + (x + 0.5) * cell),
                     round(top + (y + 0.5) * cell)),
                    max(1, round(cell * radius)),
                )
        colors = [(255, 60, 60), (255, 160, 200),
                  (70, 230, 230), (255, 170, 60)]
        entities = [(state.player.position, (255, 230, 0))]
        for index, ghost in enumerate(state.ghosts):
            if ghost.mode == GhostMode.EATEN:
                continue
            color = ((80, 100, 255) if ghost.mode == GhostMode.FRIGHTENED
                     else colors[index % len(colors)])
            entities.append((ghost.position, color))
        for (x, y), color in entities:
            pygame.draw.circle(
                self.window, color,
                (round(left + (x + 0.5) * cell),
                 round(top + (y + 0.5) * cell)),
                max(1, round(cell * 0.32)),
            )
        self._text("Arrows / WASD: move   P / Esc: pause", height - 20, 22)

    def draw(self) -> None:
        """Draw the current screen into the window."""
        self.window.fill((0, 0, 0))
        if self.screen in (Screen.PLAYING, Screen.PAUSED):
            self._draw_game()
            if self.screen == Screen.PLAYING:
                return
            overlay = pygame.Surface(self.window.get_size(), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 210))
            self.window.blit(overlay, (0, 0))

        titles = {
            Screen.MAIN_MENU: "PAC-MAN", Screen.HIGHSCORES: "TOP 10",
            Screen.INSTRUCTIONS: "INSTRUCTIONS", Screen.PAUSED: "PAUSED",
            Screen.GAME_OVER: "GAME OVER", Screen.VICTORY: "YOU WIN!",
            Screen.NAME_INPUT: "SAVE YOUR SCORE",
        }
        self._text(titles[self.screen], 90, 54, (255, 230, 0))
        if self.screen in (Screen.MAIN_MENU, Screen.PAUSED):
            options = (["Start Game", "View Highscores", "Instructions",
                        "Exit"] if self.screen == Screen.MAIN_MENU
                       else ["Resume", "Return to main menu"])
            for index, option in enumerate(options):
                selected = index == self.selection
                self._text(
                    ("> " if selected else "") + option, 200 + index * 55,
                    color=(255, 230, 0) if selected else (240, 240, 240),
                )
            self._text("Up / Down: select   Enter: confirm", 540, 24)
        elif self.screen == Screen.HIGHSCORES:
            if not self.highscores.entries:
                self._text("No scores yet", 220)
            for index, entry in enumerate(self.highscores.entries):
                self._text(f"{index + 1}. {entry.name}: {entry.score}",
                           160 + index * 33, 28)
            self._text("Enter / Esc: main menu", 540, 24)
        elif self.screen == Screen.INSTRUCTIONS:
            lines = ["Arrows / WASD: move", "P / Esc: pause and resume",
                     "Eat all pacgums to finish each level.",
                     "Power pellets let you eat ghosts for a short time.",
                     "Avoid ghosts and finish before time runs out.",
                     "Complete all levels to win.",
                     "Enter / Esc: main menu"]
            for index, line in enumerate(lines):
                self._text(line, 180 + index * 48, 26)
        else:
            state = self.game.state
            self._text(f"Final score: {state.score if state else 0}", 220, 38)
            if self.screen == Screen.NAME_INPUT:
                self._text("Name (1-10 letters, digits or spaces):", 300)
                self._text(self.player_name + "_", 355, 38, (255, 230, 0))
                self._text("Backspace: erase   Enter: save", 450, 24)
            else:
                if self.screen == Screen.VICTORY:
                    self._text("Congratulations! All levels completed.", 300)
                self._text("Enter: enter your name and save your score", 400)

    def update(self, dt: float) -> None:
        """Advance the game and switch screens on game events."""
        if self.screen != Screen.PLAYING:
            return
        for event in self.game.update(dt):
            if event == GameEvent.GAME_OVER:
                self.screen = Screen.GAME_OVER
            elif event == GameEvent.VICTORY:
                self.screen = Screen.VICTORY

    def run(self) -> None:
        """Open the window and run until the player exits."""
        pygame.init()
        try:
            self.window = pygame.display.set_mode((800, 600))
            pygame.display.set_caption("Pac-Man")
            clock = pygame.time.Clock()
            self.running = True
            while self.running:
                for event in pygame.event.get():
                    self.handle_event(event)
                if not self.running:
                    break
                dt = clock.tick(60) / 1000
                self.update(dt)
                self.draw()
                pygame.display.flip()
        finally:
            pygame.quit()
