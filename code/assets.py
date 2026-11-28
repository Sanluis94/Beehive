"""Resolve shipped assets independently of the working directory."""

import json
from functools import lru_cache
from pathlib import Path

import pygame

ASSET_ROOT = Path(__file__).resolve().parents[1] / "assets"


@lru_cache(maxsize=64)
def load_image(relative_path):
    return pygame.image.load(str(ASSET_ROOT / relative_path))


def load_map(relative_path):
    with (ASSET_ROOT / relative_path).open(encoding="utf-8") as stream:
        return json.load(stream)
