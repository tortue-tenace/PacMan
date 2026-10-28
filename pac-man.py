"""Entry point: python3 pac-man.py config.json."""

import sys

from pacman.config import ConfigError, load_config
from pacman.ui.app import App


def main(argv: list[str]) -> int:
    """Check arguments, load the config and start the application."""
    if len(argv) != 2:
        print("Usage: python3 pac-man.py <config.json>", file=sys.stderr)
        return 1
    try:
        config = load_config(argv[1])
    except ConfigError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    try:
        App(config).run()
    except KeyboardInterrupt:
        pass
    except Exception as error:
        print(f"Fatal error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
