# Acceptance tests

Run before the defense, on macOS with Python 3.13. "Auto" means the case is
also covered by a pytest test (`make test`, 64 tests).

## Launch and configuration (section 5 of the subject)

| # | Feature | Steps | Expected | Result | Bug found / fix |
|---|---|---|---|---|---|
| 1 | Usage | `./pacman` with no argument | Usage message, no traceback | OK | - |
| 2 | Missing file | `pac-man.py missing.json` | Clear error, no traceback | OK (auto) | - |
| 3 | Directory instead of file | `pac-man.py docs` | Clear error, no traceback | OK (auto) | `IsADirectoryError` was not caught: catch `OSError` |
| 4 | Invalid JSON | Remove a comma | Clear error with the line | OK (auto) | - |
| 5 | Root not an object | File containing `[1, 2]` | Clear error | OK (auto) | Message was "1 validation error for Config": explicit check added |
| 6 | Comments | Lines starting with `#` | Ignored | OK (auto) | - |
| 7 | Unknown key | `"foo": 1` | Ignored | OK (auto) | - |
| 8 | Out of range | `"lives": -5` | Default 3, message on stderr, game starts | OK (auto) | Game stopped on any invalid value: per-field fallback added |
| 9 | Wrong type | `"lives": true`, `"3"`, `3.5`, `null` | Default 3, message | OK (auto) | `true` became 1 silently: strict integers |
| 10 | Level too small | Level of 3 x 2 | Width and height fall back to 21 x 15 | OK (auto) | Was accepted: bounds 14 x 10 to 39 x 22 |
| 11 | Too few levels | 3 levels | The 10 default levels, message | OK (auto) | Was accepted: minimum 10 levels |

## Game (section 6)

| # | Feature | Steps | Expected | Result | Bug found / fix |
|---|---|---|---|---|---|
| 12 | Level structure | Start a game | Maze from the package, seed 42 on level 1, player near the centre, super-pacgums in the 4 corners, a ghost near each corner | OK | Two super-pacgums were next to the corners: placed before the ghosts |
| 13 | "42" pattern | Look at the centre | Visible as solid blocks | OK | Only outlined: closed cells now filled |
| 14 | Super-pacgums | Look at the corners | Clearly bigger than pacgums | OK | Same look as pacgums: pulsing discs |
| 15 | Pause | P during a game, then Resume | Same game, timer stopped | OK (auto) | - |
| 16 | Lose | `lives: 1`, do not move | Game over screen | OK (4.5 s of game time) | - |
| 17 | Win | Skip the 10 levels | Victory screen after level 10 | OK (auto) | - |
| 18 | Score kept | Skip a level | Score and lives kept | OK (auto) | - |
| 19 | Cheat mode | I, G, B, T, L, N while playing | Each cheat works, active ones listed in the footer | OK (auto) | Cheats existed in `Game` but no key called them |
| 20 | Generator failure | Generator raising an error | Message on the main menu, no crash | OK (auto, simulated) | Used to stop the program |

## Highscores (section 5.5)

| # | Feature | Steps | Expected | Result | Bug found / fix |
|---|---|---|---|---|---|
| 21 | Name input | Type `Alice!?123456789` | `Alice12345`: only letters, digits, spaces, 10 max | OK (auto) | - |
| 22 | Save and reload | Win, enter a name | Saved, shown in View Highscores | OK | - |
| 23 | Top 10 | Add 12 scores | 10 kept, best first | OK (auto) | - |
| 24 | Missing file | No `highscores.json` | Empty table, no message | OK (auto) | - |
| 25 | Corrupted file | `{[` | Empty table, warning | OK (auto) | - |
| 26 | Not a list | File containing `42` | Empty table, warning | OK (auto) | `TypeError` at startup: type check added |
| 27 | Invalid entries | Name of 30 letters, negative score | Skipped one by one, warning | OK (auto) | Were shown as they were |

## Packaging and quality (sections 3 and 7)

| # | Feature | Steps | Expected | Result | Bug found / fix |
|---|---|---|---|---|---|
| 28 | Lint | `make lint` | flake8 and mypy clean | OK | Line lengths, missing newline |
| 29 | Tests | `make test` | All pass | OK, 64 tests | `Player` gained `spawn`: UI test updated |
| 30 | Build | `make package` | `dist/pacman/` with game, config, instructions | OK on macOS | Crash on Python 3.10.0; `*.spec` was git-ignored |
| 31 | Packaged game | Run `dist/pacman/pacman config.json` | Menu opens, sprites load | OK | - |
| 32 | itch.io | Open <https://uglyratslayer.itch.io/pacman> (password `cabazillthattal`), install from the itch.io app, Launch; then download the archive, extract it, run `./pacman config.json` | Game starts with config.json, highscores saved next to the executable | **To do** | - |
| 33 | Real play | Full game with the keyboard | Smooth, fair difficulty | **To do** | Ghosts slowed to 65% of the player's speed; movement drawn sliding between cells instead of jumping; immediate U-turns and no delay from a standstill; 24-pixel sprites |
