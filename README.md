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
PyInstaller and published on itch.io
(<https://uglyratslayer.itch.io/pacman>, see
[Play from itch.io](#play-from-itchio)).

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

Cheat mode, for reviewers, while playing:

| Key | Effect |
|---|---|
| `I` | invincible (on / off) |
| `G` | freeze the ghosts (on / off) |
| `B` | double speed (on / off) |
| `T` | freeze the level timer (on / off) |
| `L` | one extra life |
| `N` | finish the current level now |

The active cheats are listed at the bottom of the game screen. Letters were
chosen rather than digits or function keys: digits need Shift on an AZERTY
keyboard, and function keys need `fn` on a Mac.

The packaged game (`make package`, then `dist/pacman/`) contains
`INSTRUCTIONS.txt` with the controls, the cheats and the configuration keys.

### Play from itch.io

The game is published as a free, restricted build:

- Page: <https://uglyratslayer.itch.io/pacman>
- Password: `cabazillthattal`

With the [itch.io app](https://itch.io/app), open the page, install the
game and press "Launch": the app reads `.itch.toml` and starts the game
with its `config.json`. Without the app, download the archive, extract it
and run, inside the extracted folder:

```console
./pacman config.json          # macOS, Linux
pacman.exe config.json        # Windows
```

`config.json` and `highscores.json` stay next to the executable, so the
configuration can be edited and the scores are kept between games.

### Rebuild and upload the package

PyInstaller does not cross-compile: each archive is built on the system it
targets.

```console
make package                              # dist/pacman/
cd dist/pacman && zip -r ../../pacman-linux.zip . && cd ../..
```

The content of `dist/pacman/` is zipped, not the folder itself, so that
`.itch.toml` sits at the root of the archive; `.` rather than `*` keeps this
hidden file. On the itch.io dashboard, the archive is uploaded under
"Uploads" with its platform ticked, so that the app offers "Launch".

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

We use the assigned `mazegenerator` 2.1.0 package as-is (the wheel is at
the root of the repository and installed by `make install`). Everything the
game needs on top of it lives in `pacman/maze.py`:

- `generate_maze(level)` calls `MazeGenerator(size=(width, height),
  perfect=False, seed=seed)` and copies its grid. `perfect=False` gives
  loops, so the player is never trapped in a dead end.
- The first level uses the seed from the configuration (42 by default). The
  other levels have no seed, so we draw a random one: the generator treats
  seed 0 as "random", but we prefer to know the seed we used.
- Each cell is an integer whose 4 low bits are its walls: 1 north, 2 east,
  4 south, 8 west. A cell with all four walls (15) belongs to the "42"
  pattern drawn by the generator at the centre of the maze.
- The grid is copied into our own `Maze` class, so that the rest of the game
  never depends on the package's interface. `Maze` adds what the game needs:
  `neighbors`, `open_cells`, `distances_from` (breadth-first search),
  `nearest_open_cell`, `corners` and `center`.
- `Maze.validate()` checks every generated maze: size, wall bits, closed
  outer border, walls consistent between neighbours, and every open cell
  reachable from the others.
- Any exception of the package, or a maze that fails validation, becomes a
  `MazeError`. The interface then stays on the main menu, or stops the game
  and goes back to it, with the error message. It never crashes.
- The configuration refuses mazes smaller than 14 x 10, the smallest size in
  which the generator can draw its "42" pattern.

Placement on each level (`place_entities` in `pacman/game.py`): the player
starts on the open cell nearest to the centre, because the centre itself is
usually part of the "42" pattern. The four super-pacgums take the four
corners. Each ghost starts on the free cell nearest to its corner. Every
other open cell holds a pacgum.

## Implementation

The game logic (`pacman/game.py`, `pacman/entities.py`) never imports
pygame: it works on cells and seconds, and can be tested without a window.

- **Movement.** The player and the ghosts move one cell at a time. Each has
  a timer fed with the elapsed time `dt`; it moves one cell every
  `1 / speed` seconds, so the speed does not depend on the frame rate. The
  player moves 5 cells per second. A direction pressed in advance is kept and
  taken at the first cell where it is possible. A U-turn is taken at once,
  in the middle of a step, and a player standing still moves on the very
  next frame after a key press.
- **Smooth drawing.** The logic moves whole cells, but each entity also
  remembers the cell its current step started from and how far the step
  has gone (`drawn_from`, `progress`). The renderer draws it between the two
  cells, so it slides 2 to 3 pixels per frame instead of jumping 32 pixels.
- **Ghost AI.** On each move, a ghost computes the distance from every cell
  to the player (breadth-first search) and takes the neighbour cell closest
  to the player; when edible, it takes the farthest one. It avoids turning
  back when it has another choice. Ghosts move at 65% of the player's speed
  when chasing and 40% when edible.
- **Eaten ghosts** go back to their corner at twice the player's speed, wait
  `ghost_respawn_delay` seconds, then chase again.
- **Collisions** are detected when the player and a ghost are on the same
  cell, and also when they swap cells during the same frame, so that they
  cannot pass through each other.
- **Lives.** A ghost touching the player costs a life: everyone goes back to
  their starting cell and the player is invincible for 1.5 seconds. At 0
  lives the game is over.
- **Time.** Each level lasts `level_max_time` seconds. When the time runs
  out, the player loses a life and the level restarts. The timer only moves
  while the game is playing, so it stops during the pause.
- **Levels.** A level is won when every pacgum and super-pacgum is eaten.
  The next level keeps the score and the lives. Winning the last level wins
  the game.
- **Cheats** are flags of `Game.cheats` (invincible, frozen ghosts, double
  speed, frozen timer) and two actions, `add_life` and `skip_level`.

The interface side:

- `App` (`pacman/ui/app.py`) owns the window and a state machine of
  screens: main menu, highscores, instructions, game, pause, game over,
  victory and name input. Each frame it reads the events, updates the game,
  resizes the window to the maze while playing, then draws.
- `renderer.py` draws a `GameState`: walls from the wall bits of each cell,
  the cells of the "42" pattern as solid blocks, pacgums, pulsing
  super-pacgums, sprites centred on their cell, and the HUD (score, lives,
  level, remaining time, active cheats).
- `sprites.py` loads the images once at startup. They are already
  24 x 24 pixels, smaller than the 32-pixel cells so that they do not
  touch the walls, and already turned in the four directions, because MLX,
  which the graphical library must match, can neither scale nor rotate
  images. `tools/prepare_sprites.py` builds them once, offline, from the
  16 x 16 pixel art pack: it enlarges them without smoothing and makes the
  flashing ghost from the frightened one.

## General Software Architecture

```
pac-man.py               entry point: arguments, config, App
pacman/
  config.py              Config, LevelConfig: validated configuration
  maze.py                Maze, generate_maze: adapter of the maze package
  entities.py            Player, Ghost, Direction
  game.py                Game, GameState, GameEvent, Cheats: game logic,
                         no pygame
  highscore.py           HighscoreTable, HighscoreEntry: top 10
  ui/app.py              App, Screen: window, main loop, screens
  ui/renderer.py         drawing of a GameState and of text
  ui/sprites.py          Sprites: images loaded from assets/sprites/
tools/prepare_sprites.py builds assets/sprites/ from the pixel art pack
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
- Sprites (`assets/sprites/`): "Pacman Game Art" by Pixelaholic,
  <https://pixelaholic.itch.io/pac-man-game-art>. The author's terms: "All
  of these assets are free, for non-commercial and commercial. No
  attribution is required, although it is appreciated." The pack was
  enlarged to 24 x 24 and the flashing ghost was derived from the frightened
  one by `tools/prepare_sprites.py`. The Pac-Man characters themselves
  belong to Bandai Namco Entertainment; this is a free school project.

### Use of AI

Claude (Anthropic) was used for:

- splitting the subject into tasks for two people, and the first skeleton of
  the repository (Makefile, module layout, empty documents);
- a beginner's guide to pygame, written from outputs of the installed
  version;
- explanations of notions we did not know (pydantic validators and strict
  mode, PyInstaller, SSH keys) and of some errors;
- reviews of our code against the subject, and fixes we asked for: the
  configuration validation, the PyInstaller spec, flake8 and test fixes,
  the cheat keys, the drawing of the "42" pattern and of the super-pacgums,
  and drafts of parts of this README and of the project documents.

Every generated part was read, tested and discussed before being kept.
