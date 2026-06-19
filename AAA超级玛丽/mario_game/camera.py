
import pygame
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, SCALED_TILE

class Camera:
    def __init__(self, level_width, level_height):
        self.x = 0
        self.y = 0
        self.width = SCREEN_WIDTH
        self.height = SCREEN_HEIGHT
        self.level_width = level_width * SCALED_TILE
        self.level_height = level_height * SCALED_TILE
        self.max_x = self.level_width - self.width
        self.max_y = max(0, self.level_height - self.height)
        self.dead_zone = SCREEN_WIDTH // 3  # Mario at 1/3 from left triggers scroll
    
    def update(self, target):
        target_x = target.rect.centerx
        target_vx = target.vx
        
        # Only scroll when Mario moves right past the dead zone
        if target_x > self.x + self.dead_zone and target_vx > 0:
            scroll = target_x - (self.x + self.dead_zone)
            self.x += scroll
        
        # Also scroll if Mario is too far left
        if target_x < self.x + self.width // 4:
            self.x += target_x - (self.x + self.width // 4)
        
        # Clamp camera - CANNOT scroll left past start
        self.x = max(0, self.x)
        self.x = min(self.max_x, self.x)
        
        # Vertical follow
        if target.rect.centery < self.y + self.height // 3:
            self.y = max(0, target.rect.centery - self.height // 3)
        if target.rect.centery > self.y + self.height * 2 // 3:
            self.y = min(self.max_y, target.rect.centery - self.height * 2 // 3)
        self.y = max(0, min(self.y, self.max_y))
    
    def apply(self, rect):
        return pygame.Rect(rect.x - self.x, rect.y - self.y, rect.w, rect.h)
    
    def apply_x(self, x):
        return x - self.x
    
    def apply_y(self, y):
        return y - self.y
    
    def get_visible_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def reset(self):
        self.x = 0
        self.y = 0
