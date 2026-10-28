# Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Graphics library does not package with PyInstaller | No itch.io build | Test a packaged "hello window" in week 0 |
| The '42' pattern blocks the maze centre | Player spawns in a wall | Spawn on the nearest open cell |
| Generator fails or prints warnings | Crash or noisy output | Wrap it in `MazeError`, enforce minimum size |
| Config changed during the defense | Crash | Clamp every value, fuzz tests with broken configs |
| Integration between A and B late | Last-minute bugs | Shared contracts (`GameState`, `GameEvent`) frozen in week 0 |
