# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec of the game: build it with `make package`.
#
# The result is the folder dist/pacman/, to zip and upload to itch.io:
#
#     dist/pacman/
#         pacman(.exe)        the game, run as `pacman config.json`
#         config.json         editable configuration
#         INSTRUCTIONS.txt    controls, options and configuration
#         .itch.toml          tells the itch.io app to pass config.json
#         _internal/          Python, libraries and assets/
#
# PyInstaller does not cross-compile: build on each target system.

import os
import shutil

a = Analysis(
    ["pac-man.py"],
    datas=[("assets", "assets")],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="pacman",
    console=True,
)
coll = COLLECT(exe, a.binaries, a.datas, name="pacman")

# Files the player must see and edit stay next to the executable,
# not inside _internal/.
game_dir = os.path.join(DISTPATH, "pacman")
for source in ("config.json", "packaging/INSTRUCTIONS.txt",
               "packaging/.itch.toml"):
    shutil.copy(os.path.join(SPECPATH, source), game_dir)
