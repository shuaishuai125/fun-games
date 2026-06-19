# ============================================================
# SUPER MARIO BROS - World 1-1 - Game Constants
# Faithfully reconstructed from Mario-Level-1 / PythonSuperMario
# ============================================================

import pygame

# Display
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
TILE_SIZE = 16      # Internal tile size in pixels
SCALE = 3           # Render scale factor
SCALED_TILE = TILE_SIZE * SCALE  # 48 pixels on screen

# Physics - Scaled from Mario-Level-1 values for 3x tile size
# Original values were for 16-pixel tiles; multiply by SCALE for consistency
WALKING_ACCEL = 0.15 * SCALE     # 0.45
RUNNING_ACCEL = 0.25 * SCALE     # 0.75
SMALL_TURN_AROUND_FRICTION = 0.5 * SCALE  # 1.5
MAX_WALK_SPEED = 3.0 * SCALE     # 9.0
MAX_RUN_SPEED = 5.5 * SCALE      # 16.5
GRAVITY = 0.45 * SCALE           # 1.35
JUMP_VELOCITY = -10.0 * SCALE    # -30.0
JUMP_HOLD_FORCE = -0.35 * SCALE  # -1.05
JUMP_HOLD_DURATION = 200
MIN_JUMP_VELOCITY = -6.0 * SCALE # -18.0
FRICTION = 0.20 * SCALE          # 0.60
AIR_FRICTION = 0.10 * SCALE      # 0.30

# Enemy speeds
ENEMY_SPEED = 1.0 * SCALE        # 3.0
GOOMBA_SPEED = 0.8 * SCALE       # 2.4
KOOPA_SPEED = 1.2 * SCALE        # 3.6
SHELL_SPEED = 4.0 * SCALE        # 12.0

# Colors
COLOR_SKY = (92, 148, 252)
COLOR_GREEN = (0, 200, 80)
COLOR_BROWN = (132, 88, 40)
COLOR_BRICK = (180, 100, 44)
COLOR_QUESTION = (200, 164, 44)
COLOR_WHITE = (255, 255, 255)
COLOR_BLACK = (0, 0, 0)
COLOR_RED = (200, 50, 50)

# Game states
STATE_INTRO = 0
STATE_PLAYING = 1
STATE_DEAD = 2
STATE_GAME_OVER = 3
STATE_WIN = 4

# Tile types
TILE_SKY = '.'
TILE_GROUND = 'G'
TILE_GROUND_FILL = 'g'
TILE_BRICK = 'B'
TILE_QUESTION_COIN = 'Q'
TILE_QUESTION_MUSHROOM = 'q'
TILE_USED = '-'
TILE_PIPE_TL = 'P'
TILE_PIPE_TR = 'p'
TILE_PIPE_BL = '['
TILE_PIPE_BR = ']'
TILE_FLAGPOLE = 'F'
TILE_FLAGPOLE_BODY = 'f'
TILE_CASTLE = 'C'
TILE_INVISIBLE = '#'
