
# ============================================================
# SUPER MARIO BROS - World 1-1
# Faithful Pygame recreation based on:
#   - Mario-Level-1 (justinmeister)
#   - PythonSuperMario (marblexu)
# ============================================================

import pygame
import sys
import os
from constants import *
from level import Level
from player import Player
from entities import Enemy, PowerUp
from camera import Camera
from sprites import SpriteCache

class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption('Super Mario Bros - World 1-1')
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 24)
        self.big_font = pygame.font.Font(None, 48)
        self.running = True
        self.state = STATE_PLAYING
        self.level = None
        self.player = None
        self.camera = None
        self.enemies = []
        self.powerups = []
        self.death_timer = 0
        self.game_over_timer = 0
        self.win_timer = 0
        self.flag_y = 0
        self.keys = {}
        self.init_level()
    
    def init_level(self):
        self.level = Level()
        self.player = Player(3, 11)  # Start position
        self.camera = Camera(self.level.width, self.level.height)
        self.camera.x = 0
        self.camera.y = 0
        self.enemies = []
        self.powerups = []
        self.death_timer = 0
        self.win_timer = 0
        self.state = STATE_PLAYING
        
        # Spawn enemies from level data
        for edata in self.level.enemies:
            enemy = Enemy(edata['x'], edata['y'], edata['type'])
            self.enemies.append(enemy)
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                self.keys[event.key] = True
                
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                    pygame.quit()
                    sys.exit()
                
                if self.state == STATE_PLAYING:
                    if event.key in (pygame.K_SPACE, pygame.K_UP):
                        if not self.player.dead:
                            self.player.jump()
                            self.player.can_jump = True
                    if event.key in (pygame.K_LSHIFT, pygame.K_RSHIFT, pygame.K_z):
                        self.player.running = True
                    if event.key == pygame.K_r:
                        self.reset_level()
                
                elif self.state == STATE_GAME_OVER:
                    if event.key == pygame.K_r:
                        self.reset_level()
                    elif event.key == pygame.K_SPACE:
                        self.reset_level()
                
                elif self.state == STATE_WIN:
                    if event.key == pygame.K_r:
                        self.reset_level()
                    elif event.key == pygame.K_SPACE:
                        self.reset_level()
            
            if event.type == pygame.KEYUP:
                self.keys[event.key] = False
                
                if self.state == STATE_PLAYING:
                    if event.key in (pygame.K_SPACE, pygame.K_UP):
                        self.player.jump_release()
                        self.player.can_jump = False
                    if event.key in (pygame.K_LSHIFT, pygame.K_RSHIFT, pygame.K_z):
                        self.player.running = False
    
    def update(self, dt):
        if self.state == STATE_PLAYING:
            if not self.player.dead:
                # Input handling
                if self.keys.get(pygame.K_LEFT):
                    self.player.move_left()
                if self.keys.get(pygame.K_RIGHT):
                    self.player.move_right()
                if self.keys.get(pygame.K_SPACE, False) or self.keys.get(pygame.K_UP, False):
                    if not self.player.jumping and self.player.on_ground:
                        self.player.jump()
                        self.player.jump_held = True
                if not (self.keys.get(pygame.K_SPACE, False) or self.keys.get(pygame.K_UP, False)):
                    self.player.jump_held = False
                
                # Update player
                self.player.update(dt, self.level)
                
                # Update enemies
                for enemy in self.enemies:
                    enemy.update(dt, self.level, self.player)
                self.enemies = [e for e in self.enemies if e.alive]
                
                # Update powerups
                for pu in self.powerups:
                    pu.update(dt, self.level, self.player)
                self.powerups = [p for p in self.powerups if p.alive]
                
                # Update level (bump animations)
                self.level.update()
                
                # Camera follows player
                self.camera.update(self.player)
                
                # Check win condition - reaching flagpole
                if self.level.flagpole and self.player.rect.colliderect(self.level.flagpole.rect):
                    self.player.winning = True
                    self.state = STATE_WIN
                    self.win_timer = 3000
            
            else:
                # Player is dead, wait then game over
                self.death_timer += dt
                if self.death_timer > 2000:
                    self.state = STATE_GAME_OVER
                    self.game_over_timer = 0
        
        elif self.state == STATE_GAME_OVER:
            self.game_over_timer += dt
        
        elif self.state == STATE_WIN:
            self.win_timer = max(0, self.win_timer - dt)
            if self.win_timer <= 0:
                pass  # Stay on win screen
    
    def spawn_powerup(self, x, y, ptype):
        pu = PowerUp(x, y, ptype)
        self.powerups.append(pu)
    
    def reset_level(self):
        self.init_level()
    
    def render(self):
        self.screen.fill(COLOR_SKY)
        
        if self.state == STATE_PLAYING or self.state == STATE_WIN:
            # Render background
            self.level.render_background(self.screen, self.camera)
            
            # Render tiles
            self.level.render_tiles(self.screen, self.camera)
            
            # Render enemies
            for enemy in self.enemies:
                enemy.render(self.screen, self.camera)
            
            # Render powerups
            for pu in self.powerups:
                pu.render(self.screen, self.camera)
            
            # Render player
            self.player.render(self.screen, self.camera)
            
            # Render HUD
            self.render_hud()
        
        elif self.state == STATE_GAME_OVER:
            self.level.render_background(self.screen, self.camera)
            self.level.render_tiles(self.screen, self.camera)
            self.render_hud()
            
            # Game Over overlay
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(128)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))
            
            text = self.big_font.render('GAME OVER', True, (255, 255, 255))
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30))
            self.screen.blit(text, text_rect)
            
            prompt = self.font.render('Press SPACE or R to restart', True, (255, 255, 255))
            prompt_rect = prompt.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 30))
            self.screen.blit(prompt, prompt_rect)
        
        pygame.display.flip()
    
    def render_hud(self):
        # Score
        score_text = self.font.render(f'SCORE: {self.player.score}', True, COLOR_WHITE)
        self.screen.blit(score_text, (20, 15))
        
        # Coins
        coin = SpriteCache().get_scaled('coin', 2)
        if coin:
            self.screen.blit(coin, (SCREEN_WIDTH // 2 - 60, 12))
        coin_text = self.font.render(f'x {self.player.coin_count:02d}', True, COLOR_WHITE)
        self.screen.blit(coin_text, (SCREEN_WIDTH // 2 - 40, 15))
        
        # World
        world_text = self.font.render('WORLD', True, COLOR_WHITE)
        self.screen.blit(world_text, (SCREEN_WIDTH // 2 + 80, 5))
        world_sub = self.font.render('1-1', True, COLOR_WHITE)
        self.screen.blit(world_sub, (SCREEN_WIDTH // 2 + 80, 25))
        
        # Lives/Mario state
        mario_icon = SpriteCache().get_scaled('mario_small_stand', 2)
        if mario_icon:
            self.screen.blit(mario_icon, (SCREEN_WIDTH - 60, 12))
    
    def run(self):
        clock = pygame.time.Clock()
        dt = 16
        
        while self.running:
            self.handle_events()
            self.update(dt)
            self.render()
            dt = clock.tick(60)
        
        pygame.quit()
        sys.exit()

def main():
    game = Game()
    game.run()

if __name__ == '__main__':
    main()
