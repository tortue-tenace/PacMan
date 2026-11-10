"""Drawing of the maze, entities and HUD from a GameState.

Owner: B (task B5).
"""

import pygame

from pacman.entities import GhostMode
from pacman.game import GameState
from pacman.maze import Wall

Color = tuple[int, int, int]

TEXT_COLOR: Color = (240, 240, 240)
WALL_COLOR: Color = (40, 80, 230)
PACGUM_COLOR: Color = (255, 220, 170)
PLAYER_COLOR: Color = (255, 230, 0)
FRIGHTENED_COLOR: Color = (80, 100, 255)
GHOST_COLORS: list[Color] = [(255, 60, 60), (255, 160, 200),
                             (70, 230, 230), (255, 170, 60)]


def draw_text(window: pygame.Surface, text: str, y: int, size: int = 30,
              color: Color = TEXT_COLOR) -> None:
    """Draw a line of text centered horizontally at height `y`."""
    font = pygame.font.Font(None, size)
    surface = font.render(text, True, color)
    rect = surface.get_rect(center=(window.get_width() // 2, y))
    window.blit(surface, rect)


def draw_game(window: pygame.Surface, state: GameState | None) -> None:
    """Draw walls, collectibles, entities and the gameplay HUD."""
    if state is None:
        draw_text(window, "Game state is not available yet", 260)
        return
    width, height = window.get_size()
    draw_text(
        window,
        f"Score: {state.score}   Lives: {state.lives}   "
        f"Level: {state.level}   Time: {max(0, int(state.time_left))}",
        30, 26,
    )
    maze = state.maze
    cell = min((width - 40) / maze.width,
               (height - 120) / maze.height)
    left = (width - cell * maze.width) / 2
    top = 75 + (height - 120 - cell * maze.height) / 2
    for y, row in enumerate(maze.walls):
        for x, walls in enumerate(row):
            x0, y0 = left + x * cell, top + y * cell
            x1, y1 = x0 + cell, y0 + cell
            edges = (
                (Wall.NORTH, (x0, y0), (x1, y0)),
                (Wall.EAST, (x1, y0), (x1, y1)),
                (Wall.SOUTH, (x0, y1), (x1, y1)),
                (Wall.WEST, (x0, y0), (x0, y1)),
            )
            for wall, start, end in edges:
                if walls & wall:
                    pygame.draw.line(window, WALL_COLOR, start, end, 2)
    for positions, radius in ((state.pacgums, 0.08),
                              (state.super_pacgums, 0.2)):
        for x, y in positions:
            pygame.draw.circle(
                window, PACGUM_COLOR,
                (round(left + (x + 0.5) * cell),
                 round(top + (y + 0.5) * cell)),
                max(1, round(cell * radius)),
            )
    entities = [(state.player.position, PLAYER_COLOR)]
    for index, ghost in enumerate(state.ghosts):
        if ghost.mode == GhostMode.EATEN:
            continue
        color = (FRIGHTENED_COLOR if ghost.mode == GhostMode.FRIGHTENED
                 else GHOST_COLORS[index % len(GHOST_COLORS)])
        entities.append((ghost.position, color))
    for (x, y), color in entities:
        pygame.draw.circle(
            window, color,
            (round(left + (x + 0.5) * cell),
             round(top + (y + 0.5) * cell)),
            max(1, round(cell * 0.32)),
        )
    draw_text(window, "Arrows / WASD: move   P / Esc: pause", height - 20, 22)
