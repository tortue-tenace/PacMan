"""Check UI navigation, score submission and drawing without a display."""

import os
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

from pacman.config import Config  # noqa: E402
from pacman.entities import Ghost, Player  # noqa: E402
from pacman.game import GameState  # noqa: E402
from pacman.maze import Maze  # noqa: E402
from pacman.ui.app import App, Screen  # noqa: E402
from pacman.ui.renderer import window_size  # noqa: E402


def press(app: App, key: int, text: str = "") -> None:
    """Send a keyboard press to the application."""
    app.handle_event(pygame.event.Event(
        pygame.KEYDOWN, key=key, unicode=text,
    ))


def test_navigation_and_rendering(tmp_path: Path) -> None:
    """Every screen draws; pause navigation preserves the current game."""
    pygame.init()
    try:
        app = App(Config(highscore_filename=str(tmp_path / "scores.json")))
        app.open_window()
        press(app, pygame.K_RETURN)
        assert app.screen == Screen.PLAYING
        app.draw()  # The game logic does not provide a state yet.
        app.game.state = GameState(
            maze=Maze(2, 2, [[9, 3], [12, 6]]),
            player=Player((0, 0)), ghosts=[Ghost((1, 1), (1, 1))],
            pacgums={(1, 0)}, super_pacgums={(0, 1)}, score=123,
        )
        app._fit_window()
        assert app.window.get_size() == window_size(app.game.state.maze)
        game = app.game
        press(app, pygame.K_p)
        assert app.screen == Screen.PAUSED
        press(app, pygame.K_RETURN)
        assert app.screen == Screen.PLAYING
        assert app.game is game
        for screen in Screen:
            app.screen = screen
            app.draw()
        app.screen = Screen.PAUSED
        press(app, pygame.K_DOWN)
        press(app, pygame.K_RETURN)
        assert app.screen == Screen.MAIN_MENU
        press(app, pygame.K_UP)
        press(app, pygame.K_RETURN)
        assert not app.running
    finally:
        pygame.quit()


def test_name_input_saves_once(tmp_path: Path) -> None:
    """Only a valid name submits the final score, once, then returns home."""
    path = tmp_path / "scores.json"
    app = App(Config(highscore_filename=str(path)))
    app.screen = Screen.GAME_OVER
    press(app, pygame.K_RETURN)
    assert app.screen == Screen.NAME_INPUT
    press(app, pygame.K_RETURN)
    assert not path.exists()
    for char in "Alice!?123456789":
        press(app, pygame.K_a, char)
    assert app.player_name == "Alice12345"
    press(app, pygame.K_BACKSPACE)
    assert app.player_name == "Alice1234"
    press(app, pygame.K_RETURN)
    assert app.screen == Screen.MAIN_MENU
    assert path.exists()
    assert len(app.highscores.entries) == 1
    app.highscores.load()
    assert app.highscores.entries[0].name == "Alice1234"
    app.handle_event(pygame.event.Event(pygame.QUIT))
    assert not app.running
