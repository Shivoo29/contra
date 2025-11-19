import pygame
import random
import math
from utils import (SCREEN_WIDTH, SCREEN_HEIGHT, RED, ORANGE, EXPLOSION_SOUND_PATH)
from bullet import EnemyBullet

class Boss(pygame.sprite.Sprite):
    """Boss enemy with multiple attack patterns"""
    def __init__(self, x, y, boss_type=1):
        super().__init__()

        self.boss_type = boss_type

        # Create large boss sprite
        size = 120 if boss_type == 1 else 150
        self.original_image = pygame.Surface((size, size))
        self.original_image.fill(ORANGE)

        # Draw some details
        pygame.draw.rect(self.original_image, RED, (10, 10, size-20, size-20), 3)
        pygame.draw.circle(self.original_image, RED, (size//2, size//2), size//4)

        self.image = self.original_image.copy()
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

        # Boss stats
        if boss_type == 1:
            self.max_health = 1000
            self.damage = 25
            self.score_value = 5000
        else:
            self.max_health = 2000
            self.damage = 35
            self.score_value = 10000

        self.health = self.max_health

        # Movement pattern
        self.center_x = x
        self.center_y = SCREEN_HEIGHT // 2
        self.movement_radius = 100
        self.movement_angle = 0
        self.movement_speed = 0.02

        # Attack patterns
        self.attack_timer = 0
        self.attack_cooldown = 120  # 2 seconds
        self.current_pattern = 0
        self.pattern_duration = 300  # 5 seconds per pattern

        # Sound
        try:
            self.explosion_sound = pygame.mixer.Sound(EXPLOSION_SOUND_PATH)
            self.explosion_sound.set_volume(0.3)
        except:
            self.explosion_sound = None

        # Damage flash
        self.damage_flash_timer = 0

        # Health bar
        self.health_bar_width = size
        self.health_bar_height = 10

    def take_damage(self, damage):
        """Take damage and return True if killed"""
        self.health -= damage
        self.damage_flash_timer = 10

        if self.health <= 0:
            if self.explosion_sound:
                self.explosion_sound.play()
            return True
        return False

    def attack_pattern_1(self, player_x, player_y):
        """Shoot bullets in a circle pattern"""
        bullets = []
        if self.attack_timer <= 0:
            # Shoot 8 bullets in all directions
            for i in range(8):
                angle = (i / 8.0) * 2 * math.pi
                dx = math.cos(angle)
                dy = math.sin(angle)
                bullet = EnemyBullet(self.rect.centerx, self.rect.centery, 0, 0)
                bullet.velocity_x = dx * 8
                bullet.velocity_y = dy * 8
                bullets.append(bullet)
            self.attack_timer = self.attack_cooldown
        return bullets

    def attack_pattern_2(self, player_x, player_y):
        """Shoot targeted bullets at player"""
        bullets = []
        if self.attack_timer <= 0:
            # Shoot 3 bullets aimed at player
            for i in range(3):
                bullet = EnemyBullet(self.rect.centerx, self.rect.centery,
                                   player_x + random.randint(-50, 50),
                                   player_y + random.randint(-50, 50))
                bullets.append(bullet)
            self.attack_timer = self.attack_cooldown // 2  # Faster for this pattern
        return bullets

    def attack_pattern_3(self, player_x, player_y):
        """Shoot a spiral pattern"""
        bullets = []
        if self.attack_timer <= 0:
            # Shoot bullets in a rotating pattern
            angle = (self.movement_angle * 5) % (2 * math.pi)
            for i in range(4):
                current_angle = angle + (i * math.pi / 2)
                dx = math.cos(current_angle)
                dy = math.sin(current_angle)
                bullet = EnemyBullet(self.rect.centerx, self.rect.centery, 0, 0)
                bullet.velocity_x = dx * 6
                bullet.velocity_y = dy * 6
                bullets.append(bullet)
            self.attack_timer = 15  # Very fast for spiral
        return bullets

    def update(self, player_x=None, player_y=None):
        """Update boss behavior"""
        # Circular movement
        self.movement_angle += self.movement_speed
        self.rect.x = self.center_x + math.cos(self.movement_angle) * self.movement_radius
        self.rect.y = self.center_y + math.sin(self.movement_angle) * self.movement_radius

        # Keep on screen
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
        if self.rect.left < SCREEN_WIDTH // 2:
            self.rect.left = SCREEN_WIDTH // 2

        # Update timers
        if self.attack_timer > 0:
            self.attack_timer -= 1

        # Change attack pattern
        self.pattern_duration -= 1
        if self.pattern_duration <= 0:
            self.current_pattern = (self.current_pattern + 1) % 3
            self.pattern_duration = 300

        # Damage flash
        if self.damage_flash_timer > 0:
            self.damage_flash_timer -= 1
            self.image = self.original_image.copy()
            self.image.fill((255, 255, 255), special_flags=pygame.BLEND_ADD)
        else:
            self.image = self.original_image.copy()

    def get_attack_bullets(self, player_x, player_y):
        """Get bullets for current attack pattern"""
        if self.current_pattern == 0:
            return self.attack_pattern_1(player_x, player_y)
        elif self.current_pattern == 1:
            return self.attack_pattern_2(player_x, player_y)
        else:
            return self.attack_pattern_3(player_x, player_y)

    def draw_health_bar(self, screen):
        """Draw health bar above boss"""
        # Background
        bar_x = self.rect.centerx - self.health_bar_width // 2
        bar_y = self.rect.top - 20
        pygame.draw.rect(screen, (50, 50, 50),
                        (bar_x, bar_y, self.health_bar_width, self.health_bar_height))

        # Health
        health_width = int((self.health / self.max_health) * self.health_bar_width)
        if self.health > self.max_health * 0.5:
            color = GREEN
        elif self.health > self.max_health * 0.25:
            color = YELLOW
        else:
            color = RED

        from utils import GREEN, YELLOW
        pygame.draw.rect(screen, color,
                        (bar_x, bar_y, health_width, self.health_bar_height))

        # Border
        pygame.draw.rect(screen, WHITE,
                        (bar_x, bar_y, self.health_bar_width, self.health_bar_height), 2)

from utils import WHITE, GREEN, YELLOW
