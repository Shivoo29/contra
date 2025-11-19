import pygame
from utils import (STATE_MENU, STATE_PLAYING, STATE_PAUSED, STATE_GAME_OVER,
                   STATE_VICTORY, SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK,
                   RED, GREEN, YELLOW, RETRO_FONT_PATH)

class GameStateManager:
    """Manages game states (menu, playing, paused, game over, victory)"""
    def __init__(self):
        self.state = STATE_MENU

        # Fonts
        try:
            self.font_title = pygame.font.Font(RETRO_FONT_PATH, 64)
            self.font_large = pygame.font.Font(RETRO_FONT_PATH, 36)
            self.font_medium = pygame.font.Font(RETRO_FONT_PATH, 28)
            self.font_small = pygame.font.Font(RETRO_FONT_PATH, 20)
        except:
            self.font_title = pygame.font.Font(None, 64)
            self.font_large = pygame.font.Font(None, 36)
            self.font_medium = pygame.font.Font(None, 28)
            self.font_small = pygame.font.Font(None, 20)

        # Menu selection
        self.menu_selection = 0
        self.menu_options = ["START GAME", "QUIT"]

    def set_state(self, new_state):
        """Change the current game state"""
        self.state = new_state

    def get_state(self):
        """Get the current game state"""
        return self.state

    def handle_menu_input(self, event):
        """Handle input in menu state"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.menu_selection = (self.menu_selection - 1) % len(self.menu_options)
            elif event.key == pygame.K_DOWN:
                self.menu_selection = (self.menu_selection + 1) % len(self.menu_options)
            elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                if self.menu_selection == 0:  # Start game
                    return "start"
                elif self.menu_selection == 1:  # Quit
                    return "quit"
        return None

    def draw_menu(self, screen):
        """Draw the main menu"""
        screen.fill(BLACK)

        # Title
        title = self.font_title.render("CONTRA", True, RED)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))

        # Draw title shadow
        shadow = self.font_title.render("CONTRA", True, (100, 0, 0))
        shadow_rect = title_rect.copy()
        shadow_rect.x += 4
        shadow_rect.y += 4
        screen.blit(shadow, shadow_rect)
        screen.blit(title, title_rect)

        # Subtitle
        subtitle = self.font_small.render("Remake", True, WHITE)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 210))
        screen.blit(subtitle, subtitle_rect)

        # Menu options
        for i, option in enumerate(self.menu_options):
            if i == self.menu_selection:
                color = YELLOW
                text = self.font_medium.render(f"> {option} <", True, color)
            else:
                color = WHITE
                text = self.font_medium.render(option, True, color)

            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, 320 + i * 60))
            screen.blit(text, text_rect)

        # Instructions
        controls = [
            "CONTROLS:",
            "Arrow Keys - Move & Aim",
            "Space - Jump",
            "Z - Shoot",
            "P - Pause",
            "ESC - Quit"
        ]

        y_offset = 480
        for i, control in enumerate(controls):
            if i == 0:
                color = YELLOW
                font = self.font_small
            else:
                color = WHITE
                font = self.font_small

            text = font.render(control, True, color)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y_offset + i * 25))
            screen.blit(text, text_rect)

    def draw_pause_menu(self, screen):
        """Draw pause menu overlay"""
        # Semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))

        # Paused text
        paused_text = self.font_large.render("PAUSED", True, YELLOW)
        paused_rect = paused_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        screen.blit(paused_text, paused_rect)

        # Instructions
        continue_text = self.font_small.render("Press P to continue", True, WHITE)
        continue_rect = continue_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        screen.blit(continue_text, continue_rect)

        quit_text = self.font_small.render("Press ESC to quit", True, WHITE)
        quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        screen.blit(quit_text, quit_rect)

    def draw_game_over(self, screen, score):
        """Draw game over screen"""
        screen.fill(BLACK)

        # Game Over text
        game_over_text = self.font_title.render("GAME OVER", True, RED)
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, 200))

        # Shadow
        shadow = self.font_title.render("GAME OVER", True, (100, 0, 0))
        shadow_rect = game_over_rect.copy()
        shadow_rect.x += 4
        shadow_rect.y += 4
        screen.blit(shadow, shadow_rect)
        screen.blit(game_over_text, game_over_rect)

        # Score
        score_text = self.font_large.render(f"Final Score: {score}", True, YELLOW)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 320))
        screen.blit(score_text, score_rect)

        # Instructions
        retry_text = self.font_medium.render("Press SPACE to retry", True, WHITE)
        retry_rect = retry_text.get_rect(center=(SCREEN_WIDTH // 2, 420))
        screen.blit(retry_text, retry_rect)

        quit_text = self.font_small.render("Press ESC to quit", True, WHITE)
        quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH // 2, 470))
        screen.blit(quit_text, quit_rect)

    def draw_victory(self, screen, score):
        """Draw victory screen"""
        screen.fill(BLACK)

        # Victory text
        victory_text = self.font_title.render("VICTORY!", True, GREEN)
        victory_rect = victory_text.get_rect(center=(SCREEN_WIDTH // 2, 200))

        # Shadow
        shadow = self.font_title.render("VICTORY!", True, (0, 100, 0))
        shadow_rect = victory_rect.copy()
        shadow_rect.x += 4
        shadow_rect.y += 4
        screen.blit(shadow, shadow_rect)
        screen.blit(victory_text, victory_rect)

        # Congratulations
        congrats_text = self.font_medium.render("You've completed all levels!", True, YELLOW)
        congrats_rect = congrats_text.get_rect(center=(SCREEN_WIDTH // 2, 280))
        screen.blit(congrats_text, congrats_rect)

        # Score
        score_text = self.font_large.render(f"Final Score: {score}", True, YELLOW)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 350))
        screen.blit(score_text, score_rect)

        # Instructions
        retry_text = self.font_medium.render("Press SPACE to play again", True, WHITE)
        retry_rect = retry_text.get_rect(center=(SCREEN_WIDTH // 2, 450))
        screen.blit(retry_text, retry_rect)

        quit_text = self.font_small.render("Press ESC to quit", True, WHITE)
        quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH // 2, 500))
        screen.blit(quit_text, quit_rect)
