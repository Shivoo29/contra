import os
import pygame

# Get the base directory of the project
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Define paths for assets
IMAGES_DIR = os.path.join(BASE_DIR, 'images')
SOUNDS_DIR = os.path.join(BASE_DIR, 'sounds')
FONTS_DIR = os.path.join(BASE_DIR, 'fonts')

# Image paths
PLAYER_IMAGE_PATH = os.path.join(IMAGES_DIR, 'player.png')
ENEMY_IMAGE_PATH = os.path.join(IMAGES_DIR, 'enemy1.png')
BULLET_IMAGE_PATH = os.path.join(IMAGES_DIR, 'bullet.png')

# Sound paths
SHOOT_SOUND_PATH = os.path.join(SOUNDS_DIR, 'shoot.wav')
EXPLOSION_SOUND_PATH = os.path.join(SOUNDS_DIR, 'explosion.wav')

# Font paths
RETRO_FONT_PATH = os.path.join(FONTS_DIR, 'retro.ttf')

# Game constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Physics constants
GRAVITY = 0.8
JUMP_STRENGTH = -15
PLAYER_SPEED = 5
PLAYER_MAX_FALL_SPEED = 20

# Player constants
PLAYER_LIVES = 3
PLAYER_MAX_HEALTH = 100

# Bullet constants
BULLET_SPEED = 15
BULLET_DAMAGE = 25

# Enemy constants
ENEMY_SPAWN_RATE = 120  # frames between spawns
ENEMY_SPEED_MIN = 2
ENEMY_SPEED_MAX = 4

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)
BROWN = (139, 69, 19)
ORANGE = (255, 165, 0)

# Game states
STATE_MENU = "menu"
STATE_PLAYING = "playing"
STATE_PAUSED = "paused"
STATE_GAME_OVER = "game_over"
STATE_VICTORY = "victory"

# Power-up types
POWERUP_SPREAD = "spread"
POWERUP_RAPID = "rapid"
POWERUP_LASER = "laser"
POWERUP_HEALTH = "health"
