*This activity has been created as part of the 42 curriculum by thattal, cabazill.*

# Pac-Man

## Description

A playable Pac-Man in Python, built with pygame. Each level is a maze made
by an A-Maze-ing package written by another group. The player eats every
pacgum of a level before the time runs out, while 4 ghosts chase them.
Super-pacgums in the corners make the ghosts edible for a short time.

The game has 10 levels or more, a main menu, a pause menu, a persistent
top 10 of highscores and a cheat mode for reviewers. Every game parameter
comes from a commented JSON configuration file. The game is packaged with
PyInstaller and published on itch.io.

## Instructions

Requirements: Python 3.10.1 or later. Python 3.10.0 works for playing, but
PyInstaller does not support it, so `make package` fails with it.

```console
make install                  # venv, dependencies and the maze package
make install PYTHON=python3.13  # same, with a chosen Python
make run                      # python3 pac-man.py config.json
make run CONFIG=other.json
make debug                    # run under pdb
make test                     # pytest
make lint                     # flake8 and mypy
make package                  # PyInstaller build in dist/pacman/
make clean
```

The program takes exactly one argument, the configuration file:

```console
python3 pac-man.py config.json
```

Controls: arrows or WASD to move, P or Esc to pause, Enter to confirm in
menus.

## Configuration

`config.json` is JSON in which lines starting with `#` are comments.
Missing keys take their default value. An invalid value (wrong type, out of
range) is replaced by its default with a message on stderr, and the game
starts anyway. Unknown keys are ignored. Only a file that cannot be used at
all (missing, unreadable, invalid JSON, root not an object) stops the
program, with an error message and no traceback.

| Key | Type | Range | Default |
|---|---|---|---|
| `highscore_filename` | string | not empty | `"highscores.json"` |
| `lives` | integer | 1 to 9 | 3 |
| `points_per_pacgum` | integer | 0 to 10000 | 10 |
| `points_per_super_pacgum` | integer | 0 to 10000 | 50 |
| `points_per_ghost` | integer | 0 to 10000 | 200 |
| `level_max_time` | integer, seconds | 10 to 600 | 90 |
| `frightened_duration` | integer, seconds | 1 to 30 | 7 |
| `ghost_respawn_delay` | integer, seconds | 1 to 30 | 5 |
| `levels` | list of levels | at least 10 | 10 levels of 21 x 15, the first with seed 42 |

Each level is an object:

| Key | Type | Range | Default |
|---|---|---|---|
| `width` | integer, cells | 14 to 39 | 21 |
| `height` | integer, cells | 10 to 22 | 15 |
| `seed` | integer or null | 0 or more | null (random maze) |

Why these limits:

- 14 x 10 is the smallest maze in which the generator can draw its "42"
  pattern.
- 39 x 22 cells of 32 pixels, plus the HUD, fit in a 1280 x 800 screen.
- Integers are strict: `true`, `"3"` or `3.0` are refused instead of being
  converted, so that a typo is reported rather than silently accepted.
- An invalid field of a level only replaces that field. A `levels` value
  that is not a list, or has fewer than 10 levels, is replaced by the 10
  default levels.

The validation uses pydantic models (`pacman/config.py`). A wrap validator
catches the validation errors, removes each invalid field and validates
again, so that the field takes its default value.

## Highscore

The top 10 is a JSON file, `highscores.json` by default (key
`highscore_filename`), written next to where the game is launched:

```json
[
  {"name": "Alice", "score": 1230},
  {"name": "Bob", "score": 870}
]
```

- It is loaded when the game starts and saved after a player enters their
  name at the end of a game, won or lost.
- A missing file gives an empty table. An unreadable or corrupted file gives
  an empty table with a warning. Invalid entries (bad name, negative score)
  are skipped one by one, so that a hand-edited file keeps its valid scores.
- A name has 1 to 10 letters, digits or spaces. A score is a non-negative
  integer. The same pydantic model, `HighscoreEntry`, checks the entries
  typed by the player and those read from the file.

Why a JSON file: it is human-readable, which helps during reviews, it needs
no extra dependency, and 10 entries do not need a database.

## Maze Generation

TODO(A): how the assigned A-Maze-ing package is wrapped (`pacman/maze.py`).

## Implementation

TODO(A): technical summary of the game logic (movement, ghost AI, levels).

The interface side:

- `App` (`pacman/ui/app.py`) owns the window and a state machine of
  screens: main menu, highscores, instructions, game, pause, game over,
  victory and name input. Each frame it reads the events, updates the game,
  resizes the window to the maze while playing, then draws.
- `renderer.py` draws a `GameState`: walls from the wall bits of each cell,
  pacgums, sprites centred on their cell, and the HUD (score, lives, level,
  remaining time).
- `sprites.py` cuts the sprite sheets once at startup. Pac-Man's four
  directions come pre-drawn in `pacman_turns.png`, because MLX, which the
  graphical library must match, cannot rotate images.

## General Software Architecture

```
pac-man.py               entry point: arguments, config, App
pacman/
  config.py              Config, LevelConfig: validated configuration
  maze.py                Maze, generate_maze: adapter of the maze package
  entities.py            Player, Ghost, Direction
  game.py                Game, GameState, GameEvent: game logic, no pygame
  cheats.py              Cheats: cheat mode
  highscore.py           HighscoreTable, HighscoreEntry: top 10
  ui/app.py              App, Screen: window, main loop, screens
  ui/renderer.py         drawing of a GameState and of text
  ui/sprites.py          Sprites: images cut from the sprite sheets
```

- `pac-man.py` loads a `Config` and gives it to `App`.
- `App` creates a `Game` and a `HighscoreTable`. It sends the player's
  directions to `Game` and switches screens on the `GameEvent`s that
  `Game.update` returns.
- `Game` builds each level with `generate_maze` and keeps everything the
  screen shows in a `GameState`: maze, player, ghosts, pacgums, score,
  lives, level, time.
- The renderer only reads `GameState`. The game logic never imports pygame,
  so it can be tested without a window.

## Project Management

We split the work in two: A for the game engine (maze, movement, ghosts,
levels, cheats), B for everything around it (configuration, highscores,
screens, rendering, packaging, README). Each task is developed on its own
branch and merged into `main` through a pull request reviewed by the other
member. Planning, decisions, risks and acceptance tests are in
[docs/project/](docs/project/).

## Resources

- [pygame documentation](https://www.pygame.org/docs/)
- [pydantic documentation](https://docs.pydantic.dev/)
- [PyInstaller manual](https://pyinstaller.org/en/stable/)
- [itch.io app manifest](https://itch.io/docs/itch/integrating/manifest.html)
- [Python json module](https://docs.python.org/3/library/json.html)

### Use of AI

TODO(A, B): check and complete this list before the defense.

Claude (Anthropic) was used for:

- splitting the subject into tasks for two people;
- a beginner's guide to pygame, written from outputs of the installed
  version;
- reviews of our code, and explanations of not known notions and some errors;

Every generated part was read, tested and discussed before being kept.
