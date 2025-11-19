import pygame
import sys
import random
from player import Player
from enemy import Enemy, FlyingEnemy, GroundEnemy
from boss import Boss
from powerup import PowerUp
from level import Level
from hud import HUD
from game_state import GameStateManager
from utils import (SCREEN_WIDTH, SCREEN_HEIGHT, FPS, BLACK, WHITE,
                   STATE_MENU, STATE_PLAYING, STATE_PAUSED, STATE_GAME_OVER, STATE_VICTORY)

class ContraGame:
    """Main game class"""
    def __init__(self):
        # Initialize Pygame
        pygame.init()
        pygame.mixer.init()

        # Screen setup
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Contra - Classic Remake")

        # Clock
        self.clock = pygame.time.Clock()

        # Game state
        self.state_manager = GameStateManager()

        # HUD
        self.hud = HUD()

        # Game objects
        self.player = None
        self.current_level = None
        self.level_number = 1
        self.max_levels = 3

        # Sprite groups
        self.all_sprites = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()

        # Boss
        self.boss = None
        self.boss_warning_timer = 0
        self.boss_spawned = False

        # Background
        self.bg_scroll = 0
        self.bg_speed = 1

    def new_game(self):
        """Start a new game"""
        self.level_number = 1
        self.start_level(self.level_number)

    def start_level(self, level_num):
        """Start a specific level"""
        self.level_number = level_num

        # Clear all sprite groups
        self.all_sprites.empty()
        self.enemies.empty()
        self.bullets.empty()
        self.enemy_bullets.empty()
        self.powerups.empty()

        # Create player (carry over score if continuing)
        old_score = self.player.score if self.player else 0
        self.player = Player(SCREEN_WIDTH, SCREEN_HEIGHT)
        self.player.score = old_score
        self.all_sprites.add(self.player)

        # Create level
        self.current_level = Level(level_num)

        # Reset boss
        self.boss = None
        self.boss_warning_timer = 0
        self.boss_spawned = False

        # Set state to playing
        self.state_manager.set_state(STATE_PLAYING)

    def handle_events(self):
        """Handle all game events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            # Menu state
            if self.state_manager.get_state() == STATE_MENU:
                action = self.state_manager.handle_menu_input(event)
                if action == "start":
                    self.new_game()
                elif action == "quit":
                    return False

            # Playing state
            elif self.state_manager.get_state() == STATE_PLAYING:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_p:
                        self.state_manager.set_state(STATE_PAUSED)
                    elif event.key == pygame.K_ESCAPE:
                        self.state_manager.set_state(STATE_MENU)

            # Paused state
            elif self.state_manager.get_state() == STATE_PAUSED:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_p:
                        self.state_manager.set_state(STATE_PLAYING)
                    elif event.key == pygame.K_ESCAPE:
                        self.state_manager.set_state(STATE_MENU)

            # Game over state
            elif self.state_manager.get_state() == STATE_GAME_OVER:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        self.new_game()
                    elif event.key == pygame.K_ESCAPE:
                        self.state_manager.set_state(STATE_MENU)

            # Victory state
            elif self.state_manager.get_state() == STATE_VICTORY:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        self.new_game()
                    elif event.key == pygame.K_ESCAPE:
                        self.state_manager.set_state(STATE_MENU)

        return True

    def update_playing(self):
        """Update game when in playing state"""
        keys = pygame.key.get_pressed()

        # Update player input
        self.player.handle_input(keys)

        # Shooting
        if keys[pygame.K_z]:
            new_bullets = self.player.shoot()
            for bullet in new_bullets:
                self.bullets.add(bullet)
                self.all_sprites.add(bullet)

        # Update player
        self.player.update(self.current_level.platforms)

        # Update level
        self.current_level.update()

        # Spawn enemies
        if not self.boss_spawned:
            new_enemy = self.current_level.spawn_enemy()
            if new_enemy:
                self.enemies.add(new_enemy)
                self.all_sprites.add(new_enemy)

        # Check if should spawn boss
        if (not self.boss_spawned and
            self.current_level.enemies_spawned >= self.current_level.max_enemies and
            len(self.enemies) == 0 and
            self.level_number >= 2):

            if self.boss_warning_timer == 0:
                self.boss_warning_timer = 180  # 3 seconds warning

            if self.boss_warning_timer > 0:
                self.boss_warning_timer -= 1

            if self.boss_warning_timer == 1:
                self.boss = self.current_level.spawn_boss()
                if self.boss:
                    self.enemies.add(self.boss)
                    self.all_sprites.add(self.boss)
                    self.boss_spawned = True

        # Update enemies
        for enemy in self.enemies:
            if isinstance(enemy, Boss):
                enemy.update(self.player.rect.centerx, self.player.rect.centery)
                # Boss shooting
                boss_bullets = enemy.get_attack_bullets(self.player.rect.centerx,
                                                        self.player.rect.centery)
                if boss_bullets:
                    for bullet in boss_bullets:
                        self.enemy_bullets.add(bullet)
                        self.all_sprites.add(bullet)
            elif isinstance(enemy, GroundEnemy):
                enemy.update(self.player, self.current_level.platforms)
            else:
                enemy.update(self.player)

            # Enemy shooting
            if hasattr(enemy, 'can_shoot') and enemy.can_shoot:
                bullet = enemy.shoot(self.player.rect.centerx, self.player.rect.centery)
                if bullet:
                    self.enemy_bullets.add(bullet)
                    self.all_sprites.add(bullet)

        # Update bullets
        self.bullets.update()
        self.enemy_bullets.update()

        # Update powerups
        self.powerups.update()

        # Collision detection - player bullets hit enemies
        for bullet in self.bullets:
            hit_enemies = pygame.sprite.spritecollide(bullet, self.enemies, False)
            for enemy in hit_enemies:
                if enemy.take_damage(bullet.damage):
                    # Enemy killed
                    self.player.add_score(enemy.score_value)
                    enemy.kill()

                    # Chance to drop powerup
                    if random.random() < 0.2:  # 20% chance
                        powerup = PowerUp(enemy.rect.centerx, enemy.rect.centery)
                        self.powerups.add(powerup)
                        self.all_sprites.add(powerup)

                # Remove bullet if not penetrating
                if not bullet.penetrating:
                    bullet.kill()
                    break

        # Collision detection - enemy bullets hit player
        hit_bullets = pygame.sprite.spritecollide(self.player, self.enemy_bullets, True)
        for bullet in hit_bullets:
            self.player.take_damage(bullet.damage)

        # Collision detection - enemies hit player
        hit_enemies = pygame.sprite.spritecollide(self.player, self.enemies, False)
        for enemy in hit_enemies:
            if not isinstance(enemy, Boss):  # Don't take damage just from touching boss
                self.player.take_damage(enemy.damage)
                enemy.kill()

        # Collision detection - player collects powerups
        hit_powerups = pygame.sprite.spritecollide(self.player, self.powerups, True)
        for powerup in hit_powerups:
            self.player.add_powerup(powerup.powerup_type)

        # Check if player is dead
        if self.player.lives <= 0:
            self.state_manager.set_state(STATE_GAME_OVER)

        # Check if level is complete
        if self.current_level.is_complete():
            # Level complete!
            if self.level_number >= self.max_levels:
                # Game won!
                self.state_manager.set_state(STATE_VICTORY)
            else:
                # Next level
                self.level_number += 1
                self.start_level(self.level_number)

        # Update background scroll
        self.bg_scroll -= self.bg_speed
        if self.bg_scroll <= -SCREEN_WIDTH:
            self.bg_scroll = 0

    def draw_playing(self):
        """Draw game when in playing state"""
        # Background
        self.draw_background()

        # Platforms
        for platform in self.current_level.platforms:
            self.screen.blit(platform.image, platform.rect)

        # All sprites
        self.all_sprites.draw(self.screen)

        # Boss health bar
        if self.boss and self.boss.alive():
            self.boss.draw_health_bar(self.screen)

        # HUD
        self.hud.draw(self.screen, self.player, self.level_number)

        # Boss warning
        if self.boss_warning_timer > 0:
            self.hud.draw_boss_warning(self.screen)

    def draw_background(self):
        """Draw scrolling background"""
        # Simple gradient background
        for i in range(SCREEN_HEIGHT):
            color_value = int(20 + (i / SCREEN_HEIGHT) * 30)
            pygame.draw.line(self.screen, (color_value, color_value, color_value + 20),
                           (0, i), (SCREEN_WIDTH, i))

    def run(self):
        """Main game loop"""
        running = True

        while running:
            # Handle events
            running = self.handle_events()

            # Update based on state
            if self.state_manager.get_state() == STATE_PLAYING:
                self.update_playing()

            # Draw based on state
            if self.state_manager.get_state() == STATE_MENU:
                self.state_manager.draw_menu(self.screen)

            elif self.state_manager.get_state() == STATE_PLAYING:
                self.draw_playing()

            elif self.state_manager.get_state() == STATE_PAUSED:
                self.draw_playing()  # Draw game in background
                self.state_manager.draw_pause_menu(self.screen)

            elif self.state_manager.get_state() == STATE_GAME_OVER:
                self.state_manager.draw_game_over(self.screen, self.player.score if self.player else 0)

            elif self.state_manager.get_state() == STATE_VICTORY:
                self.state_manager.draw_victory(self.screen, self.player.score if self.player else 0)

            # Update display
            pygame.display.flip()

            # Cap frame rate
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()

# Run the game
if __name__ == "__main__":
    game = ContraGame()
    game.run()
