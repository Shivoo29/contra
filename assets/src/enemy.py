import pygame
import random
from utils import (ENEMY_IMAGE_PATH, SCREEN_WIDTH, SCREEN_HEIGHT,
                   EXPLOSION_SOUND_PATH, RED, GREEN, BLUE, ORANGE)
from bullet import EnemyBullet
import math

class Enemy(pygame.sprite.Sprite):
    """Base enemy class"""
    def __init__(self, x, y, enemy_type="basic"):
        super().__init__()

        # Try to load enemy image
        try:
            self.original_image = pygame.image.load(ENEMY_IMAGE_PATH).convert_alpha()
            self.original_image = pygame.transform.scale(self.original_image, (40, 40))
        except:
            self.original_image = pygame.Surface((40, 40))
            self.original_image.fill(RED)

        self.image = self.original_image.copy()
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

        # Enemy type determines behavior
        self.enemy_type = enemy_type
        self.setup_type()

        # Movement
        self.velocity_x = self.base_speed_x
        self.velocity_y = self.base_speed_y

        # Combat
        self.max_health = self.base_health
        self.health = self.max_health
        self.damage = self.base_damage
        self.score_value = self.base_score

        # Shooting
        self.can_shoot = self.base_can_shoot
        self.shoot_cooldown = 0
        self.shoot_delay = random.randint(60, 180)  # 1-3 seconds

        # Animation
        self.animation_timer = 0
        self.animation_speed = 10

        # Sound
        try:
            self.explosion_sound = pygame.mixer.Sound(EXPLOSION_SOUND_PATH)
            self.explosion_sound.set_volume(0.2)
        except:
            self.explosion_sound = None

    def setup_type(self):
        """Setup enemy based on type"""
        if self.enemy_type == "basic":
            self.base_speed_x = -3
            self.base_speed_y = random.choice([-2, 2])
            self.base_health = 50
            self.base_damage = 20
            self.base_score = 100
            self.base_can_shoot = False

        elif self.enemy_type == "shooter":
            self.base_speed_x = -2
            self.base_speed_y = 0
            self.base_health = 75
            self.base_damage = 15
            self.base_score = 200
            self.base_can_shoot = True
            # Color shooter enemies differently
            self.original_image = pygame.Surface((40, 40))
            self.original_image.fill(BLUE)

        elif self.enemy_type == "fast":
            self.base_speed_x = -5
            self.base_speed_y = random.choice([-3, 3])
            self.base_health = 25
            self.base_damage = 15
            self.base_score = 150
            self.base_can_shoot = False
            # Color fast enemies differently
            self.original_image = pygame.Surface((30, 30))
            self.original_image.fill(GREEN)

        elif self.enemy_type == "tank":
            self.base_speed_x = -1
            self.base_speed_y = 0
            self.base_health = 150
            self.base_damage = 30
            self.base_score = 300
            self.base_can_shoot = True
            # Make tank enemies bigger
            self.original_image = pygame.Surface((60, 60))
            self.original_image.fill(ORANGE)

        else:
            # Default to basic
            self.base_speed_x = -3
            self.base_speed_y = 0
            self.base_health = 50
            self.base_damage = 20
            self.base_score = 100
            self.base_can_shoot = False

    def shoot(self, player_x, player_y):
        """Shoot at the player"""
        if self.can_shoot and self.shoot_cooldown <= 0:
            self.shoot_cooldown = self.shoot_delay
            return EnemyBullet(self.rect.centerx, self.rect.centery, player_x, player_y)
        return None

    def take_damage(self, damage):
        """Take damage and return True if killed"""
        self.health -= damage

        # Flash red when hit
        self.image.fill(RED, special_flags=pygame.BLEND_ADD)

        if self.health <= 0:
            if self.explosion_sound:
                self.explosion_sound.play()
            return True
        return False

    def update(self, player=None):
        """Update enemy position and behavior"""
        # Update movement
        self.rect.x += self.velocity_x
        self.rect.y += self.velocity_y

        # Bounce off top and bottom
        if self.rect.top < 0 or self.rect.bottom > SCREEN_HEIGHT:
            self.velocity_y *= -1

        # Update cooldowns
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

        # Update animation
        self.animation_timer += 1
        if self.animation_timer >= self.animation_speed:
            self.animation_timer = 0
            # Simple pulsing animation
            self.image = self.original_image.copy()

        # Remove if off screen
        if self.rect.right < 0:
            self.kill()

class FlyingEnemy(Enemy):
    """Enemy that flies in a sine wave pattern"""
    def __init__(self, x, y):
        super().__init__(x, y, "fast")
        self.wave_amplitude = 50
        self.wave_frequency = 0.05
        self.start_y = y
        self.distance_traveled = 0

    def update(self, player=None):
        """Update with sine wave movement"""
        self.rect.x += self.velocity_x
        self.distance_traveled += abs(self.velocity_x)

        # Sine wave vertical movement
        self.rect.y = self.start_y + math.sin(self.distance_traveled * self.wave_frequency) * self.wave_amplitude

        # Update cooldowns
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

        # Remove if off screen
        if self.rect.right < 0:
            self.kill()

class GroundEnemy(Enemy):
    """Enemy that walks on platforms"""
    def __init__(self, x, y):
        super().__init__(x, y, "basic")
        self.gravity = 0.8
        self.on_ground = False

    def update(self, player=None, platforms=None):
        """Update with gravity"""
        # Apply gravity
        self.velocity_y += self.gravity
        if self.velocity_y > 10:
            self.velocity_y = 10

        # Move
        self.rect.x += self.velocity_x
        self.rect.y += self.velocity_y

        # Platform collision
        if platforms:
            self.on_ground = False
            for platform in platforms:
                if self.rect.colliderect(platform.rect):
                    if self.velocity_y > 0:  # Falling
                        self.rect.bottom = platform.rect.top
                        self.velocity_y = 0
                        self.on_ground = True

        # Update cooldowns
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

        # Remove if off screen or fallen off
        if self.rect.right < 0 or self.rect.top > SCREEN_HEIGHT:
            self.kill()
