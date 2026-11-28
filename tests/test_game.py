import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code"))

import pygame
from assets import load_image
from config import horizontal_tile_number, kill_reward, level_complete_reward, tile_size, total_levels
from enemies import Enemy
from level import Level


class GameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((8, 8))

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        self.level = Level(pygame.Surface((1260, 704)))

    def test_assets_are_cached(self):
        self.assertIs(load_image("levels/heart.png"), load_image("levels/heart.png"))

    def test_final_wave_awards_once_without_loading_an_extra_wave(self):
        world = self.level.background
        world.level = total_levels
        world.killed_enemies = len(world.enemy_list)
        self.level.level_started = True
        balance = world.money
        self.assertTrue(self.level.finish_wave_if_ready())
        self.assertEqual((self.level.game_over, self.level.game_outcome), (True, 1))
        self.assertEqual(world.money, balance + level_complete_reward)
        self.assertFalse(self.level.finish_wave_if_ready())

    def test_enemy_killed_before_exit_is_not_also_counted_as_missed(self):
        world = SimpleNamespace(health=1, money=0, killed_enemies=0, missed_enemies=0, game_speed=2)
        img = pygame.Surface((8,8))
        enemy = Enemy(pygame.Surface((8,8)), "small", [(0,0),(1,0)], {"small": img})
        group = pygame.sprite.Group(enemy)
        enemy.health = 0
        group.update(world)
        self.assertFalse(group)
        self.assertEqual((world.health, world.money, world.killed_enemies, world.missed_enemies), (1, kill_reward, 1, 0))

    def test_repeated_waypoints_end_in_one_escape(self):
        world = SimpleNamespace(health=1, money=0, killed_enemies=0, missed_enemies=0, game_speed=2)
        img = pygame.Surface((8,8))
        group = pygame.sprite.Group(Enemy(pygame.Surface((8,8)), "small", [(0,0),(0,0),(1,0)], {"small": img}))
        group.update(world)
        group.update(world)
        self.assertFalse(group)
        self.assertEqual((world.health, world.money, world.killed_enemies, world.missed_enemies), (0, 0, 0, 1))

    def test_click_outside_map_does_not_place_tower(self):
        self.level.create_tower((-1, 0))
        self.level.create_tower((960, 704))
        self.assertFalse(self.level.turret_group)


    def test_placement_uses_same_rule_as_preview_and_prevents_duplicates(self):
        tiles = self.level.background.tile_map
        index = tiles.index(7)
        x, y = index % horizontal_tile_number, index // horizontal_tile_number
        point = (x * tile_size, y * tile_size)
        self.assertEqual(self.level.placement_status(point), ((x, y), None))
        self.assertTrue(self.level.create_tower(point))
        self.assertEqual(self.level.placement_status(point), ((x, y), "Tile already occupied"))
        self.assertFalse(self.level.create_tower(point))
        self.assertEqual(len(self.level.turret_group), 1)

    def test_preview_distinguishes_terrain_and_off_map(self):
        index = next(i for i, value in enumerate(self.level.background.tile_map) if value != 7)
        point = (index % horizontal_tile_number * tile_size, index // horizontal_tile_number * tile_size)
        self.assertEqual(self.level.placement_status(point)[1], "Not a buildable tile")
        self.assertEqual(self.level.placement_status((-1, 0)), (None, "Choose a tile on the map"))
        self.assertFalse(self.level.create_tower(point))
        self.level.draw_placement_preview(point)

    def test_entry_point_renders_opening_level_from_another_directory(self):
        with tempfile.TemporaryDirectory() as outside:
            result = subprocess.run(
                [sys.executable, str(ROOT / "main.py"), "--check"],
                cwd=outside, env=os.environ.copy(), capture_output=True,
                text=True, timeout=15, check=False,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Beehive opening level OK:", result.stdout)


if __name__ == "__main__":
    unittest.main()
