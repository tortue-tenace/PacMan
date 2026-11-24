# Team organisation

## Who did what

**A - game engine (cabazill)**
- A1 Maze adapter around the assigned package (`pacman/maze.py`)
- A2 Placement of pacgums, super-pacgums, ghosts, player
- A3 Player movement, lives, respawn
- A4 Ghost AI: chase, flee, respawn
- A5 Collisions and scoring
- A6 Levels, timer, win/lose
- A7 Cheat mode (logic in `Game`)
- A8 Unit tests of the game logic

**B - interface, data, delivery (thattal)**
- B1 Config parser (`pacman/config.py`)
- B2 Highscores (`pacman/highscore.py`)
- B3 Screen state machine (`pacman/ui/app.py`), including the cheat keys
- B4 Menus, pause, name input
- B5 Maze, sprites and HUD rendering (`pacman/ui/renderer.py`)
- B6 Packaging and itch.io page
- B7 README
- B8 Tests of config, highscores and UI

**Both**: cross code review, project management documents.

## How we worked

- Each task on its own branch, merged into `main` through a pull request
  reviewed by the other member (11 pull requests).
- The shared contracts (`Config`, `Maze`, `GameState`, `GameEvent`) were
  written first, in the skeleton, so that B could build the screens before
  the engine existed.
- Decisions were taken together when they touched both sides, and written
  below.

## Decisions

| Date | Decision | Why |
|---|---|---|
| 2026-10 | pygame as graphics library | Simple, well documented; we only use functions that have an MLX equivalent (window, events, images, text) |
| 2026-11 | pydantic for the config and highscores | Declarative types and bounds; a wrap validator gives per-field fallback to defaults |
| 2026-11 | Strict integers in the config | `true` or `"3"` are typos to report, not values to convert |
| 2026-11 | Maze size 14x10 to 39x22 | Smallest size for the generator's '42' pattern; largest that fits 1280x800 |
| 2026-11 | Pre-rotated Pac-Man sprites, no transparent pause veil | MLX has no rotation nor alpha blending |
| 2026-11 | PyInstaller one-folder build, config.json next to the executable | The player can edit the config; itch.io passes it with .itch.toml |
| 2026-11 | itch.io page restricted by a password, written in the README | The subject asks for an unlisted or private build; reviewers find the password with the code |
| 2026-11 | Super-pacgums on the exact corners, ghosts on the nearest free cell | The subject puts both in the corners; they cannot share a cell |
| 2026-11 | Cheat keys I, G, B, T, L, N | Letters work on QWERTY and AZERTY, unlike digits; no `fn` needed on a Mac, unlike F-keys |
| 2026-11 | Ghosts at 65% of the player's speed (40% when edible) | 90%, then 75%, still made the game too hard |
| 2026-11 | Sprites of 24 pixels in 32-pixel cells | 32-pixel sprites touched the walls, so Pac-Man seemed to bump into them |
| 2026-11 | Immediate U-turns, no delay when starting from a standstill | Players found the arrows slow to respond |
| 2026-11 | Entities drawn sliding between cells | The logic moves one cell at a time; drawing jumps of 32 pixels looked choppy |
| 2026-11 | Replace the arcade sprites by a pixel art pack, scaled and recoloured offline | The arcade sprites were extracted from Bandai Namco's game; MLX cannot scale or recolour at run time |

## Issues and conflicts

| Date | Issue | Resolution |
|---|---|---|
| 2026-11-04 | `git push` refused: "Permission denied (publickey)" | The SSH key was not registered on GitHub; added it |
| 2026-11-12 | One invalid config value stopped the whole game, against section 5.3 | Rewrote the validation with a per-field fallback and tests |
| 2026-11-18 | PyInstaller crashes on Python 3.10.0 (`IndexError` in `dis`) | Use Python 3.10.1 or later (3.13) for the venv |
| 2026-11-18 | The spec file was ignored by Git (`*.spec` in the template `.gitignore`) and was lost when an old spec was deleted | Removed the rule, recreated and committed the spec |
| 2026-11-24 | `Player` gained a required `spawn` argument (A), breaking a UI test (B) | Test updated; we now run `make test` before each pull request |
| 2026-11-24 | Cheats implemented in `Game` (A) but no key bound in the UI (B) | Keys added in `App`, listed in the instructions screen and file |
