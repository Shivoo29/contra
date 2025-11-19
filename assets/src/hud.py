import pygame
from utils import (WHITE, RED, GREEN, YELLOW, BLUE, BLACK,
                   RETRO_FONT_PATH, SCREEN_WIDTH)

class HUD:
    """Heads-up display for game information"""
    def __init__(self):
        # Fonts
        try:
            self.font_large = pygame.font.Font(RETRO_FONT_PATH, 32)
            self.font_medium = pygame.font.Font(RETRO_FONT_PATH, 24)
            self.font_small = pygame.font.Font(RETRO_FONT_PATH, 18)
        except:
            self.font_large = pygame.font.Font(None, 32)
            self.font_medium = pygame.font.Font(None, 24)
            self.font_small = pygame.font.Font(None, 18)

    def draw(self, screen, player, level_number):
        """Draw all HUD elements"""
        self.draw_health_bar(screen, player)
        self.draw_lives(screen, player)
        self.draw_score(screen, player)
        self.draw_weapon(screen, player)
        self.draw_level(screen, level_number)

    def draw_health_bar(self, screen, player):
        """Draw player health bar"""
        bar_x = 10
        bar_y = 10
        bar_width = 200
        bar_height = 20

        # Background
        pygame.draw.rect(screen, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height))

        # Health
        health_ratio = player.health / player.max_health
        health_width = int(bar_width * health_ratio)

        if health_ratio > 0.5:
            color = GREEN
        elif health_ratio > 0.25:
            color = YELLOW
        else:
            color = RED

        pygame.draw.rect(screen, color, (bar_x, bar_y, health_width, bar_height))

        # Border
        pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 2)

        # Text
        health_text = self.font_small.render(f"HP: {int(player.health)}/{player.max_health}",
                                             True, WHITE)
        screen.blit(health_text, (bar_x + 5, bar_y + 2))

    def draw_lives(self, screen, player):
        """Draw remaining lives"""
        lives_text = self.font_medium.render(f"Lives: {player.lives}", True, WHITE)
        screen.blit(lives_text, (10, 40))

    def draw_score(self, screen, player):
        """Draw current score"""
        score_text = self.font_medium.render(f"Score: {player.score}", True, YELLOW)
        text_rect = score_text.get_rect()
        text_rect.topright = (SCREEN_WIDTH - 10, 10)
        screen.blit(score_text, text_rect)

    def draw_weapon(self, screen, player):
        """Draw current weapon"""
        weapon_name = player.weapon_type.upper() if player.weapon_type != "normal" else "NORMAL"

        if player.weapon_type == "spread":
            color = YELLOW
        elif player.weapon_type == "rapid":
            color = BLUE
        elif player.weapon_type == "laser":
            color = (255, 0, 255)  # Purple
        else:
            color = WHITE

        weapon_text = self.font_small.render(f"Weapon: {weapon_name}", True, color)
        screen.blit(weapon_text, (10, 70))

        # Weapon timer bar if active
        if player.weapon_timer > 0:
            bar_x = 10
            bar_y = 95
            bar_width = 150
            bar_height = 8

            timer_ratio = player.weapon_timer / player.weapon_duration
            timer_width = int(bar_width * timer_ratio)

            pygame.draw.rect(screen, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height))
            pygame.draw.rect(screen, color, (bar_x, bar_y, timer_width, bar_height))
            pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 1)

    def draw_level(self, screen, level_number):
        """Draw current level"""
        level_text = self.font_medium.render(f"Level {level_number}", True, WHITE)
        text_rect = level_text.get_rect()
        text_rect.topright = (SCREEN_WIDTH - 10, 40)
        screen.blit(level_text, text_rect)

    def draw_message(self, screen, message, color=WHITE, y_offset=0):
        """Draw a centered message"""
        text = self.font_large.render(message, True, color)
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, 300 + y_offset))

        # Draw shadow
        shadow = self.font_large.render(message, True, BLACK)
        shadow_rect = text_rect.copy()
        shadow_rect.x += 3
        shadow_rect.y += 3
        screen.blit(shadow, shadow_rect)

        # Draw text
        screen.blit(text, text_rect)

    def draw_boss_warning(self, screen):
        """Draw boss warning message"""
        text = self.font_large.render("BOSS APPROACHING!", True, RED)
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, 100))

        # Flashing effect
        import pygame as pg
        if (pg.time.get_ticks() // 500) % 2 == 0:
            # Draw shadow
            shadow = self.font_large.render("BOSS APPROACHING!", True, BLACK)
            shadow_rect = text_rect.copy()
            shadow_rect.x += 3
            shadow_rect.y += 3
            screen.blit(shadow, shadow_rect)

            # Draw text
            screen.blit(text, text_rect)
