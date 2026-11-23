"""Tests A2/A3/A4/A5/A6/A7/A8 for pacman.game."""

from unittest.mock import patch

from pacman.config import Config
from pacman.entities import GhostMode
from pacman.game import Game, GameEvent, GameStatus, place_entities
from pacman.maze import Maze, Wall


def open_5x5() -> Maze:
    walls: list[list[int]] = []
    for y in range(5):
        row: list[int] = []
        for x in range(5):
            value = 0
            if y == 0:
                value |= Wall.NORTH
            if y == 4:
                value |= Wall.SOUTH
            if x == 0:
                value |= Wall.WEST
            if x == 4:
                value |= Wall.EAST
            row.append(int(value))
        walls.append(row)
    maze = Maze(5, 5, walls)
    maze.validate()
    return maze


def make_game() -> Game:
    with patch("pacman.game.generate_maze", return_value=open_5x5()):
        return Game(Config())


def test_placement_has_four_ghosts_and_four_super_pacgums() -> None:
    player, ghosts, pacgums, super_pacgums = place_entities(open_5x5())
    assert len(ghosts) == 4
    assert len(super_pacgums) == 4
    assert player.position == (2, 2)
    assert player.position not in pacgums
    assert player.position not in super_pacgums
    assert not ({ghost.position for ghost in ghosts} & super_pacgums)


def test_every_placed_object_is_on_open_cell() -> None:
    maze = open_5x5()
    player, ghosts, pacgums, super_pacgums = place_entities(maze)
    open_cells = set(maze.open_cells())
    assert player.position in open_cells
    assert all(ghost.position in open_cells for ghost in ghosts)
    assert pacgums <= open_cells
    assert super_pacgums <= open_cells


def test_eating_pacgum_increases_score() -> None:
    game = make_game()
    state = game.state
    assert state is not None
    cell = next(iter(state.pacgums))
    before = state.score
    game._eat_at(cell)
    assert state.score == before + game.config.points_per_pacgum
    assert cell not in state.pacgums


def test_super_pacgum_frightens_ghosts() -> None:
    game = make_game()
    state = game.state
    assert state is not None
    cell = next(iter(state.super_pacgums))
    game._eat_at(cell)
    assert all(ghost.mode == GhostMode.FRIGHTENED for ghost in state.ghosts)


def test_eating_frightened_ghost_scores_and_marks_eaten() -> None:
    game = make_game()
    state = game.state
    assert state is not None
    ghost = state.ghosts[0]
    ghost.mode = GhostMode.FRIGHTENED
    before = state.score
    game._resolve_ghost_collision(ghost)
    assert state.score == before + game.config.points_per_ghost
    assert ghost.mode == GhostMode.EATEN


def test_dangerous_ghost_costs_one_life_and_respawns_player() -> None:
    game = make_game()
    state = game.state
    assert state is not None
    state.player.position = state.ghosts[0].position
    before = state.lives
    event = game._resolve_ghost_collision(state.ghosts[0])
    assert event == GameEvent.LIFE_LOST
    assert state.lives == before - 1
    assert state.player.position == state.player.spawn
    assert state.player.invincible_timer > 0


def test_pause_freezes_timer() -> None:
    game = make_game()
    state = game.state
    assert state is not None
    before = state.time_left
    game.pause()
    game.update(5.0)
    assert state.status == GameStatus.PAUSED
    assert state.time_left == before


def test_timer_expiry_costs_life_and_restarts_level() -> None:
    game = make_game()
    state = game.state
    assert state is not None
    lives = state.lives
    state.time_left = 0.1
    with patch("pacman.game.generate_maze", return_value=open_5x5()):
        events = game.update(0.2)
    assert events == [GameEvent.LIFE_LOST]
    assert game.state is not None
    assert game.state.lives == lives - 1
    assert game.state.time_left == float(game.config.level_max_time)


def test_level_completion_keeps_score_and_lives() -> None:
    game = make_game()
    state = game.state
    assert state is not None
    state.score = 123
    state.lives = 2
    state.pacgums.clear()
    state.super_pacgums.clear()
    with patch("pacman.game.generate_maze", return_value=open_5x5()):
        events = game.update(0.01)
    assert GameEvent.LEVEL_WON in events
    assert game.state is not None
    assert game.state.level == 2
    assert game.state.score == 123
    assert game.state.lives == 2


def test_final_level_emits_victory() -> None:
    game = make_game()
    state = game.state
    assert state is not None
    state.level = len(game.config.levels)
    state.pacgums.clear()
    state.super_pacgums.clear()
    events = game.update(0.01)
    assert events == [GameEvent.LEVEL_WON, GameEvent.VICTORY]
    assert state.status == GameStatus.VICTORY


def test_invincibility_cheat_prevents_life_loss() -> None:
    game = make_game()
    state = game.state
    assert state is not None
    lives = state.lives
    game.toggle_cheat("invincible")
    event = game._resolve_ghost_collision(state.ghosts[0])
    assert event is None
    assert state.lives == lives
    assert state.cheated


def test_freeze_ghosts_cheat_stops_ghost_movement() -> None:
    game = make_game()
    state = game.state
    assert state is not None
    positions = [ghost.position for ghost in state.ghosts]
    game.toggle_cheat("freeze_ghosts")
    game.update(1.0)
    assert [ghost.position for ghost in state.ghosts] == positions


def test_add_life_cheat() -> None:
    game = make_game()
    state = game.state
    assert state is not None
    lives = state.lives
    game.add_life()
    assert state.lives == lives + 1
    assert state.cheated
