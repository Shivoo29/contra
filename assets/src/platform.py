import pygame
from utils import GREEN, BROWN, GRAY

class Platform(pygame.sprite.Sprite):
    """Platform class for creating solid ground"""
    def __init__(self, x, y, width, height, color=GREEN):
        super().__init__()
        self.image = pygame.Surface((width, height))
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

class MovingPlatform(Platform):
    """Moving platform that moves horizontally or vertically"""
    def __init__(self, x, y, width, height, direction, distance, speed, color=GRAY):
        super().__init__(x, y, width, height, color)
        self.start_pos = (x, y)
        self.direction = direction  # 'horizontal' or 'vertical'
        self.distance = distance
        self.speed = speed
        self.current_distance = 0
        self.moving_forward = True

    def update(self):
        """Update platform position"""
        if self.direction == 'horizontal':
            if self.moving_forward:
                self.rect.x += self.speed
                self.current_distance += self.speed
                if self.current_distance >= self.distance:
                    self.moving_forward = False
            else:
                self.rect.x -= self.speed
                self.current_distance -= self.speed
                if self.current_distance <= 0:
                    self.moving_forward = True

        elif self.direction == 'vertical':
            if self.moving_forward:
                self.rect.y += self.speed
                self.current_distance += self.speed
                if self.current_distance >= self.distance:
                    self.moving_forward = False
            else:
                self.rect.y -= self.speed
                self.current_distance -= self.speed
                if self.current_distance <= 0:
                    self.moving_forward = True
