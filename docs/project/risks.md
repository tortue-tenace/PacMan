# Risks

| Risk | Impact | Mitigation | Status |
|---|---|---|---|
| Graphics library does not package with PyInstaller | No itch.io build | Test a packaged build early | Happened with Python 3.10.0; solved with Python 3.13 |
| The '42' pattern blocks the maze centre | Player spawns in a wall | Spawn on the nearest open cell | Handled (`nearest_open_cell`) |
| Generator fails or prints warnings | Crash or noisy output | Wrap it in `MazeError`, enforce minimum size | Handled: message on the menu; minimum 14 x 10 |
| Config changed during the defense | Crash | Per-field defaults, tests with broken configs | Handled (22 config tests) |
| Integration between A and B late | Last-minute bugs | Shared contracts frozen in the skeleton | Partly happened: cheat keys and `spawn`; fixed on 24 Nov |
| A library function without MLX equivalent | Project refused | List the pygame functions used; avoid rotation and alpha | Rotation and alpha removed; `pygame.draw` to confirm with the staff |
| Packaged game cannot write the highscores | Scores lost | Write next to the game; `save` never crashes | To check from the itch.io app |
| Sprites ripped from the original arcade game (Bandai Namco) | Copyrighted assets in a public build | Replace them with a pixel art pack | Done: arcade sprites removed; the new pack (Pixelaholic) is free for any use, credited in the README |
