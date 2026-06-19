
import pygame
from constants import *
from sprites import SpriteCache

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.x = x * SCALED_TILE
        self.y = y * SCALED_TILE
        self.vx = 0.0
        self.vy = 0.0
        self.big = False
        self.fire = False
        self.invincible = False
        self.invincible_timer = 0
        self.dead = False
        self.winning = False
        self.running = False
        self.facing_right = True
        self.jumping = False
        self.jump_held = False
        self.jump_timer = 0
        self.can_jump = False
        self.on_ground = False
        self.stomp_timer = 0
        self.coin_count = 0
        self.score = 0
        
        h = 32 if self.big else 16
        self.rect = pygame.Rect(self.x, self.y, 16 * SCALE, h * SCALE)
        self.animation_frame = 0
        self.animation_timer = 0
        self.animation_speed = 100
        
        self.cache = SpriteCache()
    
    def get_image(self):
        prefix = 'mario_big' if self.big else 'mario_small'
        suffix = 'stand'
        
        if self.dead:
            suffix = 'jump'
        elif self.winning:
            suffix = 'stand'
        elif not self.on_ground:
            suffix = 'jump'
        elif abs(self.vx) > 0.1:
            # Walking/running animation
            self.animation_timer += 1
            if self.animation_timer >= self.animation_speed // (max(abs(self.vx), 1) * 20):
                self.animation_timer = 0
                self.animation_frame += 1
            if self.animation_frame % 3 == 0:
                suffix = 'stand'
            else:
                suffix = 'walk1' if self.animation_frame % 3 == 1 else 'walk2'
        else:
            self.animation_frame = 0
            suffix = 'stand'
        
        key = prefix + '_' + suffix
        img = self.cache.get(key)
        if img is None:
            img = self.cache.get(prefix + '_stand')
        if img:
            if not self.facing_right:
                img = pygame.transform.flip(img, True, False)
        return img
    
    def update(self, dt, level):
        if self.dead:
            self.vy += GRAVITY * 0.5
            self.rect.y += self.vy
            return
        
        if self.winning:
            self.rect.x += 0.5
            return
        
        # Gravity
        self.vy += GRAVITY
        
        # Apply friction
        if self.on_ground:
            if self.vx > 0:
                self.vx = max(0, self.vx - FRICTION)
            elif self.vx < 0:
                self.vx = min(0, self.vx + FRICTION)
        else:
            if self.vx > 0:
                self.vx = max(0, self.vx - AIR_FRICTION)
            elif self.vx < 0:
                self.vx = min(0, self.vx + AIR_FRICTION)
        
        # Jump holding
        if self.jump_held and self.jump_timer < JUMP_HOLD_DURATION:
            self.vy += JUMP_HOLD_FORCE
            self.jump_timer += 16
        
        # Cap falling speed
        if self.vy > 15:
            self.vy = 15
        
        # X-axis movement with collision
        self.rect.x += self.vx
        self._check_collision_x(level)
        
        # Y-axis movement with collision
        self.rect.y += self.vy
        was_on_ground = self.on_ground
        self.on_ground = False
        self._check_collision_y(level)
        
        # Check if on ground
        check_rect = pygame.Rect(self.rect.x + 2, self.rect.bottom + 1, self.rect.w - 4, 2)
        tiles = level.get_tiles_in_rect(check_rect)
        for t in tiles:
            if t.rect.colliderect(check_rect):
                self.on_ground = True
                break
        
        # Reset jump when landing
        if self.on_ground and not was_on_ground:
            self.jumping = False
            self.jump_timer = 0
        
        # Fall death
        if self.rect.top > level.height * SCALED_TILE + 100:
            self.die()
        
        # Invincibility timer
        if self.invincible:
            self.invincible_timer -= 1
            if self.invincible_timer <= 0:
                self.invincible = False
    
    def _check_collision_x(self, level):
        tiles = level.get_tiles_in_rect(self.rect)
        for tile in tiles:
            if tile.rect.colliderect(self.rect):
                if self.vx > 0:
                    self.rect.right = tile.rect.left
                    self.vx = 0
                elif self.vx < 0:
                    self.rect.left = tile.rect.right
                    self.vx = 0
    
    def _check_collision_y(self, level):
        tiles = level.get_tiles_in_rect(self.rect)
        for tile in tiles:
            if tile.rect.colliderect(self.rect):
                if self.vy > 0:
                    self.rect.bottom = tile.rect.top
                    self.vy = 0
                    self.on_ground = True
                elif self.vy < 0:
                    # Hit block from below
                    self.rect.top = tile.rect.bottom
                    self.vy = 0
                    tile.bumped = True
                    tile.bump_timer = 20
                    
                    # Brick breaking for big Mario
                    if tile.type == TILE_BRICK and self.big:
                        tile.broken = True
                        # Play break effect
                    
                    # Question block handling
                    if tile.type == TILE_QUESTION_COIN:
                        self.coin_count += 1
                        self.score += 200
    
    def jump(self):
        if self.can_jump and not self.jumping:
            self.vy = JUMP_VELOCITY
            self.jumping = True
            self.jump_held = True
            self.jump_timer = 0
            self.on_ground = False
    
    def jump_release(self):
        self.jump_held = False
        if self.vy < MIN_JUMP_VELOCITY:
            self.vy = MIN_JUMP_VELOCITY
    
    def move_left(self):
        if self.running:
            self.vx = max(-MAX_RUN_SPEED, self.vx - RUNNING_ACCEL * 1.5)
        else:
            self.vx = max(-MAX_WALK_SPEED, self.vx - WALKING_ACCEL)
        self.facing_right = False
    
    def move_right(self):
        if self.running:
            self.vx = min(MAX_RUN_SPEED, self.vx + RUNNING_ACCEL * 1.5)
        else:
            self.vx = min(MAX_WALK_SPEED, self.vx + WALKING_ACCEL)
        self.facing_right = True
    
    def die(self):
        if self.invincible:
            return
        if self.big:
            # Shrink to small
            self.big = False
            self.invincible = True
            self.invincible_timer = 2000
            self.rect.h = 16 * SCALE
            self.rect.y += 16 * SCALE
            return
        if not self.dead:
            self.dead = True
            self.vy = -8
            self.can_jump = False
    
    def reset(self, x, y):
        self.x = x * SCALED_TILE
        self.y = y * SCALED_TILE
        self.rect.x = self.x
        self.rect.y = self.y
        self.vx = 0
        self.vy = 0
        self.dead = False
        self.big = False
        self.fire = False
        self.winning = False
        self.on_ground = False
        self.jumping = False
        self.jump_held = False
        self.can_jump = False
        self.invincible = False
    
    def render(self, screen, camera):
        if self.dead:
            # Flash slowly
            if self.invincible_timer % 100 < 50:
                return
        
        # Invincibility flash
        if self.invincible:
            if self.invincible_timer // 50 % 2 == 0:
                return
        
        img = self.get_image()
        if img:
            screen.blit(img, camera.apply(self.rect))
        else:
            # Fallback colored rectangle
            color = COLOR_RED
            if self.big:
                draw_rect = camera.apply(self.rect)
                pygame.draw.rect(screen, (255, 200, 150), (draw_rect.x, draw_rect.y, draw_rect.w, draw_rect.h // 2))
                pygame.draw.rect(screen, COLOR_RED, (draw_rect.x, draw_rect.y + draw_rect.h // 2, draw_rect.w, draw_rect.h // 2))
            else:
                pygame.draw.rect(screen, color, camera.apply(self.rect))
