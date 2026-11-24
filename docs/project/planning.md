# Planning

## Planned

| Week | Goal | A (cabazill) | B (thattal) |
|---|---|---|---|
| 0 | Skeleton, graphics library chosen | together | together |
| 1 | Pac-Man moves in a generated maze, config loaded | A1-A3 | B1-B2 |
| 2 | Full game playable from menu to highscore | A4-A6 | B3-B5 |
| 3 | Cheats, packaging, docs, acceptance tests | A7-A8 | B6-B8 |

## Actual progress

Taken from the Git history (dates of commits and merged pull requests).

| Dates | Planned | Done | Gap / reason |
|---|---|---|---|
| 28 Oct | Skeleton | Task split, repository skeleton, Makefile | On time |
| 29 Oct - 2 Nov | B1, B2 | First config parser, highscore load and save | On time |
| 4 - 10 Nov | B3-B5 | pygame chosen; menus, screens, renderer, sprites | On time. A had not started yet, so B drew with a fake `GameState` |
| 12 Nov | B1 | Config validation rewritten: per-field defaults, bounds | Late: the first version stopped the game on any invalid value |
| 13 - 18 Nov | A1 | Maze adapter, placement helpers, validation (PR #2) | About one week late on the plan |
| 18 - 20 Nov | B6 | PyInstaller spec, in-package instructions (PR #3) | Delayed by Python 3.10.0, which PyInstaller does not support |
| 20 - 23 Nov | A2-A7 | Entities, movement, ghost AI, levels, cheats (PR #4 to #10) | A3-A7 done in a few days to catch up |
| 24 Nov | A8 | Tests of maze, game and entities (PR #11) | - |
| 24 Nov | Review | Review against the subject: cheat keys, corners, lint, docs | Cheat keys were missing between A7 and the UI |
| 24 Nov | B6 | itch.io page created (restricted, password), Linux archive uploaded, README updated | Last item of B6; the page was planned for week 3 |
