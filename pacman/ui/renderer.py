"""Drawing of the maze, entities and HUD from a GameState.

Owner: B (task B5).
"""

import pygame

from pacman.entities import Direction, GhostMode
from pacman.game import GameState
from pacman.maze import Cell, Maze, Wall
from pacman.ui.sprites import Sprites

Color = tuple[int, int, int]

CELL_SIZE = 32
"""Size in pixels of one maze cell; sprites are 24 pixels inside it."""
SIDE_MARGIN = 4
"""Space in pixels left and right of the maze, so border walls show."""
HUD_HEIGHT = 60
"""Space in pixels above the maze for the score line."""
FOOTER_HEIGHT = 30
"""Space in pixels below the maze for the controls reminder."""
FRAME_MS = 120
"""Duration of one animation frame in milliseconds."""
FLASH_TIME = 2.0
"""Seconds before the end of frightened mode when ghosts start flashing."""

PULSE_MS = 250
"""Duration of one super-pacgum pulse step in milliseconds."""
SUPER_RADII = (7, 10)
"""Radii in pixels of a super-pacgum, alternating to make it pulse."""

TEXT_COLOR: Color = (240, 240, 240)
WALL_COLOR: Color = (77, 160, 255)
BLOCK_COLOR: Color = (40, 90, 200)
"""Fill of the closed cells, so the '42' pattern reads as solid blocks."""
SUPER_COLOR: Color = (255, 240, 200)
CHEAT_COLOR: Color = (255, 90, 90)

_fonts: dict[int, pygame.font.Font] = {}


def window_size(maze: Maze) -> tuple[int, int]:
    """Return the window size that fits `maze` and the HUD exactly."""
    return (2 * SIDE_MARGIN + maze.width * CELL_SIZE,
            HUD_HEIGHT + maze.height * CELL_SIZE + FOOTER_HEIGHT)


def cell_center(cell: Cell) -> tuple[int, int]:
    """Return the pixel center of a maze cell."""
    x, y = cell
    return (SIDE_MARGIN + x * CELL_SIZE + CELL_SIZE // 2,
            HUD_HEIGHT + y * CELL_SIZE + CELL_SIZE // 2)


def sliding_center(cell: Cell, drawn_from: Cell | None,
                   progress: float) -> tuple[int, int]:
    """Return the pixel center of an entity sliding from a neighbour cell.

    The game moves entities one whole cell at a time; drawing them
    `progress` of the way from `drawn_from` to `cell` makes the movement
    smooth. Anything but a neighbour cell (respawn, new level) is drawn
    on `cell` directly.
    """
    end = cell_center(cell)
    if drawn_from is None or (abs(cell[0] - drawn_from[0])
                              + abs(cell[1] - drawn_from[1])) != 1:
        return end
    start = cell_center(drawn_from)
    return (round(start[0] + (end[0] - start[0]) * progress),
            round(start[1] + (end[1] - start[1]) * progress))


def draw_text(window: pygame.Surface, text: str, y: int, size: int = 30,
              color: Color = TEXT_COLOR) -> None:
    """Draw a line of text centered horizontally at height `y`."""
    if size not in _fonts:
        _fonts[size] = pygame.font.Font(None, size)
    surface = _fonts[size].render(text, True, color)
    rect = surface.get_rect(center=(window.get_width() // 2, y))
    window.blit(surface, rect)


def draw_game(window: pygame.Surface, state: GameState | None,
              sprites: Sprites, cheats: tuple[str, ...] = ()) -> None:
    """Draw walls, collectibles, entities and the gameplay HUD.

    `cheats` holds the labels of the active cheats, shown in the footer.
    """
    if state is None:
        draw_text(window, "Game state is not available yet", 260)
        return
    height = window.get_height()
    draw_text(
        window,
        f"Score: {state.score}   Lives: {state.lives}   "
        f"Level: {state.level}   Time: {max(0, int(state.time_left))}",
        HUD_HEIGHT // 2, 26,
    )
    _draw_walls(window, state.maze)
    _draw_closed_cells(window, state.maze)
    for cell in state.pacgums:
        _blit_centered(window, sprites.pacgum, cell)
    radius = SUPER_RADII[pygame.time.get_ticks() // PULSE_MS % 2]
    for cell in state.super_pacgums:
        pygame.draw.circle(window, SUPER_COLOR, cell_center(cell), radius)

    frame = pygame.time.get_ticks() // FRAME_MS
    player = state.player
    direction = player.direction or Direction.RIGHT
    cycle = sprites.player[direction]
    player_frame = frame % len(cycle) if player.direction is not None else 0
    _blit_at(window, cycle[player_frame],
             sliding_center(player.position, player.drawn_from,
                            player.progress))

    for index, ghost in enumerate(state.ghosts):
        if ghost.mode == GhostMode.EATEN:
            continue
        if ghost.mode == GhostMode.FRIGHTENED:
            flashing = ghost.timer < FLASH_TIME and frame % 2 == 0
            image = sprites.flashing if flashing else sprites.frightened
        else:
            image = sprites.ghosts[index % len(sprites.ghosts)]
        _blit_at(window, image,
                 sliding_center(ghost.position, ghost.drawn_from,
                                ghost.progress))

    if cheats:
        draw_text(window, "CHEATS: " + ", ".join(cheats),
                  height - FOOTER_HEIGHT // 2, 20, CHEAT_COLOR)
    else:
        draw_text(window, "Arrows / WASD: move   P / Esc: pause",
                  height - FOOTER_HEIGHT // 2, 22)


def _draw_walls(window: pygame.Surface, maze: Maze) -> None:
    """Draw the walls stored on the edges of each cell."""
    for y, row in enumerate(maze.walls):
        for x, walls in enumerate(row):
            x0, y0 = SIDE_MARGIN + x * CELL_SIZE, HUD_HEIGHT + y * CELL_SIZE
            x1, y1 = x0 + CELL_SIZE, y0 + CELL_SIZE
            edges = (
                (Wall.NORTH, (x0, y0), (x1, y0)),
                (Wall.EAST, (x1, y0), (x1, y1)),
                (Wall.SOUTH, (x0, y1), (x1, y1)),
                (Wall.WEST, (x0, y0), (x0, y1)),
            )
            for wall, start, end in edges:
                if walls & wall:
                    pygame.draw.line(window, WALL_COLOR, start, end, 2)


def _draw_closed_cells(window: pygame.Surface, maze: Maze) -> None:
    """Fill the fully walled cells, such as the '42' pattern."""
    for y in range(maze.height):
        for x in range(maze.width):
            if maze.is_closed((x, y)):
                rect = (SIDE_MARGIN + x * CELL_SIZE,
                        HUD_HEIGHT + y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(window, BLOCK_COLOR, rect)
                pygame.draw.rect(window, WALL_COLOR, rect, 1)


def _blit_centered(window: pygame.Surface, image: pygame.Surface,
                   cell: Cell) -> None:
    """Draw `image` centered on a maze cell."""
    _blit_at(window, image, cell_center(cell))


def _blit_at(window: pygame.Surface, image: pygame.Surface,
             center: tuple[int, int]) -> None:
    """Draw `image` centered on a pixel position."""
    window.blit(image, image.get_rect(center=center))
