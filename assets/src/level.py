import pygame
from platform import Platform, MovingPlatform
from enemy import Enemy, FlyingEnemy, GroundEnemy
from boss import Boss
from utils import SCREEN_WIDTH, SCREEN_HEIGHT, GREEN, BROWN, GRAY
import random

class Level:
    """Level class that manages platforms and enemy spawning"""
    def __init__(self, level_number=1):
        self.level_number = level_number
        self.platforms = pygame.sprite.Group()
        self.enemies_spawned = 0
        self.max_enemies = 15 + (level_number * 5)  # More enemies per level
        self.spawn_timer = 0
        self.spawn_delay = max(60 - (level_number * 5), 20)  # Faster spawning in later levels
        self.has_boss = False
        self.boss = None
        self.completed = False

        # Create platforms based on level
        self.create_platforms()

    def create_platforms(self):
        """Create platforms for the level"""
        # Ground platform
        self.platforms.add(Platform(0, SCREEN_HEIGHT - 50, SCREEN_WIDTH, 50, BROWN))

        if self.level_number == 1:
            # Simple level with a few platforms
            self.platforms.add(Platform(200, SCREEN_HEIGHT - 150, 150, 20, GREEN))
            self.platforms.add(Platform(450, SCREEN_HEIGHT - 250, 150, 20, GREEN))
            self.platforms.add(Platform(100, SCREEN_HEIGHT - 350, 150, 20, GREEN))
            self.platforms.add(Platform(500, SCREEN_HEIGHT - 400, 200, 20, GREEN))

        elif self.level_number == 2:
            # More complex with moving platforms
            self.platforms.add(Platform(150, SCREEN_HEIGHT - 150, 120, 20, GREEN))
            self.platforms.add(Platform(400, SCREEN_HEIGHT - 250, 120, 20, GREEN))
            self.platforms.add(Platform(200, SCREEN_HEIGHT - 350, 150, 20, GREEN))

            # Add moving platforms
            moving_plat1 = MovingPlatform(500, SCREEN_HEIGHT - 200, 100, 20,
                                         'horizontal', 150, 2, GRAY)
            moving_plat2 = MovingPlatform(300, SCREEN_HEIGHT - 400, 100, 20,
                                         'vertical', 100, 1, GRAY)
            self.platforms.add(moving_plat1, moving_plat2)

        elif self.level_number >= 3:
            # Advanced level with many platforms
            for i in range(6):
                x = random.randint(100, SCREEN_WIDTH - 200)
                y = SCREEN_HEIGHT - random.randint(150, 450)
                width = random.randint(80, 180)
                self.platforms.add(Platform(x, y, width, 20, GREEN))

            # Add some moving platforms
            for i in range(2):
                x = random.randint(100, SCREEN_WIDTH - 300)
                y = SCREEN_HEIGHT - random.randint(200, 400)
                direction = random.choice(['horizontal', 'vertical'])
                moving_plat = MovingPlatform(x, y, 100, 20, direction, 150, 2, GRAY)
                self.platforms.add(moving_plat)

    def spawn_enemy(self):
        """Spawn an enemy if it's time"""
        if self.enemies_spawned >= self.max_enemies:
            # Check if should spawn boss
            if not self.has_boss and self.level_number >= 2:
                return None  # Will spawn boss separately
            return None

        self.spawn_timer -= 1
        if self.spawn_timer <= 0:
            self.spawn_timer = self.spawn_delay
            self.enemies_spawned += 1

            # Spawn position (right side of screen)
            spawn_x = SCREEN_WIDTH + 50
            spawn_y = random.randint(100, SCREEN_HEIGHT - 200)

            # Choose enemy type based on level
            enemy_types = ["basic", "shooter", "fast"]
            if self.level_number >= 2:
                enemy_types.append("tank")

            # More variety in later levels
            if self.level_number >= 3:
                if random.random() < 0.3:
                    return FlyingEnemy(spawn_x, spawn_y)

            # Random ground or flying enemy
            if random.random() < 0.4:
                return GroundEnemy(spawn_x, spawn_y)
            else:
                enemy_type = random.choice(enemy_types)
                return Enemy(spawn_x, spawn_y, enemy_type)

        return None

    def spawn_boss(self):
        """Spawn boss for this level"""
        if not self.has_boss and self.level_number >= 2:
            self.has_boss = True
            boss_x = SCREEN_WIDTH - 200
            boss_y = SCREEN_HEIGHT // 2
            self.boss = Boss(boss_x, boss_y, self.level_number - 1)
            return self.boss
        return None

    def update(self):
        """Update level elements"""
        # Update moving platforms
        for platform in self.platforms:
            if isinstance(platform, MovingPlatform):
                platform.update()

    def is_complete(self):
        """Check if level is complete"""
        # Level is complete when all enemies spawned and boss is defeated (if exists)
        if self.enemies_spawned >= self.max_enemies:
            if self.has_boss:
                return self.boss is None or not self.boss.alive()
            return True
        return False
