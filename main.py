from pathlib import Path
import sys

# The original classroom project uses sibling modules in the code folder.
sys.path.insert(0, str(Path(__file__).resolve().parent / "code"))

import pygame
from config import screen_height, screen_width, side_panel
from menu import Menu


def main():
    pygame.init()
    try:
        screen = pygame.display.set_mode((screen_width + side_panel, screen_height))
        pygame.display.set_caption("Beehive")
        Menu(screen, screen_width, screen_height).menu_inicial()
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
