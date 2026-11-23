"""Game logic, independent from any graphical library.

The UI reads `GameState` to draw and receives `GameEvent`s to switch
screens. Owner: A (tasks A2, A5, A6).
"""

from dataclasses import dataclass, field
from enum import Enum, auto

from pacman.config import Config
from pacman.entities import Direction, Ghost, GhostMode, Player,  PLAYER_SPEED, step_player
from pacman.maze import Cell, Maze, generate_maze


class GameEvent(Enum):
    """Events sent by the game to the UI."""

    LEVEL_WON = auto()
    LIFE_LOST = auto()
    GAME_OVER = auto()
    VICTORY = auto()


@dataclass
class GameState:
    """Everything the UI needs to draw a frame and the HUD."""
    maze: Maze
    player: Player
    ghosts: list[Ghost]
    pacgums: set[Cell] = field(default_factory=set)
    super_pacgums: set[Cell] = field(default_factory=set)
    total_pacgums: int = 0
    score: int = 0
    lives: int = 3
    level: int = 1
    time_left: float = 0.0
    paused: bool = False
    total_pacgums: int = 0

def place_entities(
        maze: Maze,
) -> tuple[Player, list[Ghost], set[Cell], set[Cell]]:
    """Return the player, ghosts, pacgums and super-pacgums of a level"""
    start = maze.center()
    corners = maze.corners()
    player = Player(position=start, spawn=start)
    ghosts = [Ghost(position=c, home=c) for c in corners]
    super_pacgums = set(corners)
    pacgums = set(maze.open_cells()) - {start} - super_pacgums
    return player, ghosts, pacgums, super_pacgums

class Game:
    """Runs levels, movement, collisions, scoring and progression."""

    def __init__(self, config: Config) -> None:
        """Create a new game from a validated configuration."""
        self.config = config
        maze = generate_maze(config.levels[0])
        player, ghosts, pacgums, super_gums = place_entities(maze)
        self.state: GameState | None = GameState(
            maze=maze,
            player=player,
            ghosts=ghosts,
            pacgums=pacgums,
            super_pacgums=super_gums,
            total_pacgums=len(pacgums) + len(super_gums),
            lives=config.lives,
            level=1,
            time_left=float(config.level_max_time),
        )
        # TODO(A2, A6): build level 1 and its GameState.

    def set_direction(self, direction: Direction) -> None:
        """Queue the player's next direction from keyboard input."""
        if self.state is not None:
            self.state.player.next_direction = direction

    def update(self, dt: float) -> list[GameEvent]:
        """Advance the game by `dt` seconds and return what happened."""
        if self.state is None or self.state.paused:
            return []
        events: list[GameEvent] = []
        step_player(self.state.player, self.state.maze, dt, PLAYER_SPEED)
        self._eat()
        for ghost in self.state.ghosts:
            if (
                ghost.position == self.state.player.position
                and ghost.mode == GhostMode.CHASE
            ):
                events.append(self._lost_life())
                break
        return events

    def _eat(self) -> None:
        """Eat pacgums and super-pacgums, update score and ghost modes."""
        assert self.state is not None
        state = self.state
        player_cell = state.player.position
        if player_cell in state.pacgums:
            state.pacgums.remove(player_cell)
            state.score += self.config.points_per_pacgum
        elif player_cell in state.super_pacgums:
            state.super_pacgums.remove(player_cell)
            state.score += self.config.points_per_super_pacgum
            for ghost in state.ghosts:
                 if ghost.mode != GhostMode.EATEN:
                    ghost.mode = GhostMode.FRIGHTENED
                    ghost.timer = float(self.config.frightened_duration)
        


    def _lost_life(self) -> GameEvent:
        """Remove a life, reset positions, and return the matching event."""
        assert self.state is not None
        state = self.state
        self.state.lives -= 1
        player = state.player
        player.position = player.spawn
        player.direction = None
        player.next_direction = None
        player.move_timer = 0.0
        for ghost in state.ghosts:
            ghost.position = ghost.home
            ghost.mode = GhostMode.CHASE
        if state.lives <= 0:
            return GameEvent.GAME_OVER
        return GameEvent.LIFE_LOST