"""Build assets/sprites/ from the 16 x 16 pixel art pack.

Run once, offline: python3 tools/prepare_sprites.py <pacman-art folder>

The game draws 32 x 32 cells and only blits images, because MLX cannot
scale or recolour them. This script does both ahead of time:

- every image is enlarged from 16 to 24 pixels without smoothing, which
  keeps the pixel art sharp and leaves a margin around it in a cell;
- the flashing ghost, missing from the pack, is the frightened ghost with
  its blue turned white and its face turned red.
"""

import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame  # noqa: E402

SIZE = 24
"""Side in pixels of the game sprites, for 32-pixel cells."""
DIRECTIONS = ("right", "left", "up", "down")
GHOSTS = ("blinky", "inky", "pinky", "clyde")
OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "sprites"


def load_scaled(path: Path) -> pygame.Surface:
    """Load an image and resize it to SIZE without smoothing."""
    image = pygame.image.load(str(path)).convert_alpha()
    return pygame.transform.scale(image, (SIZE, SIZE))


def flashing_version(ghost: pygame.Surface) -> pygame.Surface:
    """Return the frightened ghost with white body and red face."""
    result = ghost.copy()
    for x in range(result.get_width()):
        for y in range(result.get_height()):
            red, green, blue, alpha = result.get_at((x, y))
            if alpha == 0:
                continue
            if blue > red and blue > green:
                result.set_at((x, y), (255, 255, 255, alpha))
            else:
                result.set_at((x, y), (255, 0, 0, alpha))
    return result


def save(image: pygame.Surface, relative: str) -> None:
    """Write an image under assets/sprites/."""
    path = OUTPUT / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    pygame.image.save(image, str(path))
    print(f"wrote {path.relative_to(OUTPUT.parents[1])}")


def main(argv: list[str]) -> int:
    """Convert the pack found in argv[1] into assets/sprites/."""
    if len(argv) != 2:
        print("Usage: python3 tools/prepare_sprites.py <pacman-art folder>",
              file=sys.stderr)
        return 1
    source = Path(argv[1])
    pygame.init()
    pygame.display.set_mode((1, 1))
    try:
        for direction in DIRECTIONS:
            for index in (1, 2, 3):
                image = load_scaled(source / f"pacman-{direction}" /
                                    f"{index}.png")
                save(image, f"pacman/{direction}_{index}.png")
        for name in GHOSTS:
            save(load_scaled(source / "ghosts" / f"{name}.png"),
                 f"ghosts/{name}.png")
        frightened = load_scaled(source / "ghosts" / "blue_ghost.png")
        save(frightened, "ghosts/frightened.png")
        save(flashing_version(frightened), "ghosts/flashing.png")
        save(load_scaled(source / "other" / "dot.png"), "items/dot.png")
    except (OSError, pygame.error) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    finally:
        pygame.quit()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
