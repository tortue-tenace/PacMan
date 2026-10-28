"""Cheat mode for peer review. Owner: A (task A7)."""

from dataclasses import dataclass


@dataclass
class Cheats:
    """Active cheats, toggled with dedicated keys during the game."""

    invincible: bool = False
    ghosts_frozen: bool = False
    fast_player: bool = False
    # TODO(A7): level skip and extra lives are one-shot actions on Game.
