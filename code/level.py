import pygame
from assets import load_image, load_map
from config import * 
from tower import *
from enemies import *
from map import *
from button import *

class Level:
    def __init__(self,screen):

        self.screen = screen
        self.running = True

        self.placing_turrets = False
        self.selected_turret = None
        self.last_enemy_spawn = pygame.time.get_ticks()
        self.level_started = False
        self.game_over = False
        self.game_outcome = 0 #-1 = lost & 1 = win

        self.world_data = load_map("mapa_1.tmj")

        self.background = Map(self.world_data,self.screen)
        self.background.process_data()
        self.background.process_enemies()

        self.enemy_images = {

            "small":load_image("enemies/enemy_small.png"),
            "medium":load_image("enemies/enemy_medium.png"),
            "large":load_image("enemies/enemy_large.png")
                       
        }

        self.enemy_group = pygame.sprite.Group()
        self.turret_group = pygame.sprite.Group()

        self.pillbox_button = Button(self.screen,screen_width + 30, 140 , load_image("towers/defence_pillbox.png"),True)
        self.cancel_button = Button(self.screen,screen_width + 30, 180 , load_image("levels/cancel_button.png"),True)
        self.upgrade_button = Button(self.screen,screen_width + 100, 180 , load_image("levels/upgrade_button.png"),True)
        self.begin_button = Button(self.screen,screen_width + 100, 250 , load_image("levels/begin_button.png"),True)
        self.restart_button = Button(self.screen,310, 300 , load_image("levels/restart_button.png"),True)
        self.fast_forward_button = Button(self.screen,screen_width + 100, 250 , load_image("levels/fast_forward_button.png"),False)
        self.heart = load_image("levels/heart.png")
        self.coin = load_image("levels/coin.png")

        self.text_font = pygame.font.SysFont("Consolas",24,bold=True)
        self.large_font = pygame.font.SysFont("Consolas",36)
        self.hint_font = pygame.font.SysFont("Consolas", 18)
        
    def draw_text(self,text,font,text_col,x,y):
        img = font.render(text,True,text_col)
        self.screen.blit(img,(x,y))

    def display_data(self):

        pygame.draw.rect(self.screen,"maroon", (screen_width,0,side_panel,screen_height))
        pygame.draw.rect(self.screen,"grey0", (screen_width,0,side_panel,400),2)
        self.draw_text("Beehive",self.large_font,"yellow",screen_width,400)
        world = self.background
        self.draw_text(f"Wave: {world.level}/{total_levels}", self.text_font, "grey100", screen_width + 10, 100)
        resolved = world.killed_enemies + world.missed_enemies
        status = f"Resolved: {resolved}/{len(world.enemy_list)}" if self.level_started else "Ready to start wave"
        if self.game_over:
            status = f"Resolved: {resolved}/{len(world.enemy_list)}"
        self.draw_text(status, self.hint_font, "grey100", screen_width + 10, 315)
        self.screen.blit(self.heart,(screen_width+10,35))
        self.draw_text(str(self.background.health),self.text_font,"grey100",screen_width + 50,40)
        self.draw_text("ESC: menu", self.text_font, "grey100", screen_width + 10, 355)
        self.screen.blit(self.coin,(screen_width+ 10, 65))
        self.draw_text(str(self.background.money),self.text_font,"grey100",screen_width + 50,70) 
    
    def placement_status(self, mouse_pos):
        """Return a tile coordinate and the reason it cannot be used, if any."""
        x, y = mouse_pos
        if not (0 <= x < screen_width and 0 <= y < screen_height):
            return None, "Choose a tile on the map"
        tile = x // tile_size, y // tile_size
        tile_x, tile_y = tile
        tile_index = tile_y * horizontal_tile_number + tile_x
        if self.background.tile_map[tile_index] != 7:
            return tile, "Not a buildable tile"
        if any(tile == (tower.tile_x, tower.tile_y) for tower in self.turret_group):
            return tile, "Tile already occupied"
        if self.background.money < buy_cost:
            return tile, "Not enough coins"
        return tile, None

    def create_tower(self, mouse_pos):
        tile, reason = self.placement_status(mouse_pos)
        if reason is not None:
            return False
        tower = Turret(
            self.screen, load_image("towers/defence_pillbox.png"), *tile
        )
        self.turret_group.add(tower)
        self.background.money -= buy_cost
        return True

    def draw_placement_preview(self, mouse_pos):
        tile, reason = self.placement_status(mouse_pos)
        if tile is not None:
            tile_x, tile_y = tile
            pygame.draw.rect(
                self.screen,
                "palegreen" if reason is None else "salmon",
                (tile_x * tile_size, tile_y * tile_size, tile_size, tile_size),
                width=3,
            )
        self.draw_text(
            reason or "Click to place tower",
            self.hint_font, "grey100", screen_width + 10, 155,
        )

    def select_turret(self,mouse_pos):
        self.mouse_tile_x = mouse_pos[0] // tile_size
        self.mouse_tile_y = mouse_pos[1] // tile_size
        for turret in self.turret_group:
            if (self.mouse_tile_x,self.mouse_tile_y) == (turret.tile_x, turret.tile_y):
                return turret

    def clear_selection(self):
        for turret in self.turret_group:
            turret.selected = False
    
    def finish_wave_if_ready(self):
        if not self.level_started or not self.background.check_level_complete():
            return False
        if self.background.health <= 0:
            self.game_over = True
            self.game_outcome = -1
            return True
        self.background.money += level_complete_reward
        self.level_started = False
        if self.background.level >= total_levels:
            self.game_over = True
            self.game_outcome = 1
            return True
        self.background.level += 1
        self.last_enemy_spawn = pygame.time.get_ticks()
        self.background.reset_level()
        self.background.process_enemies()
        return True

    def level_1(self):
        while self.running:
  
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    raise SystemExit
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.mouse_pos = event.pos
                    if 0 <= self.mouse_pos[0] < screen_width and 0 <= self.mouse_pos[1] < screen_height:
                        self.selected_turret = None
                        self.clear_selection()
                        if self.placing_turrets:
                            if not self.game_over:
                                self.create_tower(self.mouse_pos)
                        else:
                            self.selected_turret = self.select_turret(self.mouse_pos)

            self.background.draw()

            if not self.game_over:
                if self.background.health <= 0:
                    self.game_over = True
                    self.game_outcome = -1
                if self.background.level > total_levels:
                    self.game_over = True
                    self.game_outcome = 1

                self.enemy_group.update(self.background)
                self.turret_group.update(self.enemy_group, self.background)
            for turret in self.turret_group:
                turret.draw()

            self.display_data()

            if self.game_over == False:
                if self.level_started == False:
                    if self.begin_button.draw():
                        self.level_started = True
                else:
                    self.background.game_speed = 1
                    if self.fast_forward_button.draw():
                        self.background.game_speed = 2
                    if pygame.time.get_ticks() - self.last_enemy_spawn > spawn_cooldown:
                        if self.background.spawned_enemies < len(self.background.enemy_list):
                            self.enemy_type = self.background.enemy_list[self.background.spawned_enemies]
                            self.enemy = Enemy(self.screen,self.enemy_type,self.background.waypoints,self.enemy_images)
                            self.enemy_group.add(self.enemy)
                            self.background.spawned_enemies += 1
                            self.last_enemy_spawn = pygame.time.get_ticks()

                self.finish_wave_if_ready()

                if self.selected_turret:
                    self.selected_turret.selected = True

                self.screen.blit(self.coin,(screen_width+ 260, 130))
                self.draw_text(str(buy_cost),self.text_font,"grey100",screen_width + 215,135)
                if not self.placing_turrets and self.pillbox_button.draw():
                    self.placing_turrets = True

                if self.placing_turrets:
                    self.draw_placement_preview(pygame.mouse.get_pos())
                    if self.cancel_button.draw():
                        self.placing_turrets = False
                if self.selected_turret:
                    if self.selected_turret.upgrade_level < turret_levels:
                        self.screen.blit(self.coin,(screen_width+ 260, 190))
                        self.draw_text(str(upgrade_cost),self.text_font,"grey100",screen_width + 215,195)
                        if self.upgrade_button.draw() and self.background.money >= upgrade_cost:
                            self.selected_turret.upgrade()
                            self.background.money -= upgrade_cost
            else:
                pygame.draw.rect(self.screen, "dodgerblue",(200,200,400,200),border_radius = 30)
                if self.game_outcome == -1:
                    self.draw_text("GAME OVER", self.large_font,"grey0",310,230)
                elif self.game_outcome == 1:
                    self.draw_text("YOU WIN!", self.large_font,"grey0",315,230)
                if self.restart_button.draw():
                    self.game_over = False
                    self.level_started = False
                    self.placing_turrets = False
                    self.selected_turrets = False
                    self.selected_turret = None
                    self.last_enemy_spawn = pygame.time.get_ticks()
                    self.background = Map(self.world_data,self.screen)
                    self.background.process_data()
                    self.background.process_enemies()
                    self.enemy_group.empty()
                    self.turret_group.empty()


            pygame.display.flip()

            clock.tick(60) 

