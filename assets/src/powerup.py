import pygame
import random
from utils import (POWERUP_SPREAD, POWERUP_RAPID, POWERUP_LASER, POWERUP_HEALTH,
                   YELLOW, GREEN, BLUE, RED, SCREEN_HEIGHT)

class PowerUp(pygame.sprite.Sprite):
    """Power-up that the player can collect"""
    def __init__(self, x, y, powerup_type=None):
        super().__init__()

        # Random power-up type if not specified
        if powerup_type is None:
            powerup_type = random.choice([POWERUP_SPREAD, POWERUP_RAPID,
                                         POWERUP_LASER, POWERUP_HEALTH])

        self.powerup_type = powerup_type

        # Create image based on type
        self.image = pygame.Surface((30, 30))

        if powerup_type == POWERUP_SPREAD:
            self.image.fill(YELLOW)
            self.draw_symbol("S")
        elif powerup_type == POWERUP_RAPID:
            self.image.fill(BLUE)
            self.draw_symbol("R")
        elif powerup_type == POWERUP_LASER:
            self.image.fill((255, 0, 255))  # Purple
            self.draw_symbol("L")
        elif powerup_type == POWERUP_HEALTH:
            self.image.fill(GREEN)
            self.draw_symbol("H")

        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

        # Movement - slow fall
        self.velocity_y = 2
        self.velocity_x = -1

        # Lifetime
        self.lifetime = 600  # 10 seconds at 60 FPS
        self.blink_timer = 0

    def draw_symbol(self, letter):
        """Draw a letter on the powerup"""
        font = pygame.font.Font(None, 24)
        text = font.render(letter, True, (0, 0, 0))
        text_rect = text.get_rect(center=(15, 15))
        self.image.blit(text, text_rect)

    def update(self):
        """Update powerup position"""
        # Move
        self.rect.y += self.velocity_y
        self.rect.x += self.velocity_x

        # Update lifetime
        self.lifetime -= 1

        # Blink when about to expire
        if self.lifetime < 180:  # Last 3 seconds
            self.blink_timer += 1
            if (self.blink_timer // 10) % 2 == 0:
                self.image.set_alpha(128)
            else:
                self.image.set_alpha(255)

        # Remove if expired or off screen
        if self.lifetime <= 0 or self.rect.top > SCREEN_HEIGHT or self.rect.right < 0:
            self.kill()
