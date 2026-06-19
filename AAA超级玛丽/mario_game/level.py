
import pygame
import os
import json
from constants import *

class Tile:
    def __init__(self, x, y, tile_type, tile_size=SCALED_TILE):
        self.x = x
        self.y = y
        self.type = tile_type
        self.rect = pygame.Rect(x, y, tile_size, tile_size)
        self.bumped = False
        self.bump_timer = 0
        self.bump_offset = 0
        self.used = False
        self.broken = False
    
    def update(self):
        if self.bumped:
            self.bump_timer -= 1
            if self.bump_timer > 10:
                self.bump_offset = -5
            elif self.bump_timer > 0:
                self.bump_offset = 0
            else:
                self.bumped = False
                self.bump_offset = 0
                if self.type in (TILE_QUESTION_COIN, TILE_QUESTION_MUSHROOM):
                    self.used = True
                self.type = TILE_USED

class Level:
    def __init__(self):
        self.tiles = {}  # (col, row) -> Tile
        self.width = 0
        self.height = 0
        self.enemies = []
        self.powerups = []
        self.coins = []
        self.bricks_alive = []
        self.flagpole = None
        self.castle = None
        self.player_start = None
        self.ground_tiles = []
        self.pipe_tiles = []
        self.platforms = []
        self.load()
    
    def load(self):
        map_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps', 'level1.txt')
        enemies_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps', 'enemies.json')
        
        with open(map_path, 'r') as f:
            lines = f.read().splitlines()
        
        self.height = len(lines)
        self.width = max(len(line) for line in lines) if lines else 0
        
        for row, line in enumerate(lines):
            for col, char in enumerate(line):
                if char == TILE_SKY:
                    continue
                
                x = col * SCALED_TILE
                y = row * SCALED_TILE
                tile = Tile(x, y, char)
                key = (col, row)
                self.tiles[key] = tile
                
                if char == TILE_GROUND:
                    self.ground_tiles.append(tile)
                    self.platforms.append(tile.rect)
                elif char == TILE_BRICK:
                    self.bricks_alive.append(tile)
                    self.platforms.append(tile.rect)
                elif char in (TILE_QUESTION_COIN, TILE_QUESTION_MUSHROOM):
                    self.platforms.append(tile.rect)
                elif char in (TILE_PIPE_TL, TILE_PIPE_TR, TILE_PIPE_BL, TILE_PIPE_BR):
                    self.pipe_tiles.append(tile)
                    self.platforms.append(tile.rect)
                elif char in (TILE_FLAGPOLE, TILE_FLAGPOLE_BODY):
                    if self.flagpole is None:
                        self.flagpole = tile
        
        # Load enemies
        if os.path.exists(enemies_path):
            with open(enemies_path, 'r') as f:
                enemies_data = json.load(f)
                self.enemies = enemies_data
    
    def get_tile_at(self, col, row):
        return self.tiles.get((col, row))
    
    def get_tiles_in_rect(self, rect):
        start_col = max(0, rect.left // SCALED_TILE)
        end_col = min(self.width, rect.right // SCALED_TILE + 1)
        start_row = max(0, rect.top // SCALED_TILE)
        end_row = min(self.height, rect.bottom // SCALED_TILE + 1)
        
        tiles = []
        for col in range(start_col, end_col):
            for row in range(start_row, end_row):
                tile = self.get_tile_at(col, row)
                if tile and not tile.broken:
                    tiles.append(tile)
        return tiles
    
    def check_collision_x(self, rect, vx):
        tiles = self.get_tiles_in_rect(rect)
        for tile in tiles:
            if tile.rect.colliderect(rect):
                if vx > 0:
                    rect.right = tile.rect.left
                elif vx < 0:
                    rect.left = tile.rect.right
                return tile
        return None
    
    def check_collision_y(self, rect, vy):
        tiles = self.get_tiles_in_rect(rect)
        hit_tile = None
        for tile in tiles:
            if tile.rect.colliderect(rect):
                if vy > 0:
                    rect.bottom = tile.rect.top
                    hit_tile = tile
                elif vy < 0:
                    rect.top = tile.rect.bottom
                    if tile.type in (TILE_BRICK, TILE_QUESTION_COIN, TILE_QUESTION_MUSHROOM):
                        tile.bumped = True
                        tile.bump_timer = 20
        return hit_tile
    
    def is_on_ground(self, rect):
        check_rect = pygame.Rect(rect.x, rect.bottom + 1, rect.w, 1)
        tiles = self.get_tiles_in_rect(check_rect)
        return any(t.rect.colliderect(check_rect) for t in tiles)
    
    def update(self):
        for tile in list(self.tiles.values()):
            tile.update()
    
    def render_background(self, screen, camera):
        screen.fill(COLOR_SKY)
        # Draw simple distant hills
        from sprites import SpriteCache
        cache = SpriteCache()
        hill = cache.get_scaled('hill', SCALE)
        if hill:
            for hx in range(-80, self.width * SCALED_TILE, 80 * SCALE):
                screen.blit(hill, (camera.apply_x(hx), camera.apply_y(12 * SCALED_TILE - 32 * SCALE)))
        
        # Draw clouds
        cloud = cache.get_scaled('cloud', SCALE)
        if cloud:
            for cx, cy in [(20, 2), (80, 3), (140, 2), (180, 4)]:
                screen.blit(cloud, (camera.apply_x(cx * SCALED_TILE), camera.apply_y(cy * SCALED_TILE)))
        
        # Draw bushes
        bush = cache.get_scaled('bush', SCALE)
        if bush:
            for bx in [2, 50, 100, 150]:
                screen.blit(bush, (camera.apply_x(bx * SCALED_TILE), camera.apply_y(11 * SCALED_TILE - 8 * SCALE)))
    
    def render_tiles(self, screen, camera):
        from sprites import SpriteCache
        cache = SpriteCache()
        
        sprite_map = {
            TILE_GROUND: 'ground',
            TILE_GROUND_FILL: 'ground',
            TILE_BRICK: 'brick',
            TILE_QUESTION_COIN: 'question',
            TILE_QUESTION_MUSHROOM: 'question',
            TILE_USED: 'used',
            TILE_PIPE_TL: 'pipe_tl',
            TILE_PIPE_TR: 'pipe_tr',
            TILE_PIPE_BL: 'pipe_bl',
            TILE_PIPE_BR: 'pipe_br',
            TILE_FLAGPOLE: 'flagpole',
            TILE_FLAGPOLE_BODY: 'flagpole',
            TILE_CASTLE: 'castle',
        }
        
        vis_rect = camera.get_visible_rect()
        
        for key, tile in self.tiles.items():
            if tile.broken:
                continue
            if not tile.rect.colliderect(vis_rect):
                continue
            
            sprite_name = sprite_map.get(tile.type)
            if sprite_name:
                sprite = cache.get_scaled(sprite_name, SCALE)
                if sprite is None:
                    sprite = cache.get(sprite_name)
                    if sprite:
                        sprite = pygame.transform.scale(sprite, (sprite.get_width() * SCALE, sprite.get_height() * SCALE))
                
                if sprite:
                    draw_y = tile.y + tile.bump_offset
                    screen.blit(sprite, (camera.apply_x(tile.x), camera.apply_y(draw_y)))
                else:
                    # Fallback colored rect
                    color_map = {
                        TILE_GROUND: COLOR_BROWN,
                        TILE_GROUND_FILL: (100, 60, 20),
                        TILE_BRICK: COLOR_BRICK,
                        TILE_QUESTION_COIN: COLOR_QUESTION,
                        TILE_QUESTION_MUSHROOM: COLOR_QUESTION,
                        TILE_USED: (120, 80, 40),
                        TILE_PIPE_TL: COLOR_GREEN,
                        TILE_PIPE_TR: COLOR_GREEN,
                        TILE_PIPE_BL: (0, 160, 70),
                        TILE_PIPE_BR: (0, 160, 70),
                        TILE_FLAGPOLE: (180, 180, 180),
                        TILE_FLAGPOLE_BODY: (180, 180, 180),
                        TILE_CASTLE: (200, 180, 150),
                    }
                    color = color_map.get(tile.type, (255, 0, 255))
                    draw_rect = camera.apply(tile.rect)
                    draw_rect.y += tile.bump_offset
                    pygame.draw.rect(screen, color, draw_rect)
        
        # Render flag at top of flagpole
        flag_top = cache.get_scaled('flag_top', SCALE)
        if flag_top and 'F' in [t.type for t in list(self.tiles.values())]:
            # Find the flagpole top
            for key, tile in self.tiles.items():
                if tile.type == TILE_FLAGPOLE:
                    screen.blit(flag_top, (camera.apply_x(tile.x - 8), camera.apply_y(tile.y)))
                    break
        
        # Render castle
        castle_sprite = cache.get_scaled('castle', SCALE)
        if castle_sprite:
            for key, tile in self.tiles.items():
                if tile.type == TILE_CASTLE:
                    screen.blit(castle_sprite, (camera.apply_x(tile.x), camera.apply_y(tile.y - SCALED_TILE * 2)))
                    break
