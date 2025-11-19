import pygame
from utils import (PLAYER_IMAGE_PATH, PLAYER_SPEED, GRAVITY, JUMP_STRENGTH,
                   PLAYER_MAX_FALL_SPEED, PLAYER_MAX_HEALTH, SCREEN_WIDTH, SCREEN_HEIGHT,
                   SHOOT_SOUND_PATH, POWERUP_SPREAD, POWERUP_RAPID, POWERUP_LASER)
from bullet import Bullet
import math

class Player(pygame.sprite.Sprite):
    def __init__(self, screen_width, screen_height):
        super().__init__()
        self.original_image = pygame.image.load(PLAYER_IMAGE_PATH).convert_alpha()
        self.image = self.original_image.copy()
        self.rect = self.image.get_rect()
        self.rect.x = 100
        self.rect.y = screen_height - 150

        # Movement
        self.velocity_x = 0
        self.velocity_y = 0
        self.on_ground = False
        self.facing_right = True

        # Combat
        self.health = PLAYER_MAX_HEALTH
        self.max_health = PLAYER_MAX_HEALTH
        self.lives = 3
        self.invincible = False
        self.invincible_timer = 0
        self.invincible_duration = 120  # 2 seconds at 60 FPS

        # Shooting
        self.shoot_cooldown = 0
        self.shoot_delay = 10  # frames between shots
        self.weapon_type = "normal"
        self.weapon_timer = 0
        self.weapon_duration = 600  # 10 seconds

        # Direction for 8-directional shooting
        self.shoot_direction = (1, 0)  # right by default

        # Screen bounds
        self.screen_width = screen_width
        self.screen_height = screen_height

        # Sound
        try:
            self.shoot_sound = pygame.mixer.Sound(SHOOT_SOUND_PATH)
            self.shoot_sound.set_volume(0.3)
        except:
            self.shoot_sound = None

        # Score
        self.score = 0

    def handle_input(self, keys):
        """Handle player input for movement and shooting direction"""
        # Horizontal movement
        self.velocity_x = 0
        if keys[pygame.K_LEFT]:
            self.velocity_x = -PLAYER_SPEED
            self.facing_right = False
        if keys[pygame.K_RIGHT]:
            self.velocity_x = PLAYER_SPEED
            self.facing_right = True

        # Jumping
        if keys[pygame.K_SPACE] and self.on_ground:
            self.velocity_y = JUMP_STRENGTH
            self.on_ground = False

        # Determine shooting direction based on arrow keys
        dx, dy = 0, 0
        if keys[pygame.K_UP]:
            dy = -1
        if keys[pygame.K_DOWN] and not self.on_ground:
            dy = 1

        # Horizontal aiming
        if self.facing_right:
            dx = 1
        else:
            dx = -1

        # Normalize diagonal directions
        if dx != 0 and dy != 0:
            length = math.sqrt(dx*dx + dy*dy)
            dx /= length
            dy /= length

        self.shoot_direction = (dx, dy)

    def shoot(self):
        """Create bullets based on weapon type"""
        bullets = []

        if self.shoot_cooldown <= 0:
            # Calculate bullet starting position
            center_x = self.rect.centerx
            center_y = self.rect.centery

            if self.weapon_type == POWERUP_SPREAD:
                # Spread shot - 5 bullets in a fan pattern
                angles = [-30, -15, 0, 15, 30]
                base_angle = math.atan2(self.shoot_direction[1], self.shoot_direction[0])

                for angle_offset in angles:
                    angle_rad = base_angle + math.radians(angle_offset)
                    dx = math.cos(angle_rad)
                    dy = math.sin(angle_rad)
                    bullets.append(Bullet(center_x, center_y, dx, dy))

                self.shoot_cooldown = self.shoot_delay * 2

            elif self.weapon_type == POWERUP_RAPID:
                # Rapid fire - normal bullet but faster cooldown
                bullets.append(Bullet(center_x, center_y,
                                    self.shoot_direction[0],
                                    self.shoot_direction[1]))
                self.shoot_cooldown = self.shoot_delay // 2

            elif self.weapon_type == POWERUP_LASER:
                # Laser - penetrating bullet
                bullet = Bullet(center_x, center_y,
                              self.shoot_direction[0],
                              self.shoot_direction[1])
                bullet.penetrating = True
                bullet.damage = 50
                bullets.append(bullet)
                self.shoot_cooldown = self.shoot_delay

            else:
                # Normal shot
                bullets.append(Bullet(center_x, center_y,
                                    self.shoot_direction[0],
                                    self.shoot_direction[1]))
                self.shoot_cooldown = self.shoot_delay

            # Play sound
            if self.shoot_sound:
                self.shoot_sound.play()

        return bullets

    def apply_gravity(self):
        """Apply gravity to the player"""
        self.velocity_y += GRAVITY
        if self.velocity_y > PLAYER_MAX_FALL_SPEED:
            self.velocity_y = PLAYER_MAX_FALL_SPEED

    def update_position(self, platforms):
        """Update player position with collision detection"""
        # Apply horizontal movement
        self.rect.x += self.velocity_x

        # Check horizontal collisions
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.velocity_x > 0:  # Moving right
                    self.rect.right = platform.rect.left
                elif self.velocity_x < 0:  # Moving left
                    self.rect.left = platform.rect.right

        # Apply vertical movement
        self.rect.y += self.velocity_y
        self.on_ground = False

        # Check vertical collisions
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.velocity_y > 0:  # Falling
                    self.rect.bottom = platform.rect.top
                    self.velocity_y = 0
                    self.on_ground = True
                elif self.velocity_y < 0:  # Jumping
                    self.rect.top = platform.rect.bottom
                    self.velocity_y = 0

        # Keep player on screen
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > self.screen_width:
            self.rect.right = self.screen_width
        if self.rect.top < 0:
            self.rect.top = 0

        # Death by falling
        if self.rect.top > self.screen_height:
            self.take_damage(self.health)

    def take_damage(self, damage):
        """Take damage if not invincible"""
        if not self.invincible:
            self.health -= damage
            if self.health <= 0:
                self.health = 0
                self.die()
            else:
                self.invincible = True
                self.invincible_timer = self.invincible_duration

    def die(self):
        """Handle player death"""
        self.lives -= 1
        if self.lives > 0:
            self.health = self.max_health
            self.rect.x = 100
            self.rect.y = self.screen_height - 150
            self.velocity_x = 0
            self.velocity_y = 0
            self.invincible = True
            self.invincible_timer = self.invincible_duration * 2

    def add_powerup(self, powerup_type):
        """Add a power-up to the player"""
        if powerup_type in [POWERUP_SPREAD, POWERUP_RAPID, POWERUP_LASER]:
            self.weapon_type = powerup_type
            self.weapon_timer = self.weapon_duration
        elif powerup_type == "health":
            self.health = min(self.health + 50, self.max_health)

    def update(self, platforms):
        """Update player state"""
        # Update cooldowns
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

        # Update weapon timer
        if self.weapon_timer > 0:
            self.weapon_timer -= 1
        else:
            self.weapon_type = "normal"

        # Update invincibility
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
        else:
            self.invincible = False

        # Apply physics
        self.apply_gravity()
        self.update_position(platforms)

        # Update sprite facing direction
        if not self.facing_right:
            self.image = pygame.transform.flip(self.original_image, True, False)
        else:
            self.image = self.original_image.copy()

        # Flicker when invincible
        if self.invincible and (self.invincible_timer // 5) % 2 == 0:
            self.image.set_alpha(128)
        else:
            self.image.set_alpha(255)

    def add_score(self, points):
        """Add points to the score"""
        self.score += points
