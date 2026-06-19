# Sprite loading and caching system
import pygame
import os

SPRITE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'game_data')

class SpriteCache:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._cache = {}
            cls._instance._load_all()
        return cls._instance
    
    def _load_all(self):
        sprite_files = {
            'ground': 'ground.png',
            'brick': 'brick.png', 
            'question': 'question.png',
            'used': 'used.png',
            'pipe_tl': 'pipe_tl.png',
            'pipe_tr': 'pipe_tr.png',
            'pipe_bl': 'pipe_bl.png',
            'pipe_br': 'pipe_br.png',
            'mario_small_stand': 'mario_small_stand.png',
            'mario_small_walk1': 'mario_small_walk1.png',
            'mario_small_walk2': 'mario_small_walk2.png',
            'mario_small_jump': 'mario_small_jump.png',
            'mario_big_stand': 'mario_big_stand.png',
            'mario_big_walk1': 'mario_big_walk1.png',
            'mario_big_walk2': 'mario_big_walk2.png',
            'mario_big_jump': 'mario_big_jump.png',
            'goomba': 'goomba.png',
            'goomba_squish': 'goomba_squish.png',
            'koopa': 'koopa.png',
            'koopa_shell': 'koopa_shell.png',
            'mushroom': 'mushroom.png',
            'flower': 'flower.png',
            'star': 'star.png',
            'coin': 'coin.png',
            'cloud': 'cloud.png',
            'bush': 'bush.png',
            'hill': 'hill.png',
            'flagpole': 'flagpole.png',
            'flag_top': 'flag_top.png',
            'castle': 'castle.png',
        }
        for name, filename in sprite_files.items():
            path = os.path.join(SPRITE_DIR, filename)
            if os.path.exists(path):
                self._cache[name] = pygame.image.load(path).convert_alpha()
    
    def get(self, name):
        return self._cache.get(name)
    
    def get_scaled(self, name, scale):
        spr = self.get(name)
        if spr:
            w, h = spr.get_width(), spr.get_height()
            return pygame.transform.scale(spr, (w * scale, h * scale))
        return None
