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

## Issues and conflicts

| Date | Issue | Resolution |
|---|---|---|
