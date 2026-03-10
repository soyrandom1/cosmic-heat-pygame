""" Cosmic Heat - Main Game Module
A space shooter with weapon upgrades and wave-based gameplay. """

import sys
import pygame
import random

from controls import move_player, move_player_with_joystick
from classes.constants import WIDTH, HEIGHT, FPS, SHOOT_DELAY
from functions import show_game_over, music_background
from menu import show_menu

from classes.player import Player
from classes.bullets import Bullet
from classes.weapons import WeaponSystem, WeaponType, LaserBullet, HomingMissile
from classes.shop import Shop
from classes.wave_system import WaveSystem, WaveState
from classes.save_system import GameProgress
from classes.refill import BulletRefill, HealthRefill, DoubleRefill, ExtraScore
from classes.meteors import Meteors, Meteors2, BlackHole
from classes.explosions import Explosion, Explosion2
from classes.enemies import Enemy1, Enemy2
from classes.bosses import Boss1, Boss2, Boss3


pygame.init()
music_background()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
surface = pygame.Surface((WIDTH, HEIGHT))
pygame.display.set_caption("Cosmic Heat")
clock = pygame.time.Clock()

# Initialize game systems
weapon_system = WeaponSystem()
wave_system = WaveSystem()
game_progress = GameProgress()
game_progress.load_weapon_progress(weapon_system)

# Sprite groups
explosions = pygame.sprite.Group()
explosions2 = pygame.sprite.Group()
bullets = pygame.sprite.Group()
enemy1_group = pygame.sprite.Group()
enemy2_group = pygame.sprite.Group()
boss1_group = pygame.sprite.Group()
boss2_group = pygame.sprite.Group()
boss3_group = pygame.sprite.Group()
bullet_refill_group = pygame.sprite.Group()
health_refill_group = pygame.sprite.Group()
double_refill_group = pygame.sprite.Group()
meteor_group = pygame.sprite.Group()
meteor2_group = pygame.sprite.Group()
extra_score_group = pygame.sprite.Group()
black_hole_group = pygame.sprite.Group()
enemy2_bullets = pygame.sprite.Group()
boss1_bullets = pygame.sprite.Group()
boss2_bullets = pygame.sprite.Group()
boss3_bullets = pygame.sprite.Group()

# Boss health tracking
boss1_health = 150
boss1_health_bar_rect = pygame.Rect(0, 0, 150, 5)
boss1_spawned = False

boss2_health = 150
boss2_health_bar_rect = pygame.Rect(0, 0, 150, 5)
boss2_spawned = False

boss3_health = 200
boss3_health_bar_rect = pygame.Rect(0, 0, 200, 5)
boss3_spawned = False

# Background images
bg_y_shift = -HEIGHT
background_img = pygame.image.load('images/bg/background.jpg').convert()
background_img2 = pygame.image.load('images/bg/background2.png').convert()
background_img3 = pygame.image.load('images/bg/background3.png').convert()
background_img4 = pygame.image.load('images/bg/background4.png').convert()
background_top = background_img.copy()
current_image = background_img
new_background_activated = False

# Explosion images
explosion_images = [pygame.image.load(f"images/explosion/explosion{i}.png") for i in range(8)]
explosion2_images = [pygame.image.load(f"images/explosion2/explosion{i}.png") for i in range(18)]
explosion3_images = [pygame.image.load(f"images/explosion3/explosion{i}.png") for i in range(18)]

# Enemy images
enemy1_img = [
    pygame.image.load('images/enemy/enemy1_1.png').convert_alpha(),
    pygame.image.load('images/enemy/enemy1_2.png').convert_alpha(),
    pygame.image.load('images/enemy/enemy1_3.png').convert_alpha()
]
enemy2_img = [
    pygame.image.load('images/enemy/enemy2_1.png').convert_alpha(),
    pygame.image.load('images/enemy/enemy2_2.png').convert_alpha()
]
boss1_img = pygame.image.load('images/boss/boss1.png').convert_alpha()
boss2_img = pygame.image.load('images/boss/boss2_1.png').convert_alpha()
boss3_img = pygame.image.load('images/boss/boss3.png').convert_alpha()

# Refill images
health_refill_img = pygame.image.load('images/refill/health_refill.png').convert_alpha()
bullet_refill_img = pygame.image.load('images/refill/bullet_refill.png').convert_alpha()
double_refill_img = pygame.image.load('images/refill/double_refill.png').convert_alpha()

# Meteor images
meteor_imgs = [
    pygame.image.load('images/meteors/meteor_1.png').convert_alpha(),
    pygame.image.load('images/meteors/meteor_2.png').convert_alpha(),
    pygame.image.load('images/meteors/meteor_3.png').convert_alpha(),
    pygame.image.load('images/meteors/meteor_4.png').convert_alpha()
]
meteor2_imgs = [
    pygame.image.load('images/meteors/meteor2_1.png').convert_alpha(),
    pygame.image.load('images/meteors/meteor2_2.png').convert_alpha(),
    pygame.image.load('images/meteors/meteor2_3.png').convert_alpha(),
    pygame.image.load('images/meteors/meteor2_4.png').convert_alpha()
]
extra_score_img = pygame.image.load('images/score/score_coin.png').convert_alpha()
black_hole_imgs = [
    pygame.image.load('images/hole/black_hole.png').convert_alpha(),
    pygame.image.load('images/hole/black_hole2.png').convert_alpha()
]

# Player setup
initial_player_pos = (WIDTH // 2, HEIGHT - 100)
player = Player()
player_life = 200
bullet_counter = 200

# Game state
score = 0
hi_score = game_progress.hi_score
paused = False
running = True
is_shooting = False
last_shot_time = 0
frame_count = 0

# Joystick setup
joystick = None
if pygame.joystick.get_count() > 0:
    joystick = pygame.joystick.Joystick(0)
    joystick.init()

# Show menu on start
if show_menu:
    import menu
    menu.main()


def get_all_enemy_groups():
    """Return all enemy groups for homing missile targeting."""
    return [enemy1_group, enemy2_group, boss1_group, boss2_group, boss3_group]


def spawn_enemy(enemy_type):
    """Spawn an enemy based on type."""
    global boss1_spawned, boss2_spawned, boss3_spawned

    if enemy_type == "enemy1":
        enemy_img = random.choice(enemy1_img)
        enemy_object = Enemy1(
            random.randint(100, WIDTH - 50),
            random.randint(-HEIGHT, -50),
            enemy_img,
        )
        enemy1_group.add(enemy_object)

    elif enemy_type == "enemy2":
        enemy_img = random.choice(enemy2_img)
        enemy2_object = Enemy2(
            random.randint(200, WIDTH - 100),
            random.randint(-HEIGHT, -100),
            enemy_img,
        )
        enemy2_group.add(enemy2_object)

    elif enemy_type == "meteor":
        meteor_img = random.choice(meteor_imgs)
        meteor_object = Meteors(
            random.randint(0, 50),
            random.randint(0, 50),
            meteor_img,
        )
        meteor_group.add(meteor_object)

    elif enemy_type == "meteor2":
        meteor2_img = random.choice(meteor2_imgs)
        meteor2_object = Meteors2(
            random.randint(100, WIDTH - 50),
            random.randint(-HEIGHT, -50 - meteor2_img.get_rect().height),
            meteor2_img,
        )
        meteor2_group.add(meteor2_object)

    elif enemy_type == "boss1" and not boss1_spawned:
        pygame.mixer.Sound('game_sounds/warning.mp3').play()
        boss1_object = Boss1(
            random.randint(200, WIDTH - 100),
            random.randint(-HEIGHT, -100),
            boss1_img,
        )
        boss1_group.add(boss1_object)
        boss1_spawned = True

    elif enemy_type == "boss2" and not boss2_spawned:
        pygame.mixer.Sound('game_sounds/warning.mp3').play()
        boss2_object = Boss2(
            random.randint(200, WIDTH - 100),
            random.randint(-HEIGHT, -100),
            boss2_img,
        )
        boss2_group.add(boss2_object)
        boss2_spawned = True

    elif enemy_type == "boss3" and not boss3_spawned:
        pygame.mixer.Sound('game_sounds/warning.mp3').play()
        boss3_object = Boss3(
            random.randint(200, WIDTH - 100),
            random.randint(-HEIGHT, -100),
            boss3_img,
        )
        boss3_group.add(boss3_object)
        boss3_spawned = True


def clear_all_groups():
    """Clear all sprite groups."""
    bullets.empty()
    bullet_refill_group.empty()
    health_refill_group.empty()
    double_refill_group.empty()
    extra_score_group.empty()
    black_hole_group.empty()
    meteor_group.empty()
    meteor2_group.empty()
    enemy1_group.empty()
    enemy2_group.empty()
    boss1_group.empty()
    boss2_group.empty()
    boss3_group.empty()
    explosions.empty()
    explosions2.empty()
    enemy2_bullets.empty()
    boss1_bullets.empty()
    boss2_bullets.empty()
    boss3_bullets.empty()


def reset_game():
    """Reset game state for new game."""
    global boss1_spawned, boss2_spawned, boss3_spawned
    global boss1_health, boss2_health, boss3_health
    global score, player_life, bullet_counter
    global current_image, background_top, new_background_activated

    boss1_spawned = False
    boss1_health = 150
    boss2_spawned = False
    boss2_health = 150
    boss3_spawned = False
    boss3_health = 200
    score = 0
    player_life = 200
    bullet_counter = 200
    player.rect.topleft = initial_player_pos
    clear_all_groups()
    wave_system.reset()

    current_image = background_img
    background_top = background_img.copy()
    new_background_activated = False


def handle_bullet_collision(enemy, points_value, explosion_group, explosion_imgs, drop_chance=0.1):
    """Handle bullet hitting an enemy, return points earned."""
    global score

    for bullet in bullets:
        if enemy.rect.colliderect(bullet.rect):
            # Handle laser piercing
            if isinstance(bullet, LaserBullet):
                if not bullet.can_hit(enemy):
                    continue
            else:
                bullet.kill()

            explosion = Explosion(enemy.rect.center, explosion_imgs)
            explosion_group.add(explosion)
            enemy.kill()
            score += points_value
            wave_system.enemy_killed(points_value)

            # Drop refills
            if random.random() < drop_chance:
                if random.random() < 0.5:
                    refill = BulletRefill(enemy.rect.centerx, enemy.rect.centery, bullet_refill_img)
                    bullet_refill_group.add(refill)
                else:
                    refill = HealthRefill(random.randint(50, WIDTH - 30), random.randint(-HEIGHT, -30), health_refill_img)
                    health_refill_group.add(refill)

            return points_value
    return 0


def draw_weapon_indicator():
    """Draw current weapon type on HUD."""
    font = pygame.font.SysFont('Impact', 18)
    weapon_names = {
        WeaponType.BASIC: "BASIC",
        WeaponType.SPREAD: "SPREAD",
        WeaponType.LASER: "LASER",
        WeaponType.HOMING: "HOMING",
    }
    weapon_colors = {
        WeaponType.BASIC: (200, 200, 200),
        WeaponType.SPREAD: (255, 165, 0),
        WeaponType.LASER: (0, 255, 255),
        WeaponType.HOMING: (100, 255, 100),
    }

    current = weapon_system.current_weapon
    level = weapon_system.get_weapon_level(current)
    name = weapon_names.get(current, "UNKNOWN")
    color = weapon_colors.get(current, (255, 255, 255))

    text = font.render(f"{name} Lv.{level}", True, color)
    screen.blit(text, (15, 75))

    # Show available weapons hint
    available = weapon_system.get_available_weapons()
    if len(available) > 1:
        hint = font.render("Q/E: Switch Weapon", True, (150, 150, 150))
        screen.blit(hint, (15, 95))


# Start first wave
wave_system.start_new_wave()

# Main game loop
while running:
    frame_count += 1

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not paused:
                if bullet_counter > 0:
                    enemy_groups = get_all_enemy_groups()
                    bullets_used = weapon_system.fire(player.rect.centerx, player.rect.top, bullets, enemy_groups)
                    bullet_counter = max(0, bullet_counter - bullets_used)
                    is_shooting = True

            elif event.key == pygame.K_ESCAPE:
                sys.exit(0)
            elif event.key == pygame.K_p or event.key == pygame.K_PAUSE:
                paused = not paused
            elif event.key == pygame.K_q and not paused:
                weapon_system.switch_weapon(-1)
            elif event.key == pygame.K_e and not paused:
                weapon_system.switch_weapon(1)
            elif not paused:
                if event.key == pygame.K_LEFT:
                    player.move_left()
                elif event.key == pygame.K_RIGHT:
                    player.move_right()
                elif event.key == pygame.K_UP:
                    player.move_up()
                elif event.key == pygame.K_DOWN:
                    player.move_down()

        elif event.type == pygame.KEYUP:
            if event.key == pygame.K_SPACE and player.original_image is not None:
                player.image = player.original_image.copy()
                is_shooting = False
            elif not paused:
                if event.key == pygame.K_LEFT:
                    player.stop_left()
                elif event.key == pygame.K_RIGHT:
                    player.stop_right()
                elif event.key == pygame.K_UP:
                    player.stop_up()
                elif event.key == pygame.K_DOWN:
                    player.stop_down()

        elif event.type == pygame.JOYBUTTONDOWN:
            if event.button == 0 and not paused:
                is_shooting = True
                if bullet_counter > 0:
                    enemy_groups = get_all_enemy_groups()
                    bullets_used = weapon_system.fire(player.rect.centerx, player.rect.top, bullets, enemy_groups)
                    bullet_counter = max(0, bullet_counter - bullets_used)
            elif event.button == 7:
                paused = not paused
            elif event.button == 4:  # LB
                weapon_system.switch_weapon(-1)
            elif event.button == 5:  # RB
                weapon_system.switch_weapon(1)
        elif event.type == pygame.JOYBUTTONUP:
            if event.button == 0 and player.original_image is not None:
                is_shooting = False

    # Continuous fire while holding button
    if is_shooting and not paused and bullet_counter > 0:
        if weapon_system.can_fire(pygame.time.get_ticks()):
            enemy_groups = get_all_enemy_groups()
            bullets_used = weapon_system.fire(player.rect.centerx, player.rect.top, bullets, enemy_groups)
            bullet_counter = max(0, bullet_counter - bullets_used)

    if joystick:
        if not paused:
            move_player_with_joystick(joystick, player)

    # Pause screen
    if paused:
        font = pygame.font.SysFont('Comic Sans MS', 40)
        text = font.render("PAUSE", True, (255, 255, 255))
        text_rect = text.get_rect(center=(WIDTH / 2, HEIGHT / 2))
        screen.blit(text, text_rect)
        pygame.display.flip()
        continue

    keys = pygame.key.get_pressed()

    if not paused:
        move_player(keys, player)

    screen.blit(current_image, (0, bg_y_shift))
    background_top_rect = background_top.get_rect(topleft=(0, bg_y_shift))
    background_top_rect.top = bg_y_shift + HEIGHT
    screen.blit(background_top, background_top_rect)

    # Background scrolling
    bg_y_shift += 1
    if bg_y_shift >= 0:
        bg_y_shift = -HEIGHT

    if wave_system.current_wave > 5:
        bg_y_shift += 1
    if wave_system.current_wave > 10:
        bg_y_shift += 1

    # Background transitions based on wave
    if wave_system.current_wave >= 3 and not new_background_activated:
        current_image = background_img2
        background_top = background_img2.copy()
        new_background_activated = True

    if wave_system.current_wave >= 8:
        current_image = background_img3
        background_top = background_img3.copy()

    if wave_system.current_wave >= 12:
        current_image = background_img4
        background_top = background_img4.copy()

    screen.blit(current_image, (0, bg_y_shift))
    background_top_rect = background_top.get_rect(topleft=(0, bg_y_shift))
    background_top_rect.top = bg_y_shift + HEIGHT
    screen.blit(background_top, background_top_rect)

    # Update high score
    if score > hi_score:
        hi_score = score
        game_progress.update_hi_score(score)

    # Wave system updates
    if wave_system.is_active():
        enemies_to_spawn = wave_system.update(frame_count)
        for enemy_type in enemies_to_spawn:
            spawn_enemy(enemy_type)

    # Check for wave completion and shop opening
    if wave_system.should_open_shop():
        wave_system.open_shop()
        bonus = wave_system.get_wave_bonus()
        score += bonus
        game_progress.complete_wave(wave_system.current_wave)
        game_progress.add_points(wave_system.wave_score + bonus)
        game_progress.save_weapon_progress(weapon_system)

        shop = Shop(screen, weapon_system)
        score = shop.run(score, wave_system.current_wave)

        game_progress.save_weapon_progress(weapon_system)
        wave_system.close_shop()

        # Reset boss spawned flags for next appearance
        if wave_system.current_wave >= 5:
            boss1_spawned = False
            boss1_health = 150 + wave_system.current_wave * 10
        if wave_system.current_wave >= 10:
            boss2_spawned = False
            boss2_health = 150 + wave_system.current_wave * 10
        if wave_system.current_wave >= 15:
            boss3_spawned = False
            boss3_health = 200 + wave_system.current_wave * 10

        wave_system.start_new_wave()

    # Game over check
    if player_life <= 0:
        game_progress.update_hi_score(score)
        game_progress.save_weapon_progress(weapon_system)
        show_game_over(score)
        reset_game()
        wave_system.start_new_wave()

    pygame.display.flip()
    clock.tick(FPS)

pygame.mixer.music.stop()
pygame.quit()
sys.exit()
