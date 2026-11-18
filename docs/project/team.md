# Team organisation

## Task split

**A - game engine**
- A1 Maze adapter around the assigned package (`pacman/maze.py`)
- A2 Placement of pacgums, super-pacgums, ghosts, player
- A3 Player movement, lives, respawn
- A4 Ghost AI: chase, flee, respawn
- A5 Collisions and scoring
- A6 Levels, timer, win/lose
- A7 Cheat mode
- A8 Unit tests of the game logic

**B - interface, data, delivery**
- B1 Config parser (`pacman/config.py`) x
- B2 Highscores (`pacman/highscore.py`) x
- B3 Screen state machine (`pacman/ui/app.py`)
- B4 Menus, pause, name input
- B5 Maze, sprites and HUD rendering (`pacman/ui/renderer.py`)
- B6 Packaging and itch.io page
- B7 README
- B8 Tests of config and highscores

**Both**: cross code review, project management documents.

## Decisions

| Date | Decision | Why |
|---|---|---|
| 2026-11 | pydantic for the config and highscores | Declarative types and bounds; a wrap validator gives per-field fallback to defaults |
| 2026-11 | Strict integers in the config | `true` or `"3"` are typos to report, not values to convert |
| 2026-11 | Maze size 14x10 to 39x22 | Smallest size for the generator's '42' pattern; largest that fits 1280x800 |
| 2026-11 | Pre-rotated Pac-Man sprites, no transparent pause veil | MLX has no rotation nor alpha blending |
| 2026-11 | PyInstaller one-folder build, config.json next to the executable | The player can edit the config; itch.io passes it with .itch.toml |

## Issues and conflicts

| Date | Issue | Resolution |
|---|---|---|
| 2026-11 | PyInstaller crashes on Python 3.10.0 (`IndexError` in `dis`) | Use Python 3.10.1 or later (3.13) for the venv |
