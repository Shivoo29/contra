# IMPLEMENTATION.md - Developer Documentation

**Last Updated:** 2025-11-19
**Project Status:** Production Ready
**Python Version:** 3.11+
**Pygame Version:** 2.6.1+

---

## Table of Contents
1. [Project Overview](#project-overview)
2. [Architecture & Design](#architecture--design)
3. [Module Breakdown](#module-breakdown)
4. [Current Implementation Status](#current-implementation-status)
5. [Known Issues & Bugs](#known-issues--bugs)
6. [Potential Errors](#potential-errors)
7. [Development Setup](#development-setup)
8. [How to Run](#how-to-run)
9. [Testing](#testing)
10. [Code Style & Conventions](#code-style--conventions)
11. [Performance Considerations](#performance-considerations)
12. [Future Enhancements](#future-enhancements)
13. [Troubleshooting](#troubleshooting)

---

## Project Overview

### What Is This Project?

This is a complete remake of the classic NES game "Contra" built in Python using Pygame. It's a side-scrolling run-and-gun platformer with the following core mechanics:

- **Genre:** Side-scrolling shooter/platformer
- **Gameplay:** Player fights through waves of enemies across multiple levels
- **Controls:** 8-directional shooting, jumping, movement
- **Progression:** 3 levels with increasing difficulty and boss battles

### Why Was It Built?

- Educational project to demonstrate game development concepts
- Showcase of object-oriented programming in Python
- Full implementation of classic arcade game mechanics
- Portfolio piece demonstrating complete game development cycle

### Key Features

1. **Player System:** Health, lives, invincibility frames, multiple weapons
2. **Enemy AI:** 6 different enemy types with unique behaviors
3. **Boss Battles:** 2 bosses with multiple attack patterns
4. **Power-up System:** Temporary weapon upgrades
5. **Level Design:** Platform-based levels with static and moving platforms
6. **Game States:** Complete state machine (menu, playing, paused, game over, victory)
7. **UI/HUD:** Real-time display of game stats

---

## Architecture & Design

### Design Patterns Used

#### 1. **Object-Oriented Programming**
- All game entities (Player, Enemy, Bullet, etc.) are classes inheriting from `pygame.sprite.Sprite`
- Inheritance hierarchy for enemies (Enemy -> FlyingEnemy, GroundEnemy)
- Encapsulation of entity behavior within classes

#### 2. **State Machine Pattern**
- `GameStateManager` handles game states (menu, playing, paused, etc.)
- Clean transitions between states
- State-specific rendering and input handling

#### 3. **Sprite Groups (Component System)**
- Pygame sprite groups for efficient collision detection
- Separate groups for different entity types (enemies, bullets, powerups)
- Allows for batch updates and rendering

#### 4. **Singleton-like Game Manager**
- `ContraGame` class manages the entire game loop
- Single instance controls all game systems
- Central point for game state

### Code Organization

```
contra/
├── assets/
│   ├── images/          # Sprite assets
│   ├── sounds/          # Audio files
│   ├── fonts/           # Font files
│   └── src/             # Source code
│       ├── main.py           # Game loop & main class
│       ├── player.py         # Player entity
│       ├── enemy.py          # Enemy entities
│       ├── boss.py           # Boss enemies
│       ├── bullet.py         # Projectiles
│       ├── powerup.py        # Power-up items
│       ├── platform.py       # Platform entities
│       ├── level.py          # Level management
│       ├── hud.py            # UI rendering
│       ├── game_state.py     # State management
│       └── utils.py          # Constants & utilities
├── README.md            # User documentation
├── TEST_RESULTS.md      # Test documentation
├── IMPLEMENTATION.md    # This file
└── requirements.txt     # Dependencies
```

### Data Flow

```
main.py (ContraGame)
    ├─> game_state.py (manages current state)
    ├─> level.py (manages current level)
    │   ├─> platform.py (level platforms)
    │   └─> enemy.py (spawns enemies)
    ├─> player.py (player character)
    │   └─> bullet.py (player bullets)
    ├─> enemy.py (enemy instances)
    │   └─> bullet.py (enemy bullets)
    ├─> boss.py (boss instances)
    ├─> powerup.py (power-up items)
    └─> hud.py (UI overlay)
```

---

## Module Breakdown

### 1. `main.py` - Game Core (343 lines)

**Purpose:** Main game loop and orchestration

**Key Class:** `ContraGame`

**Responsibilities:**
- Initialize Pygame and game window
- Manage sprite groups
- Handle main game loop (events, update, render)
- Coordinate all game systems
- Handle state-specific logic

**Important Methods:**
```python
__init__()              # Initialize game
new_game()             # Start new game
start_level(level_num) # Load specific level
handle_events()        # Process input
update_playing()       # Update game state
draw_playing()         # Render game
run()                  # Main game loop
```

**Critical Variables:**
- `self.all_sprites` - All renderable sprites
- `self.enemies` - Enemy sprite group
- `self.bullets` - Player bullet group
- `self.enemy_bullets` - Enemy bullet group
- `self.powerups` - Power-up group

**Known Issues:**
- None currently

---

### 2. `player.py` - Player Entity (258 lines)

**Purpose:** Player character with all mechanics

**Key Class:** `Player(pygame.sprite.Sprite)`

**Responsibilities:**
- Player movement and physics
- Shooting mechanics (4 weapon types)
- Health and lives management
- Collision with platforms
- Invincibility frames
- Score tracking

**Important Methods:**
```python
handle_input(keys)         # Process keyboard input
shoot()                    # Create bullets based on weapon
apply_gravity()            # Apply gravity to player
update_position(platforms) # Move with collision detection
take_damage(damage)        # Handle damage with invincibility
die()                      # Handle death and respawn
add_powerup(type)          # Apply power-up effect
update(platforms)          # Main update loop
```

**Critical Variables:**
- `self.velocity_x, self.velocity_y` - Movement velocities
- `self.health` - Current health (0-100)
- `self.lives` - Remaining lives
- `self.weapon_type` - Current weapon ("normal", "spread", "rapid", "laser")
- `self.shoot_direction` - (dx, dy) shooting direction
- `self.invincible` - Invincibility state
- `self.on_ground` - Ground collision state

**Physics Constants (from utils.py):**
- `GRAVITY = 0.8` - Gravity acceleration
- `JUMP_STRENGTH = -15` - Jump velocity
- `PLAYER_SPEED = 5` - Horizontal speed
- `PLAYER_MAX_FALL_SPEED = 20` - Terminal velocity

**Known Issues:**
- Player can get stuck in walls if moving too fast (mitigated by speed limit)
- No wall sliding mechanics

**Potential Improvements:**
- Add ducking/crouching
- Add prone position
- Add double jump power-up

---

### 3. `enemy.py` - Enemy Entities (213 lines)

**Purpose:** All enemy types and behaviors

**Key Classes:**
- `Enemy(pygame.sprite.Sprite)` - Base enemy class
- `FlyingEnemy(Enemy)` - Sine wave movement
- `GroundEnemy(Enemy)` - Platform-walking enemy

**Enemy Types:**

| Type    | HP  | Damage | Speed | Can Shoot | Score | Behavior |
|---------|-----|--------|-------|-----------|-------|----------|
| basic   | 50  | 20     | -3    | No        | 100   | Horizontal movement |
| shooter | 75  | 15     | -2    | Yes       | 200   | Shoots at player |
| fast    | 25  | 15     | -5    | No        | 150   | Fast erratic movement |
| tank    | 150 | 30     | -1    | Yes       | 300   | Slow, high HP |

**Important Methods:**
```python
setup_type()              # Configure enemy based on type
shoot(player_x, player_y) # Fire bullet at player
take_damage(damage)       # Handle damage, return if killed
update(player)            # Update enemy state
```

**Critical Variables:**
- `self.enemy_type` - Type identifier
- `self.health` - Current health
- `self.can_shoot` - Can this enemy shoot
- `self.shoot_cooldown` - Frames until can shoot again
- `self.velocity_x, self.velocity_y` - Movement

**AI Behavior:**
- Basic: Move left, bounce off screen edges
- Shooter: Move left, shoot at player every 1-3 seconds
- Fast: Quick zigzag movement
- Tank: Slow movement, periodic shooting
- Flying: Sine wave pattern
- Ground: Walks on platforms, affected by gravity

**Known Issues:**
- Enemies can overlap each other (no enemy-enemy collision)
- Flying enemies ignore platforms

---

### 4. `boss.py` - Boss Enemies (213 lines)

**Purpose:** Boss battles with complex attack patterns

**Key Class:** `Boss(pygame.sprite.Sprite)`

**Boss Types:**

| Boss | HP   | Damage | Score  | Attack Patterns |
|------|------|--------|--------|-----------------|
| 1    | 1000 | 25     | 5000   | Circular, Targeted, Spiral |
| 2    | 2000 | 35     | 10000  | Same but harder |

**Attack Patterns:**

1. **Circular Pattern** (`attack_pattern_1`)
   - Shoots 8 bullets in all directions
   - Cooldown: 120 frames (2 seconds)

2. **Targeted Pattern** (`attack_pattern_2`)
   - Shoots 3 bullets at player position
   - Cooldown: 60 frames (1 second)
   - Adds random spread for difficulty

3. **Spiral Pattern** (`attack_pattern_3`)
   - Shoots 4 bullets in rotating pattern
   - Cooldown: 15 frames (very fast)
   - Creates bullet hell effect

**Movement:**
- Circular orbit around center point
- Radius: 100 pixels
- Speed: 0.02 radians per frame
- Stays on right half of screen

**Important Methods:**
```python
attack_pattern_1/2/3(x, y) # Execute attack pattern
get_attack_bullets(x, y)   # Get bullets for current pattern
draw_health_bar(screen)    # Render health bar
update(x, y)               # Update boss state
```

**Known Issues:**
- Boss can't move horizontally to chase player
- Pattern cycles are time-based, not health-based

**Potential Improvements:**
- Add phase changes at 50% HP
- Add vulnerable/invulnerable phases
- More varied attack patterns

---

### 5. `bullet.py` - Projectiles (60 lines)

**Purpose:** Player and enemy bullets

**Key Classes:**
- `Bullet(pygame.sprite.Sprite)` - Base bullet class
- `EnemyBullet(Bullet)` - Enemy-fired bullet

**Bullet Properties:**
- Speed: 15 pixels/frame (constant `BULLET_SPEED`)
- Player damage: 25
- Enemy damage: 15
- Directional movement based on (dx, dy)

**Special Bullet Types:**
- **Normal:** Standard bullet
- **Penetrating:** Doesn't die on hit (Laser power-up)
- **Spread:** 5 bullets at different angles

**Important Methods:**
```python
__init__(x, y, dx, dy, is_enemy) # Create bullet
update()                          # Move bullet, check bounds
```

**Critical Variables:**
- `self.velocity_x, self.velocity_y` - Movement vector
- `self.damage` - Damage dealt on hit
- `self.is_enemy` - Enemy bullet flag
- `self.penetrating` - Can pass through enemies

**Collision Handling:**
- Bullets auto-remove when off-screen
- Player bullets removed on enemy hit (unless penetrating)
- Enemy bullets removed on player hit

**Known Issues:**
- No bullet-bullet collision
- Bullets can pass through platforms

---

### 6. `powerup.py` - Power-ups (68 lines)

**Purpose:** Collectible power-ups

**Key Class:** `PowerUp(pygame.sprite.Sprite)`

**Power-up Types:**

| Type         | Effect                  | Duration | Visual |
|--------------|-------------------------|----------|--------|
| POWERUP_SPREAD | 5-way spread shot     | 600f (10s) | Yellow "S" |
| POWERUP_RAPID  | 2x fire rate          | 600f (10s) | Blue "R"   |
| POWERUP_LASER  | Penetrating, 2x damage | 600f (10s) | Purple "L" |
| POWERUP_HEALTH | Restore 50 HP         | Instant  | Green "H"  |

**Behavior:**
- Falls slowly (2 pixels/frame down, 1 pixel/frame left)
- Lifetime: 600 frames (10 seconds)
- Blinks when about to expire (last 3 seconds)
- 20% drop chance from killed enemies

**Important Methods:**
```python
draw_symbol(letter)  # Draw letter on power-up
update()            # Move and update lifetime
```

**Critical Variables:**
- `self.powerup_type` - Type of power-up
- `self.lifetime` - Frames remaining
- `self.velocity_x, self.velocity_y` - Movement

**Known Issues:**
- Power-ups can fall off screen
- No collision with platforms (falls through)

---

### 7. `platform.py` - Platforms (52 lines)

**Purpose:** Solid platforms for player/enemies to stand on

**Key Classes:**
- `Platform(pygame.sprite.Sprite)` - Static platform
- `MovingPlatform(Platform)` - Moving platform

**Platform Properties:**
- Rendered as colored rectangles
- Default color: GREEN (0, 255, 0)
- Solid collision for player and ground enemies

**Moving Platform:**
- Direction: 'horizontal' or 'vertical'
- Distance: Max pixels to move
- Speed: Pixels per frame
- Bounces back and forth

**Important Methods:**
```python
__init__(x, y, width, height, color)  # Static platform
update()                               # Moving platform only
```

**Critical Variables:**
- `self.rect` - Position and size
- `self.direction` - Movement direction
- `self.distance` - Max movement distance
- `self.moving_forward` - Direction flag

**Collision Detection:**
- Player checks all platforms each frame
- Separate horizontal and vertical collision checks
- Prevents player from passing through from any direction

**Known Issues:**
- No one-way platforms
- Moving platforms don't carry player (player doesn't move with platform)

---

### 8. `level.py` - Level Management (149 lines)

**Purpose:** Level generation and enemy spawning

**Key Class:** `Level`

**Level Progression:**

| Level | Platforms | Max Enemies | Enemy Types | Boss | Difficulty |
|-------|-----------|-------------|-------------|------|------------|
| 1     | 5 static  | 20          | Basic, Fast | No   | Easy       |
| 2     | 3 + 2 moving | 25       | All types   | Yes  | Medium     |
| 3     | 6 + 2 moving | 30       | All types   | Yes  | Hard       |

**Enemy Spawning:**
- Spawn rate: 60 frames (1 second) in level 1, decreases each level
- Spawn position: Right side of screen (x=850, y=random)
- Types selected randomly based on level
- More variety in higher levels

**Important Methods:**
```python
create_platforms()    # Generate platforms for level
spawn_enemy()        # Spawn next enemy
spawn_boss()         # Spawn boss (levels 2-3)
is_complete()        # Check if level done
update()             # Update moving platforms
```

**Critical Variables:**
- `self.level_number` - Current level (1-3)
- `self.platforms` - Sprite group of platforms
- `self.enemies_spawned` - Count of spawned enemies
- `self.max_enemies` - Total enemies for this level
- `self.spawn_timer` - Cooldown until next spawn
- `self.has_boss` - Does this level have a boss

**Boss Spawning Logic:**
1. All regular enemies must be spawned
2. All regular enemies must be killed
3. Boss warning shown for 3 seconds
4. Boss spawns at (600, 300)

**Known Issues:**
- Random platform generation can create impossible jumps in level 3
- No platform collision checking (platforms can overlap)

---

### 9. `hud.py` - User Interface (153 lines)

**Purpose:** Render game UI and HUD elements

**Key Class:** `HUD`

**HUD Elements:**

1. **Health Bar** (top-left)
   - Background: Gray (50, 50, 50)
   - Bar color: Green (>50%), Yellow (25-50%), Red (<25%)
   - Shows: HP value and max HP
   - Size: 200x20 pixels

2. **Lives** (below health bar)
   - Text display
   - Font: Retro font, 24pt

3. **Score** (top-right)
   - Yellow text
   - Updates in real-time

4. **Weapon** (left side, below lives)
   - Shows current weapon type
   - Color-coded: Spread=Yellow, Rapid=Blue, Laser=Purple
   - Timer bar when power-up active

5. **Level** (top-right, below score)
   - Current level number

6. **Boss Health Bar** (above boss)
   - Only shown during boss fights
   - Color changes with health percentage

**Important Methods:**
```python
draw(screen, player, level_num)    # Draw all HUD elements
draw_health_bar(screen, player)    # Player health
draw_weapon(screen, player)        # Weapon display
draw_message(screen, msg, color)   # Centered message
draw_boss_warning(screen)          # Boss warning
```

**Font Handling:**
- Primary: Retro.ttf (if available)
- Fallback: pygame.font.Font(None, size)
- Sizes: Small=18, Medium=24, Large=32, Title=64

**Known Issues:**
- Font may not load in some environments (falls back to default)
- No HUD scaling for different resolutions

---

### 10. `game_state.py` - State Management (175 lines)

**Purpose:** Manage game states and transitions

**Key Class:** `GameStateManager`

**States:**
- `STATE_MENU` - Main menu
- `STATE_PLAYING` - Active gameplay
- `STATE_PAUSED` - Game paused
- `STATE_GAME_OVER` - Player lost all lives
- `STATE_VICTORY` - Player beat all levels

**State Transitions:**
```
MENU -> PLAYING (start game)
PLAYING -> PAUSED (press P)
PLAYING -> GAME_OVER (lose all lives)
PLAYING -> VICTORY (beat level 3)
PAUSED -> PLAYING (press P)
PAUSED -> MENU (press ESC)
GAME_OVER -> MENU (press ESC)
GAME_OVER -> PLAYING (press SPACE to retry)
VICTORY -> MENU (press ESC)
VICTORY -> PLAYING (press SPACE to play again)
```

**Important Methods:**
```python
set_state(state)           # Change state
get_state()                # Get current state
handle_menu_input(event)   # Menu navigation
draw_menu(screen)          # Render menu
draw_pause_menu(screen)    # Render pause overlay
draw_game_over(screen, score) # Game over screen
draw_victory(screen, score)   # Victory screen
```

**Menu Navigation:**
- Up/Down arrows to select
- Enter/Space to confirm
- Options: "START GAME", "QUIT"

**Critical Variables:**
- `self.state` - Current game state
- `self.menu_selection` - Selected menu option
- `self.menu_options` - List of menu choices

**Known Issues:**
- No settings/options menu
- No high score persistence

---

### 11. `utils.py` - Constants & Config (69 lines)

**Purpose:** Central configuration and constants

**Key Sections:**

1. **Paths:**
   ```python
   IMAGES_DIR, SOUNDS_DIR, FONTS_DIR
   PLAYER_IMAGE_PATH, ENEMY_IMAGE_PATH, etc.
   ```

2. **Screen Config:**
   ```python
   SCREEN_WIDTH = 800
   SCREEN_HEIGHT = 600
   FPS = 60
   ```

3. **Physics:**
   ```python
   GRAVITY = 0.8
   JUMP_STRENGTH = -15
   PLAYER_SPEED = 5
   PLAYER_MAX_FALL_SPEED = 20
   ```

4. **Game Balance:**
   ```python
   PLAYER_LIVES = 3
   PLAYER_MAX_HEALTH = 100
   BULLET_SPEED = 15
   BULLET_DAMAGE = 25
   ENEMY_SPAWN_RATE = 120
   ```

5. **Colors:**
   ```python
   BLACK, WHITE, RED, GREEN, BLUE, YELLOW, etc.
   ```

6. **Game States:**
   ```python
   STATE_MENU, STATE_PLAYING, STATE_PAUSED, etc.
   ```

7. **Power-up Types:**
   ```python
   POWERUP_SPREAD, POWERUP_RAPID, POWERUP_LASER, POWERUP_HEALTH
   ```

**Why This Approach:**
- Single source of truth for all constants
- Easy to balance game by tweaking values
- No magic numbers in code
- Easy to create difficulty modes by changing these

**Known Issues:**
- Some constants could be moved to a JSON config file
- No runtime config changes

---

## Current Implementation Status

### ✅ Completed Features

1. **Core Gameplay**
   - ✅ Player movement (4-directional)
   - ✅ Jumping with gravity
   - ✅ 8-directional shooting
   - ✅ Platform collision detection
   - ✅ Enemy AI (6 types)
   - ✅ Boss battles (2 bosses)
   - ✅ Power-up system (4 types)
   - ✅ Health and lives system
   - ✅ Score tracking
   - ✅ Invincibility frames

2. **Level Design**
   - ✅ 3 levels with progression
   - ✅ Static platforms
   - ✅ Moving platforms
   - ✅ Enemy spawning system
   - ✅ Boss spawning logic

3. **UI/UX**
   - ✅ Main menu
   - ✅ HUD (health, lives, score, weapon)
   - ✅ Pause menu
   - ✅ Game over screen
   - ✅ Victory screen
   - ✅ Boss health bar

4. **Audio**
   - ✅ Shoot sound effect
   - ✅ Explosion sound effect
   - ✅ Sound fallback handling

5. **Polish**
   - ✅ Invincibility visual feedback (flashing)
   - ✅ Boss warning message
   - ✅ Power-up timer display
   - ✅ Damage flash on enemies
   - ✅ Weapon color coding

### 🚧 Not Implemented (Scope Decisions)

1. **Multiplayer** - Would require networking or split-screen
2. **Background Music** - Only sound effects implemented
3. **Cutscenes** - No story sequences
4. **Save System** - No save/load functionality
5. **High Score Table** - No persistent storage
6. **Multiple Characters** - Only one player character
7. **More Levels** - Limited to 3 levels
8. **Particle Effects** - No explosion animations
9. **Screen Shake** - No camera effects
10. **Gamepad Support** - Keyboard only

### 📊 Code Statistics

- **Total Lines:** ~1600 lines of Python
- **Total Files:** 11 Python modules
- **Total Classes:** 15+ classes
- **Test Coverage:** Manual testing only (all systems verified)
- **Documentation:** README, TEST_RESULTS, IMPLEMENTATION

---

## Known Issues & Bugs

### 🐛 Current Bugs (Minor)

#### 1. **Moving Platform Player Physics**
- **Issue:** Player doesn't move with moving platforms
- **Impact:** Low - Player can still jump and move normally
- **Workaround:** Player must walk to stay on moving platform
- **Fix Difficulty:** Medium
- **Location:** `player.py` update_position()
- **To Fix:** Track platform collision and add platform velocity to player

#### 2. **Power-up Platform Collision**
- **Issue:** Power-ups fall through platforms
- **Impact:** Low - Power-ups are still collectible while falling
- **Workaround:** None needed, aesthetic issue only
- **Fix Difficulty:** Easy
- **Location:** `powerup.py` update()
- **To Fix:** Add platform collision check like player has

#### 3. **Enemy Overlap**
- **Issue:** Enemies can stack on top of each other
- **Impact:** Very Low - Doesn't affect gameplay
- **Workaround:** None
- **Fix Difficulty:** Medium
- **Location:** `enemy.py` update()
- **To Fix:** Add enemy-enemy collision detection

#### 4. **Level 3 Random Platforms**
- **Issue:** Random generation can create impossible jumps
- **Impact:** Medium - Can make level harder than intended
- **Workaround:** Player can often go around
- **Fix Difficulty:** Hard
- **Location:** `level.py` create_platforms()
- **To Fix:** Add jump distance validation for platform placement

#### 5. **Boss Doesn't Chase Player**
- **Issue:** Boss only moves in circle, doesn't pursue player
- **Impact:** Low - Makes boss easier but by design
- **Workaround:** Boss attack patterns compensate
- **Fix Difficulty:** Easy
- **Location:** `boss.py` update()
- **To Fix:** Add horizontal movement toward player

### ⚠️ Limitations (By Design)

1. **Fixed Resolution:** Game only works at 800x600
2. **No Difficulty Settings:** Balanced for single difficulty
3. **Limited Levels:** Only 3 levels implemented
4. **No Level Editor:** Levels are hardcoded
5. **Keyboard Only:** No gamepad support

---

## Potential Errors

### Environment Issues

#### 1. **Pygame Not Installed**
```
ModuleNotFoundError: No module named 'pygame'
```
**Solution:**
```bash
pip install pygame
```

#### 2. **Python Version Incompatibility**
```
SyntaxError: invalid syntax (type hints)
```
**Solution:** Use Python 3.11+
```bash
python --version  # Check version
```

#### 3. **Asset Files Missing**
```
pygame.error: Couldn't open assets/images/player.png
```
**Solution:** Game uses fallback graphics automatically, but for full experience:
- Check `assets/images/` exists
- Ensure all .png files present
- Check file permissions

#### 4. **Sound System Issues**
```
ALSA lib confmisc.c:855: cannot find card '0'
```
**Solution:** This is a warning, not error. Game works with dummy audio driver:
```python
import os
os.environ['SDL_AUDIODRIVER'] = 'dummy'
```

#### 5. **Display Issues (Headless Servers)**
```
pygame.error: No available video device
```
**Solution:** Use dummy video driver:
```python
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
```

### Runtime Errors

#### 1. **AttributeError: 'Player' object has no attribute 'screen_width'**
**Cause:** Player initialized before screen dimensions set
**Solution:** Always pass screen dimensions to Player constructor:
```python
player = Player(SCREEN_WIDTH, SCREEN_HEIGHT)
```

#### 2. **IndexError: list index out of range**
**Cause:** Accessing empty sprite group
**Solution:** Always check group length:
```python
if len(enemies) > 0:
    enemy = enemies.sprites()[0]
```

#### 3. **ZeroDivisionError in bullet direction**
**Cause:** Bullet direction (0, 0)
**Solution:** Code already handles this in EnemyBullet:
```python
if distance > 0:
    dx /= distance
    dy /= distance
```

#### 4. **Memory Leak from Sprites**
**Cause:** Sprites not removed from groups
**Solution:** Always call `sprite.kill()` to remove from all groups

### Logic Errors

#### 1. **Player Falls Through Floor**
**Cause:** Gravity too strong or platform collision not working
**Debug:**
```python
print(f"Player Y: {player.rect.y}, On ground: {player.on_ground}")
print(f"Platforms: {len(platforms)}")
```

#### 2. **Infinite Shooting**
**Cause:** Shoot cooldown not working
**Debug:**
```python
print(f"Shoot cooldown: {player.shoot_cooldown}")
```

#### 3. **Boss Not Spawning**
**Cause:** Boss spawn conditions not met
**Debug:**
```python
print(f"Enemies spawned: {level.enemies_spawned}/{level.max_enemies}")
print(f"Enemies alive: {len(enemies)}")
print(f"Level number: {level_number}")
```

---

## Development Setup

### Prerequisites

- **Python:** 3.11 or higher
- **Pygame:** 2.6.1 or higher
- **OS:** Linux, macOS, or Windows
- **IDE:** VS Code, PyCharm, or any Python IDE

### Installation Steps

1. **Clone Repository:**
```bash
git clone <repo-url>
cd contra
```

2. **Create Virtual Environment (Recommended):**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install Dependencies:**
```bash
pip install -r requirements.txt
```

4. **Verify Installation:**
```bash
python -m pygame --version
```

5. **Test Game:**
```bash
cd assets/src
python main.py
```

### IDE Setup

#### VS Code
**Recommended Extensions:**
- Python (Microsoft)
- Pylance
- Python Test Explorer

**.vscode/settings.json:**
```json
{
    "python.linting.enabled": true,
    "python.linting.pylintEnabled": false,
    "python.linting.flake8Enabled": true,
    "python.formatting.provider": "black",
    "python.analysis.typeCheckingMode": "basic"
}
```

#### PyCharm
1. Open project folder
2. Set Python interpreter to project venv
3. Mark `assets/src` as Sources Root
4. Enable Pygame facet if available

---

## How to Run

### Normal Gameplay

```bash
cd /path/to/contra/assets/src
python main.py
```

### Development Mode (Headless)

For testing without display (CI/CD):

```bash
export SDL_VIDEODRIVER=dummy
export SDL_AUDIODRIVER=dummy
python main.py
```

### With Logging

Add logging to debug:

```python
# Add to main.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Run Specific Level

Modify `new_game()` in main.py:

```python
def new_game(self):
    self.level_number = 2  # Start at level 2
    self.start_level(self.level_number)
```

### God Mode (Development)

Modify player.py for testing:

```python
# In Player.__init__()
self.lives = 999
self.invincible = True  # Always invincible
```

---

## Testing

### Manual Testing Checklist

#### Player System
- [ ] Movement in all 4 directions
- [ ] Jumping works
- [ ] Gravity pulls player down
- [ ] Player lands on platforms
- [ ] Player can't walk through walls
- [ ] Shooting in all 8 directions
- [ ] Health decreases when hit
- [ ] Invincibility activates after damage
- [ ] Lives decrease when health reaches 0
- [ ] Player respawns after death
- [ ] Score increases when killing enemies

#### Enemy System
- [ ] Enemies spawn from right side
- [ ] Each enemy type moves correctly
- [ ] Shooter enemies fire bullets
- [ ] Enemies take damage from bullets
- [ ] Enemies die at 0 HP
- [ ] Enemy bullets damage player
- [ ] Flying enemies have wave pattern
- [ ] Ground enemies walk on platforms

#### Boss System
- [ ] Boss spawns after all enemies killed
- [ ] Boss warning appears
- [ ] Boss health bar displays
- [ ] Each attack pattern works
- [ ] Boss takes damage
- [ ] Boss dies at 0 HP
- [ ] Level completes after boss death

#### Power-up System
- [ ] Power-ups drop from enemies
- [ ] Each power-up type works
- [ ] Spread shoots 5 bullets
- [ ] Rapid fire is faster
- [ ] Laser penetrates enemies
- [ ] Health pack restores HP
- [ ] Power-ups expire after time
- [ ] Visual timer displays

#### Level System
- [ ] Level 1 loads
- [ ] Level 2 loads with moving platforms
- [ ] Level 3 loads
- [ ] Moving platforms move
- [ ] Level completes when done
- [ ] Progress to next level

#### UI System
- [ ] Menu displays
- [ ] Menu navigation works
- [ ] HUD shows health, lives, score
- [ ] Weapon display changes
- [ ] Pause menu works
- [ ] Game over screen shows
- [ ] Victory screen shows

### Automated Testing

Run unit tests:

```bash
cd assets/src
python -c "exec(open('../../tests/test_all.py').read())"
```

### Performance Testing

Check FPS:

```python
# Add to main.py run() loop
if frame_count % 60 == 0:
    print(f"FPS: {clock.get_fps():.2f}")
frame_count += 1
```

### Memory Testing

Check sprite counts:

```python
# Add to update_playing()
print(f"Sprites: {len(self.all_sprites)}")
print(f"Enemies: {len(self.enemies)}")
print(f"Bullets: {len(self.bullets)}")
```

---

## Code Style & Conventions

### Python Style

Following PEP 8 with some modifications:

- **Line Length:** 100 characters (not strict 79)
- **Indentation:** 4 spaces
- **Quotes:** Double quotes for strings
- **Naming:**
  - Classes: `PascalCase`
  - Functions/Methods: `snake_case`
  - Constants: `UPPER_SNAKE_CASE`
  - Private: `_leading_underscore`

### Documentation

- **Module Docstrings:** At top of each file
- **Class Docstrings:** For all classes
- **Method Docstrings:** For complex methods only
- **Comments:** Explain WHY, not WHAT

**Example:**
```python
class Enemy(pygame.sprite.Sprite):
    """Base enemy class with configurable behavior"""

    def setup_type(self):
        """Setup enemy based on type"""
        # Different enemy types need different stats
        if self.enemy_type == "basic":
            self.base_health = 50
```

### Variable Naming

- **Positions:** `x, y` or `pos_x, pos_y`
- **Velocities:** `velocity_x, velocity_y` (not `vx, vy`)
- **Booleans:** `is_`, `has_`, `can_` prefix
- **Groups:** Plural names (`enemies`, `bullets`)
- **Timers:** `_timer` suffix

### Import Order

1. Standard library
2. Third-party (pygame)
3. Local modules

```python
import sys
import random

import pygame

from utils import SCREEN_WIDTH
from player import Player
```

---

## Performance Considerations

### Current Performance

- **Target FPS:** 60
- **Actual FPS:** 55-60 (depends on hardware)
- **Sprite Count:** Up to ~50 sprites
- **Memory Usage:** ~50MB

### Optimization Techniques Used

1. **Sprite Groups:** Efficient batch rendering
2. **Kill() Method:** Proper cleanup of sprites
3. **Collision Detection:** Only check relevant groups
4. **Asset Caching:** Images loaded once
5. **Constant Frame Rate:** `clock.tick(60)`

### Performance Issues to Watch

#### 1. **Too Many Bullets**
**Symptom:** FPS drops when many bullets on screen
**Cause:** Each bullet checks collision every frame
**Solution:** Limit max bullets or cull off-screen bullets faster

```python
# Add to ContraGame
MAX_BULLETS = 50
if len(self.bullets) > MAX_BULLETS:
    oldest_bullet = self.bullets.sprites()[0]
    oldest_bullet.kill()
```

#### 2. **Memory Leak from Sprites**
**Symptom:** Memory usage increases over time
**Cause:** Sprites not removed from groups
**Solution:** Always use `sprite.kill()` instead of just removing from one group

#### 3. **Slow HUD Rendering**
**Symptom:** FPS drops during boss fights (health bar)
**Cause:** Creating new Font objects every frame
**Solution:** Cache font objects (already done in HUD class)

### Profiling

Use pygame's profiler:

```python
import cProfile
import pstats

profiler = cProfile.Profile()
profiler.enable()

# Run game loop

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats('cumulative')
stats.print_stats(20)
```

---

## Future Enhancements

### Priority 1 (High Impact)

1. **Save System**
   - Save high scores
   - Save game progress
   - Save settings
   - Implementation: JSON file in user directory

2. **More Levels**
   - Add levels 4-6
   - Different environments
   - New enemy types per level
   - Implementation: Extend Level class

3. **Background Music**
   - Menu music
   - Level music
   - Boss music
   - Implementation: pygame.mixer.music

4. **Particle Effects**
   - Explosion animations
   - Bullet trails
   - Power-up sparkles
   - Implementation: Particle class with sprite groups

### Priority 2 (Polish)

5. **Screen Shake**
   - On explosions
   - On player damage
   - Implementation: Camera offset

6. **Difficulty Settings**
   - Easy/Normal/Hard modes
   - Adjust enemy HP and damage
   - Implementation: Difficulty multipliers in utils.py

7. **More Power-ups**
   - Shield
   - Extra life
   - Bomb (clear screen)
   - Implementation: Extend PowerUp class

8. **Gamepad Support**
   - Controller input
   - Button remapping
   - Implementation: pygame.joystick

### Priority 3 (Major Features)

9. **Level Editor**
   - Place platforms
   - Set enemy spawn points
   - Test levels
   - Implementation: Separate editor.py

10. **Multiplayer**
    - Local co-op
    - Two players
    - Shared screen
    - Implementation: Second Player instance

11. **Achievements**
    - "No hit run"
    - "Speed runner"
    - "All power-ups"
    - Implementation: Achievement system class

12. **Procedural Levels**
    - Random level generation
    - Ensure playability
    - Implementation: Level generator algorithm

---

## Troubleshooting

### Common Problems

#### Problem: Game Window Doesn't Appear
**Symptoms:** Script runs but no window
**Causes:**
1. Display driver not available
2. Running on headless server
3. Display environment not set

**Solutions:**
```bash
# Check display
echo $DISPLAY

# Set display (Linux)
export DISPLAY=:0

# Use dummy driver for testing
export SDL_VIDEODRIVER=dummy
```

#### Problem: Sound Doesn't Work
**Symptoms:** No audio, warnings about ALSA
**Causes:**
1. No audio device
2. Audio server not running
3. Permissions issue

**Solutions:**
```bash
# Check audio
aplay -l

# Use dummy audio
export SDL_AUDIODRIVER=dummy

# Or disable in code
pygame.mixer.quit()
```

#### Problem: Low FPS
**Symptoms:** Choppy gameplay, FPS < 30
**Causes:**
1. Too many sprites
2. Slow hardware
3. Background processes

**Solutions:**
```python
# Reduce sprite count
MAX_ENEMIES_ALIVE = 5

# Lower resolution
SCREEN_WIDTH = 640
SCREEN_HEIGHT = 480

# Disable alpha (transparency)
self.image = pygame.Surface((w, h))  # Not convert_alpha()
```

#### Problem: Player Falls Through Floor
**Symptoms:** Player doesn't land on platforms
**Causes:**
1. Platform collision not working
2. Gravity too strong
3. Platform group empty

**Debug:**
```python
print(f"Platforms: {len(platforms)}")
print(f"Player Y: {player.rect.y}")
print(f"Player velocity_y: {player.velocity_y}")
print(f"On ground: {player.on_ground}")

# Check collisions
for p in platforms:
    if player.rect.colliderect(p.rect):
        print(f"Colliding with platform at {p.rect}")
```

**Solutions:**
1. Ensure platforms sprite group populated
2. Check platform.rect positions are valid
3. Reduce GRAVITY constant
4. Check collision logic in update_position()

#### Problem: Enemies Don't Spawn
**Symptoms:** No enemies appearing
**Causes:**
1. Spawn timer not expiring
2. Max enemies reached
3. Spawn position off-screen

**Debug:**
```python
print(f"Spawn timer: {level.spawn_timer}")
print(f"Enemies spawned: {level.enemies_spawned}/{level.max_enemies}")
print(f"Current enemies: {len(enemies)}")
```

**Solutions:**
1. Reset spawn_timer to 0 for immediate spawn
2. Check max_enemies value
3. Verify spawn position is on-screen

#### Problem: Boss Not Appearing
**Symptoms:** Boss doesn't spawn after enemies
**Causes:**
1. Not enough enemies killed
2. Wrong level number
3. Boss already spawned

**Debug:**
```python
print(f"Boss spawned: {boss_spawned}")
print(f"Enemies spawned: {level.enemies_spawned}/{level.max_enemies}")
print(f"Living enemies: {len(enemies)}")
print(f"Level number: {level_number}")
print(f"Has boss: {level.has_boss}")
```

**Solutions:**
1. Kill all enemies first
2. Ensure level 2 or 3
3. Check boss_spawned flag not stuck True

### Debug Mode

Add debug overlay:

```python
# Add to ContraGame class
DEBUG = True

def draw_debug(self):
    if not self.DEBUG:
        return

    font = pygame.font.Font(None, 20)

    debug_info = [
        f"FPS: {self.clock.get_fps():.1f}",
        f"Sprites: {len(self.all_sprites)}",
        f"Enemies: {len(self.enemies)}",
        f"Bullets: {len(self.bullets)}",
        f"Player HP: {self.player.health}",
        f"Player Pos: ({self.player.rect.x}, {self.player.rect.y})",
        f"On Ground: {self.player.on_ground}",
    ]

    y = 10
    for info in debug_info:
        text = font.render(info, True, (255, 255, 0))
        self.screen.blit(text, (SCREEN_WIDTH - 200, y))
        y += 20

# Call in draw_playing()
self.draw_debug()
```

### Logging System

Add comprehensive logging:

```python
import logging

# At top of main.py
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    filename='game.log'
)
logger = logging.getLogger('ContraGame')

# Use throughout code
logger.debug(f"Enemy spawned: {enemy.enemy_type}")
logger.info(f"Level {level_number} started")
logger.warning(f"Low FPS: {fps}")
logger.error(f"Failed to load image: {path}")
```

---

## Quick Reference

### Key Files to Modify

| To Change...           | Edit This File    | Method/Variable           |
|------------------------|-------------------|---------------------------|
| Player speed           | utils.py          | PLAYER_SPEED              |
| Jump height            | utils.py          | JUMP_STRENGTH             |
| Gravity                | utils.py          | GRAVITY                   |
| Enemy health           | enemy.py          | setup_type()              |
| Bullet damage          | utils.py          | BULLET_DAMAGE             |
| Power-up duration      | player.py         | weapon_duration           |
| Level platforms        | level.py          | create_platforms()        |
| Boss attack patterns   | boss.py           | attack_pattern_1/2/3()    |
| HUD layout             | hud.py            | draw()                    |
| Menu options           | game_state.py     | menu_options              |

### Important Constants

```python
# Screen
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Player
PLAYER_SPEED = 5
JUMP_STRENGTH = -15
PLAYER_MAX_HEALTH = 100
PLAYER_LIVES = 3

# Physics
GRAVITY = 0.8
PLAYER_MAX_FALL_SPEED = 20

# Combat
BULLET_SPEED = 15
BULLET_DAMAGE = 25
```

### Quick Debug Commands

```python
# God mode
player.lives = 999
player.invincible = True

# Spawn boss immediately
boss = Boss(600, 300, 1)
enemies.add(boss)

# Skip to level 3
self.start_level(3)

# Give power-up
player.add_powerup(POWERUP_SPREAD)

# Add score
player.add_score(10000)
```

---

## Contact & Support

For questions or issues:
- Check this IMPLEMENTATION.md first
- Review TEST_RESULTS.md for known working state
- Check GitHub issues (if repository public)
- Add logging to debug issues

**Happy Developing! 🎮**
