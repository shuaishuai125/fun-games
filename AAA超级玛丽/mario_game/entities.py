
import pygame
import random
from constants import *
from sprites import SpriteCache

class Enemy:
    def __init__(self, x, y, etype):
        self.x = x * SCALED_TILE
        self.y = y * SCALED_TILE
        self.type = etype
        self.vx = 0
        self.vy = 0
        self.alive = True
        self.dead = False
        self.death_timer = 0
        self.stomped = False
        self.active = False
        
        if etype == 'goomba':
            self.rect = pygame.Rect(self.x, self.y, 16 * SCALE, 16 * SCALE)
            self.vx = -GOOMBA_SPEED
        elif etype == 'koopa':
            self.rect = pygame.Rect(self.x, self.y, 16 * SCALE, 24 * SCALE)
            self.vx = -KOOPA_SPEED
        else:
            self.rect = pygame.Rect(self.x, self.y, 16 * SCALE, 16 * SCALE)
            self.vx = -ENEMY_SPEED
        
        self.initial_x = self.x
        self.cache = SpriteCache()
    
    def update(self, dt, level, player=None):
        if not self.alive or self.dead:
            if self.dead:
                self.death_timer -= 1
            return
        
        # Check if near player to activate
        if player:
            dist = abs(self.rect.centerx - player.rect.centerx)
            if dist < SCREEN_WIDTH:
                self.active = True
        
        if not self.active:
            return
        
        # Gravity
        self.vy += GRAVITY
        if self.vy > 10:
            self.vy = 10
        
        # Horizontal movement
        self.rect.x += self.vx
        
        # Check wall collision
        tiles = level.get_tiles_in_rect(self.rect)
        for tile in tiles:
            if tile.rect.colliderect(self.rect):
                if self.vx > 0:
                    self.rect.right = tile.rect.left
                    self.vx = -self.vx
                elif self.vx < 0:
                    self.rect.left = tile.rect.right
                    self.vx = -self.vx
                break
        
        # Vertical
        self.rect.y += self.vy
        for tile in level.get_tiles_in_rect(self.rect):
            if tile.rect.colliderect(self.rect):
                if self.vy > 0:
                    self.rect.bottom = tile.rect.top
                    self.vy = 0
                elif self.vy < 0:
                    self.rect.top = tile.rect.bottom
                    self.vy = 0
        
        # Edge detection - turn around at gaps
        check_rect = pygame.Rect(self.rect.x, self.rect.bottom, self.rect.w, 4)
        has_ground = False
        for tile in level.get_tiles_in_rect(check_rect):
            if tile.rect.colliderect(check_rect):
                has_ground = True
                break
        if not has_ground:
            self.vx = -self.vx
        
        # Fall off screen
        if self.rect.top > level.height * SCALED_TILE + 100:
            self.alive = False
        
        # Check collision with player
        if player and not player.dead and player.rect.colliderect(self.rect):
            if player.vy > 0 and player.rect.bottom - self.rect.top < 20:
                # Stomp!
                self.stomp(player)
            elif not player.invincible:
                player.die()
    
    def stomp(self, player):
        self.stomped = True
        self.dead = True
        self.death_timer = 30
        player.vy = -7
        if self.type == 'goomba':
            player.score += 100
        else:
            player.score += 200
    
    def render(self, screen, camera):
        if not self.alive:
            return
        if self.dead:
            if self.stomped:
                sprite = self.cache.get('goomba_squish')
                if sprite:
                    sprite = pygame.transform.scale(sprite, (sprite.get_width() * SCALE, sprite.get_height() * SCALE))
                    screen.blit(sprite, camera.apply(self.rect))
            return
        
        sprite = None
        if self.type == 'goomba':
            sprite = self.cache.get_scaled('goomba', SCALE)
        elif self.type == 'koopa':
            sprite = self.cache.get_scaled('koopa', SCALE)
        
        if sprite:
            screen.blit(sprite, camera.apply(self.rect))
        else:
            color = (180, 120, 60) if self.type == 'goomba' else (0, 200, 60)
            pygame.draw.rect(screen, color, camera.apply(self.rect))

class PowerUp:
    def __init__(self, x, y, ptype):
        self.x = x * SCALED_TILE
        self.y = y * SCALED_TILE
        self.type = ptype  # 'mushroom', 'flower', 'star', 'coin'
        self.vx = 1.5
        self.vy = 0
        self.rect = pygame.Rect(self.x, self.y, 16 * SCALE, 16 * SCALE)
        self.active = False
        self.rising = True
        self.rise_timer = 20
        self.alive = True
        self.cache = SpriteCache()
    
    def update(self, dt, level, player=None):
        if not self.alive:
            return
        
        if self.rising:
            self.rect.y -= 1
            self.rise_timer -= 1
            if self.rise_timer <= 0:
                self.rising = False
                self.active = True
            return
        
        if not self.active:
            return
        
        self.vy += GRAVITY
        if self.vy > 10:
            self.vy = 10
        
        self.rect.x += self.vx
        for tile in level.get_tiles_in_rect(self.rect):
            if tile.rect.colliderect(self.rect):
                if self.vx > 0:
                    self.rect.right = tile.rect.left
                    self.vx = -self.vx
                else:
                    self.rect.left = tile.rect.right
                    self.vx = -self.vx
                break
        
        self.rect.y += self.vy
        for tile in level.get_tiles_in_rect(self.rect):
            if tile.rect.colliderect(self.rect):
                if self.vy > 0:
                    self.rect.bottom = tile.rect.top
                    self.vy = 0
                elif self.vy < 0:
                    self.rect.top = tile.rect.bottom
                    self.vy = 0
        
        if self.rect.top > level.height * SCALED_TILE + 50:
            self.alive = False
        
        if player and not player.dead and self.rect.colliderect(player.rect):
            self.collect(player)
    
    def collect(self, player):
        self.alive = False
        if self.type == 'mushroom':
            if not player.big:
                player.big = True
                player.rect.y -= 16 * SCALE
                player.rect.h = 32 * SCALE
                player.score += 1000
        elif self.type == 'flower':
            player.fire = True
            player.score += 2000
        elif self.type == 'star':
            player.invincible = True
            player.invincible_timer = 6000
            player.score += 2000
        elif self.type == 'coin':
            player.coin_count += 1
            player.score += 200
    
    def render(self, screen, camera):
        if not self.alive:
            return
        sprite = None
        if self.type == 'mushroom':
            sprite = self.cache.get_scaled('mushroom', SCALE)
        elif self.type == 'flower':
            sprite = self.cache.get_scaled('flower', SCALE)
        elif self.type == 'star':
            sprite = self.cache.get_scaled('star', SCALE)
        elif self.type == 'coin':
            sprite = self.cache.get_scaled('coin', SCALE)
        
        if sprite:
            screen.blit(sprite, camera.apply(self.rect))
        else:
            color_map = {
                'mushroom': (200, 50, 50),
                'flower': (255, 100, 100),
                'star': (255, 200, 0),
                'coin': (255, 200, 50),
            }
            pygame.draw.rect(screen, color_map.get(self.type, (255, 255, 255)), camera.apply(self.rect))
