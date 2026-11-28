from pathlib import Path
import argparse
import os
import sys

# The original classroom project uses sibling modules in the code folder.
sys.path.insert(0, str(Path(__file__).resolve().parent / "code"))

import pygame
from config import horizontal_tile_number, screen_height, screen_width, side_panel, vertical_tile_number
from level import Level
from menu import Menu


def check_opening_level(screen):
    """Verify the shipped map loads and renders without using the menu."""
    level = Level(screen)
    world = level.background
    if len(world.tile_map) != horizontal_tile_number * vertical_tile_number:
        raise RuntimeError("The opening map does not match the configured grid")
    if len(world.waypoints) < 2 or not world.enemy_list:
        raise RuntimeError("The opening map needs a route and at least one enemy")
    world.draw()
    level.display_data()
    pygame.display.flip()
    print(f"Beehive opening level OK: {len(world.waypoints)} waypoints, {len(world.enemy_list)} enemies")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Play Beehive tower defense.")
    parser.add_argument("--check", action="store_true", help="validate and render the opening level headlessly")
    args = parser.parse_args(argv)
    if args.check:
        os.environ["SDL_VIDEODRIVER"] = "dummy"
        os.environ["SDL_AUDIODRIVER"] = "dummy"
    pygame.init()
    try:
        screen = pygame.display.set_mode((screen_width + side_panel, screen_height))
        if args.check:
            check_opening_level(screen)
        else:
            pygame.display.set_caption("Beehive")
            Menu(screen, screen_width, screen_height).menu_inicial()
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
