"""Game logic independent from any graphical library.

The UI reads ``GameState`` and receives ``GameEvent`` values to change
screens. This module owns placement, collisions, scoring and progression.
"""

from dataclasses import dataclass, field
from enum import Enum, auto

from pacman.config import Config
from pacman.entities import (
    GHOST_SPEED_CHASE,
    GHOST_SPEED_EATEN,
    GHOST_SPEED_FRIGHTENED,
    PLAYER_SPEED,
    Direction,
    Ghost,
    GhostMode,
    Player,
    step_ghost,
    step_player,
)
from pacman.maze import Cell, Maze, MazeError, generate_maze


RESPAWN_INVINCIBILITY = 1.5


class GameEvent(Enum):
    """Events sent by the game engine to the UI."""

    LEVEL_WON = auto()
    LIFE_LOST = auto()
    GAME_OVER = auto()
    VICTORY = auto()


class GameStatus(Enum):
    """Current high-level state of the game."""

    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()
    VICTORY = auto()


@dataclass
class Cheats:
    """Independently activable evaluation helpers."""

    invincible: bool = False
    freeze_ghosts: bool = False
    speed_boost: bool = False
    freeze_timer: bool = False

    def toggle(self, name: str) -> bool:
        """Toggle a boolean cheat and return its new value."""
        if name not in {
            "invincible",
            "freeze_ghosts",
            "speed_boost",
            "freeze_timer",
        }:
            raise ValueError(f"unknown cheat: {name}")
        value = not bool(getattr(self, name))
        setattr(self, name, value)
        return value


@dataclass
class GameState:
    """Everything the UI needs to render a frame and the HUD."""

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
    status: GameStatus = GameStatus.PLAYING
    cheated: bool = False

    @property
    def paused(self) -> bool:
        """Keep a simple compatibility flag for the UI."""
        return self.status == GameStatus.PAUSED


def place_entities(
    maze: Maze,
) -> tuple[Player, list[Ghost], set[Cell], set[Cell]]:
    """Place all level entities without overlapping their starting cells."""
    open_cells = maze.open_cells()
    if len(open_cells) < 9:
        raise MazeError("maze needs at least 9 open cells for all entities")

    occupied: set[Cell] = set()
    player_cell = maze.center(occupied)
    occupied.add(player_cell)

    # Super-pacgums take the exact corners; each ghost starts on the
    # nearest free cell, so that both sit in their corner.
    super_cells: list[Cell] = []
    for corner in maze.corner_targets():
        cell = maze.nearest_open_cell(corner, occupied)
        super_cells.append(cell)
        occupied.add(cell)

    ghost_cells = maze.corners(occupied)
    occupied.update(ghost_cells)

    player = Player(position=player_cell, spawn=player_cell)
    ghosts = [Ghost(position=cell, home=cell) for cell in ghost_cells]
    super_pacgums = set(super_cells)
    pacgums = set(open_cells) - occupied
    return player, ghosts, pacgums, super_pacgums


class Game:
    """Run levels, movement, collisions, scoring and progression."""

    def __init__(self, config: Config) -> None:
        """Create a new game from a validated configuration."""
        if not config.levels:
            raise ValueError("the game needs at least one level")
        self.config = config
        self.cheats = Cheats()
        self.state: GameState | None = None
        self._load_level(0, score=0, lives=config.lives)

    def _load_level(self, index: int, score: int, lives: int) -> None:
        """Create one level while preserving score and remaining lives."""
        maze = generate_maze(self.config.levels[index])
        player, ghosts, pacgums, super_pacgums = place_entities(maze)
        self.state = GameState(
            maze=maze,
            player=player,
            ghosts=ghosts,
            pacgums=pacgums,
            super_pacgums=super_pacgums,
            total_pacgums=len(pacgums) + len(super_pacgums),
            score=score,
            lives=lives,
            level=index + 1,
            time_left=float(self.config.level_max_time),
        )

    def set_direction(self, direction: Direction) -> None:
        """Queue the player's next direction."""
        if self.state is not None:
            self.state.player.next_direction = direction

    def pause(self) -> None:
        """Pause a running game."""
        if self.state is not None and self.state.status == GameStatus.PLAYING:
            self.state.status = GameStatus.PAUSED

    def resume(self) -> None:
        """Resume a paused game."""
        if self.state is not None and self.state.status == GameStatus.PAUSED:
            self.state.status = GameStatus.PLAYING

    def toggle_pause(self) -> None:
        """Toggle between playing and paused states."""
        if self.state is None:
            return
        if self.state.status == GameStatus.PAUSED:
            self.resume()
        elif self.state.status == GameStatus.PLAYING:
            self.pause()

    def toggle_cheat(self, name: str) -> bool:
        """Toggle a cheat and mark the current game as cheated."""
        value = self.cheats.toggle(name)
        if self.state is not None:
            self.state.cheated = True
        return value

    def add_life(self, amount: int = 1) -> None:
        """Add lives as an evaluation cheat."""
        if self.state is None or amount <= 0:
            return
        self.state.lives += amount
        self.state.cheated = True

    def skip_level(self) -> list[GameEvent]:
        """Complete the current level immediately as a cheat."""
        if self.state is None:
            return []
        self.state.cheated = True
        return self._complete_level()

    def update(self, dt: float) -> list[GameEvent]:
        """Advance the game by ``dt`` seconds and return emitted events."""
        state = self.state
        if (
            state is None
            or dt <= 0
            or state.status != GameStatus.PLAYING
        ):
            return []

        events: list[GameEvent] = []
        self._update_timers(dt)
        if not self.cheats.freeze_timer:
            state.time_left = max(0.0, state.time_left - dt)
            if state.time_left == 0.0:
                return [self._lost_life(restart_level=True)]

        player_old = state.player.position
        player_speed = PLAYER_SPEED * (2.0 if self.cheats.speed_boost else 1.0)
        visited = step_player(state.player, state.maze, dt, player_speed)

        if not visited:
            self._eat_at(state.player.position)
            collision = self._collision_at_player()
            if collision is not None:
                return [collision]
        else:
            previous = player_old
            for cell in visited:
                self._eat_at(cell)
                collision = self._collision_at_player(
                    player_edge=(previous, cell),
                )
                if collision is not None:
                    return [collision]
                previous = cell

        if self._level_is_complete():
            return self._complete_level()

        if not self.cheats.freeze_ghosts:
            for ghost in state.ghosts:
                event = self._move_ghost(ghost, dt)
                if event is not None:
                    events.append(event)
                    break

        if self._level_is_complete():
            return self._complete_level()
        return events

    def _update_timers(self, dt: float) -> None:
        """Advance player invincibility and ghost state timers."""
        assert self.state is not None
        player = self.state.player
        player.invincible_timer = max(0.0, player.invincible_timer - dt)

        for ghost in self.state.ghosts:
            if ghost.mode == GhostMode.FRIGHTENED:
                ghost.timer = max(0.0, ghost.timer - dt)
                if ghost.timer == 0.0:
                    ghost.mode = GhostMode.CHASE
            elif ghost.mode == GhostMode.RESPAWNING:
                ghost.timer = max(0.0, ghost.timer - dt)
                if ghost.timer == 0.0:
                    ghost.mode = GhostMode.CHASE
                    ghost.previous = None

    def _move_ghost(self, ghost: Ghost, dt: float) -> GameEvent | None:
        """Move one ghost and resolve collisions caused by that movement."""
        assert self.state is not None
        state = self.state

        if ghost.mode == GhostMode.RESPAWNING:
            return None

        if ghost.mode == GhostMode.EATEN:
            distances = state.maze.distances_from(ghost.home)
            speed = GHOST_SPEED_EATEN
        else:
            distances = state.maze.distances_from(state.player.position)
            speed = (
                GHOST_SPEED_FRIGHTENED
                if ghost.mode == GhostMode.FRIGHTENED
                else GHOST_SPEED_CHASE
            )

        player_position = state.player.position
        traversed = step_ghost(ghost, state.maze, dt, speed, distances)

        if ghost.mode == GhostMode.EATEN and ghost.position == ghost.home:
            ghost.mode = GhostMode.RESPAWNING
            ghost.timer = float(self.config.ghost_respawn_delay)
            ghost.previous = None
            ghost.move_timer = 0.0
            return None

        for old_position, new_position in traversed:
            same_cell = new_position == player_position
            crossed = (
                old_position == player_position
                and new_position != old_position
            )
            if same_cell or crossed:
                return self._resolve_ghost_collision(ghost)
        return None

    def _collision_at_player(
        self,
        player_edge: tuple[Cell, Cell] | None = None,
    ) -> GameEvent | None:
        """Resolve a collision at the player's position or crossed edge."""
        assert self.state is not None
        player_position = self.state.player.position
        for ghost in self.state.ghosts:
            same_cell = ghost.position == player_position
            crossed = False
            if player_edge is not None and ghost.previous is not None:
                crossed = (
                    ghost.previous == player_edge[1]
                    and ghost.position == player_edge[0]
                )
            if same_cell or crossed:
                event = self._resolve_ghost_collision(ghost)
                if event is not None:
                    return event
        return None

    def _resolve_ghost_collision(self, ghost: Ghost) -> GameEvent | None:
        """Apply the result of a player/ghost collision."""
        assert self.state is not None
        state = self.state

        if ghost.mode == GhostMode.FRIGHTENED:
            state.score += self.config.points_per_ghost
            ghost.mode = GhostMode.EATEN
            ghost.timer = 0.0
            ghost.previous = None
            return None

        if ghost.mode in {GhostMode.EATEN, GhostMode.RESPAWNING}:
            return None

        if self.cheats.invincible or state.player.invincible_timer > 0.0:
            return None
        return self._lost_life()

    def _eat_at(self, cell: Cell) -> None:
        """Eat any pacgum situated on ``cell``."""
        assert self.state is not None
        state = self.state

        if cell in state.pacgums:
            state.pacgums.remove(cell)
            state.score += self.config.points_per_pacgum
            return

        if cell in state.super_pacgums:
            state.super_pacgums.remove(cell)
            state.score += self.config.points_per_super_pacgum
            for ghost in state.ghosts:
                if ghost.mode not in {GhostMode.EATEN, GhostMode.RESPAWNING}:
                    ghost.mode = GhostMode.FRIGHTENED
                    ghost.timer = float(self.config.frightened_duration)

    def _level_is_complete(self) -> bool:
        """Return whether every pacgum has been eaten."""
        assert self.state is not None
        return not self.state.pacgums and not self.state.super_pacgums

    def _complete_level(self) -> list[GameEvent]:
        """Move to the next level or finish the game."""
        assert self.state is not None
        state = self.state
        events = [GameEvent.LEVEL_WON]
        next_index = state.level

        if next_index >= len(self.config.levels):
            state.status = GameStatus.VICTORY
            events.append(GameEvent.VICTORY)
            return events

        score, lives = state.score, state.lives
        cheated = state.cheated
        self._load_level(next_index, score=score, lives=lives)
        assert self.state is not None
        self.state.cheated = cheated
        return events

    def _reset_positions(self) -> None:
        """Reset the player and all ghosts after a lost life."""
        assert self.state is not None
        state = self.state
        player = state.player
        player.position = player.spawn
        player.direction = None
        player.next_direction = None
        player.move_timer = 0.0
        player.drawn_from = None
        player.invincible_timer = RESPAWN_INVINCIBILITY

        for ghost in state.ghosts:
            ghost.position = ghost.home
            ghost.mode = GhostMode.CHASE
            ghost.timer = 0.0
            ghost.move_timer = 0.0
            ghost.previous = None
            ghost.drawn_from = None

    def _lost_life(self, restart_level: bool = False) -> GameEvent:
        """Remove one life and reset the required game state."""
        assert self.state is not None
        state = self.state
        state.lives -= 1

        if state.lives <= 0:
            state.lives = 0
            state.status = GameStatus.GAME_OVER
            return GameEvent.GAME_OVER

        if restart_level:
            level_index = state.level - 1
            score, lives, cheated = state.score, state.lives, state.cheated
            self._load_level(level_index, score=score, lives=lives)
            assert self.state is not None
            self.state.cheated = cheated
        else:
            self._reset_positions()
        return GameEvent.LIFE_LOST
