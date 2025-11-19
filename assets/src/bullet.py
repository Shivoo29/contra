import pygame
from utils import BULLET_SPEED, BULLET_DAMAGE, BULLET_IMAGE_PATH, YELLOW, SCREEN_WIDTH, SCREEN_HEIGHT
import math

class Bullet(pygame.sprite.Sprite):
    """Bullet class for player and enemy projectiles"""
    def __init__(self, x, y, direction_x, direction_y, is_enemy=False):
        super().__init__()

        # Try to load bullet image, fall back to simple shape
        try:
            self.original_image = pygame.image.load(BULLET_IMAGE_PATH).convert_alpha()
            self.original_image = pygame.transform.scale(self.original_image, (8, 8))
        except:
            self.original_image = pygame.Surface((8, 8))
            if is_enemy:
                self.original_image.fill((255, 0, 0))  # Red for enemy bullets
            else:
                self.original_image.fill(YELLOW)  # Yellow for player bullets

        # Rotate bullet to face movement direction
        angle = math.degrees(math.atan2(-direction_y, direction_x))
        self.image = pygame.transform.rotate(self.original_image, angle)

        self.rect = self.image.get_rect(center=(x, y))

        # Movement
        self.velocity_x = direction_x * BULLET_SPEED
        self.velocity_y = direction_y * BULLET_SPEED

        # Properties
        self.damage = BULLET_DAMAGE
        self.is_enemy = is_enemy
        self.penetrating = False  # Can pass through enemies

    def update(self):
        """Update bullet position"""
        self.rect.x += self.velocity_x
        self.rect.y += self.velocity_y

        # Remove bullet if off screen
        if (self.rect.right < 0 or self.rect.left > SCREEN_WIDTH or
            self.rect.bottom < 0 or self.rect.top > SCREEN_HEIGHT):
            self.kill()

class EnemyBullet(Bullet):
    """Enemy bullet that moves towards player"""
    def __init__(self, x, y, target_x, target_y):
        # Calculate direction to player
        dx = target_x - x
        dy = target_y - y
        distance = math.sqrt(dx*dx + dy*dy)

        if distance > 0:
            dx /= distance
            dy /= distance

        super().__init__(x, y, dx, dy, is_enemy=True)
        self.damage = 15  # Less damage than player bullets
