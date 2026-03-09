"""
Cosmic Heat - Main Game Module
A space shooter with weapon upgrades and wave-based gameplay.
"""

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

    # Random extra score spawns
    if random.randint(0, 100) == 0:
        extra_score = ExtraScore(
            random.randint(50, WIDTH - 50),
            random.randint(-HEIGHT, -50 - extra_score_img.get_rect().height),
            extra_score_img,
        )
        extra_score_group.add(extra_score)

    # Random black hole spawns (higher waves only)
    if wave_system.current_wave > 3 and random.randint(0, 500) == 0:
        black_hole_img = random.choice(black_hole_imgs)
        black_hole_object = BlackHole(
            random.randint(100, WIDTH - 50),
            random.randint(-HEIGHT, -50 - black_hole_img.get_rect().height),
            black_hole_img,
        )
        black_hole_group.add(black_hole_object)

    # Game over check
    if player_life <= 0:
        game_progress.update_hi_score(score)
        game_progress.save_weapon_progress(weapon_system)
        show_game_over(score)
        reset_game()
        wave_system.start_new_wave()

    # Black holes
    for black_hole_object in black_hole_group:
        black_hole_object.update()
        black_hole_object.draw(screen)

        if black_hole_object.rect.colliderect(player.rect):
            player_life -= 1
            black_hole_object.sound_effect.play()

    # Bullet refills
    for bullet_refill in bullet_refill_group:
        bullet_refill.update()
        bullet_refill.draw(screen)

        if player.rect.colliderect(bullet_refill.rect):
            if bullet_counter < 200:
                bullet_counter += 50
                if bullet_counter > 200:
                    bullet_counter = 200
            bullet_refill.kill()
            bullet_refill.sound_effect.play()

    # Health refills
    for health_refill in health_refill_group:
        health_refill.update()
        health_refill.draw(screen)

        if player.rect.colliderect(health_refill.rect):
            if player_life < 200:
                player_life += 50
                if player_life > 200:
                    player_life = 200
            health_refill.kill()
            health_refill.sound_effect.play()

    # Extra score pickups
    for extra_score in extra_score_group:
        extra_score.update()
        extra_score.draw(screen)

        if player.rect.colliderect(extra_score.rect):
            score += 20
            extra_score.kill()
            extra_score.sound_effect.play()

        # Speed up based on wave
        extra_score.speed = 1 + wave_system.current_wave // 3

    # Double refills
    for double_refill in double_refill_group:
        double_refill.update()
        double_refill.draw(screen)

        if player.rect.colliderect(double_refill.rect):
            if player_life < 200:
                player_life += 50
                if player_life > 200:
                    player_life = 200
            if bullet_counter < 200:
                bullet_counter += 50
                if bullet_counter > 200:
                    bullet_counter = 200
            double_refill.kill()
            double_refill.sound_effect.play()

    # Meteors
    for meteor_object in meteor_group:
        meteor_object.update()
        meteor_object.draw(screen)

        if meteor_object.rect.colliderect(player.rect):
            player_life -= 10
            explosion = Explosion(meteor_object.rect.center, explosion_images)
            explosions.add(explosion)
            meteor_object.kill()
            score += 50
            wave_system.enemy_killed(50)

        for bullet in bullets:
            if meteor_object.rect.colliderect(bullet.rect):
                if isinstance(bullet, LaserBullet):
                    if not bullet.can_hit(meteor_object):
                        continue
                else:
                    bullet.kill()
                
                explosion = Explosion(meteor_object.rect.center, explosion_images)
                explosions.add(explosion)
                meteor_object.kill()
                score += 80
                wave_system.enemy_killed(80)

                if random.randint(0, 10) == 0:
                    double_refill = DoubleRefill(
                        meteor_object.rect.centerx,
                        meteor_object.rect.centery,
                        double_refill_img,
                    )
                    double_refill_group.add(double_refill)
                break

        meteor_object.speed = 2 + wave_system.current_wave // 2

    # Meteors2
    for meteor2_object in meteor2_group:
        meteor2_object.update()
        meteor2_object.draw(screen)

        if meteor2_object.rect.colliderect(player.rect):
            player_life -= 10
            explosion = Explosion(meteor2_object.rect.center, explosion_images)
            explosions.add(explosion)
            meteor2_object.kill()
            score += 20
            wave_system.enemy_killed(20)

        for bullet in bullets:
            if meteor2_object.rect.colliderect(bullet.rect):
                if isinstance(bullet, LaserBullet):
                    if not bullet.can_hit(meteor2_object):
                        continue
                else:
                    bullet.kill()
                
                explosion = Explosion(meteor2_object.rect.center, explosion_images)
                explosions.add(explosion)
                meteor2_object.kill()
                score += 40
                wave_system.enemy_killed(40)

                if random.randint(0, 20) == 0:
                    double_refill = DoubleRefill(
                        meteor2_object.rect.centerx,
                        meteor2_object.rect.centery,
                        double_refill_img,
                    )
                    double_refill_group.add(double_refill)
                break

        meteor2_object.speed = 2 + wave_system.current_wave // 3

    # Enemy1
    for enemy_object in enemy1_group:
        enemy_object.update(enemy1_group)
        enemy1_group.draw(screen)

        if enemy_object.rect.colliderect(player.rect):
            player_life -= 10
            explosion = Explosion(enemy_object.rect.center, explosion_images)
            explosions.add(explosion)
            enemy_object.kill()
            score += 20
            wave_system.enemy_killed(20)

        for bullet in bullets:
            if enemy_object.rect.colliderect(bullet.rect):
                if isinstance(bullet, LaserBullet):
                    if not bullet.can_hit(enemy_object):
                        continue
                else:
                    bullet.kill()
                
                explosion = Explosion(enemy_object.rect.center, explosion_images)
                explosions.add(explosion)
                enemy_object.kill()
                score += 50
                wave_system.enemy_killed(50)

                if random.randint(0, 8) == 0:
                    bullet_refill = BulletRefill(
                        enemy_object.rect.centerx,
                        enemy_object.rect.centery,
                        bullet_refill_img,
                    )
                    bullet_refill_group.add(bullet_refill)

                if random.randint(0, 8) == 0:
                    health_refill = HealthRefill(
                        random.randint(50, WIDTH - 30),
                        random.randint(-HEIGHT, -30),
                        health_refill_img,
                    )
                    health_refill_group.add(health_refill)
                break

    # Enemy2
    for enemy2_object in enemy2_group:
        enemy2_object.update(enemy2_group, enemy2_bullets, player)
        enemy2_group.draw(screen)
        enemy2_bullets.update()
        enemy2_bullets.draw(screen)

        if enemy2_object.rect.colliderect(player.rect):
            player_life -= 40
            explosion2 = Explosion2(enemy2_object.rect.center, explosion2_images)
            explosions2.add(explosion2)
            enemy2_object.kill()
            score += 20
            wave_system.enemy_killed(20)

        for bullet in bullets:
            if enemy2_object.rect.colliderect(bullet.rect):
                if isinstance(bullet, LaserBullet):
                    if not bullet.can_hit(enemy2_object):
                        continue
                else:
                    bullet.kill()
                
                explosion2 = Explosion2(enemy2_object.rect.center, explosion2_images)
                explosions2.add(explosion2)
                enemy2_object.kill()
                score += 80
                wave_system.enemy_killed(80)

                if random.randint(0, 20) == 0:
                    double_refill = DoubleRefill(
                        enemy2_object.rect.centerx,
                        enemy2_object.rect.centery,
                        double_refill_img,
                    )
                    double_refill_group.add(double_refill)
                break

        for enemy2_bullet in enemy2_bullets:
            if enemy2_bullet.rect.colliderect(player.rect):
                player_life -= 10
                explosion = Explosion(player.rect.center, explosion3_images)
                explosions.add(explosion)
                enemy2_bullet.kill()

    # Boss1
    for boss1_object in boss1_group:
        boss1_object.update(boss1_bullets, player)
        boss1_group.draw(screen)
        boss1_bullets.update()
        boss1_bullets.draw(screen)

        if boss1_object.rect.colliderect(player.rect):
            player_life -= 20
            explosion = Explosion2(boss1_object.rect.center, explosion2_images)
            explosions2.add(explosion)

        for bullet in bullets:
            if boss1_object.rect.colliderect(bullet.rect):
                if isinstance(bullet, LaserBullet):
                    if not bullet.can_hit(boss1_object):
                        continue
                    damage = bullet.damage
                else:
                    damage = getattr(bullet, 'damage', 5)
                    bullet.kill()
                
                explosion2 = Explosion(boss1_object.rect.center, explosion2_images)
                explosions2.add(explosion2)
                boss1_health -= damage
                
                if boss1_health <= 0:
                    explosion = Explosion2(boss1_object.rect.center, explosion3_images)
                    explosions.add(explosion)
                    boss1_object.kill()
                    score += 400
                    wave_system.enemy_killed(400)

                    if random.randint(0, 5) == 0:
                        double_refill = DoubleRefill(
                            boss1_object.rect.centerx,
                            boss1_object.rect.centery,
                            double_refill_img,
                        )
                        double_refill_group.add(double_refill)

        for boss1_bullet in boss1_bullets:
            if boss1_bullet.rect.colliderect(player.rect):
                player_life -= 20
                explosion = Explosion(player.rect.center, explosion3_images)
                explosions.add(explosion)
                boss1_bullet.kill()

    if boss1_group:
        boss1_object = boss1_group.sprites()[0]
        boss1_health_bar_rect.center = (boss1_object.rect.centerx, boss1_object.rect.top - 5)
        pygame.draw.rect(screen, (255, 0, 0), boss1_health_bar_rect)
        health_width = max(0, boss1_health)
        pygame.draw.rect(screen, (0, 255, 0), (boss1_health_bar_rect.left, boss1_health_bar_rect.top, health_width, boss1_health_bar_rect.height))

    # Boss2
    for boss2_object in boss2_group:
        boss2_object.update(boss2_bullets, player)
        boss2_group.draw(screen)
        boss2_bullets.update()
        boss2_bullets.draw(screen)

        if boss2_object.rect.colliderect(player.rect):
            player_life -= 2
            explosion2 = Explosion2(boss2_object.rect.center, explosion2_images)
            explosions2.add(explosion2)

        for bullet in bullets:
            if boss2_object.rect.colliderect(bullet.rect):
                if isinstance(bullet, LaserBullet):
                    if not bullet.can_hit(boss2_object):
                        continue
                    damage = bullet.damage
                else:
                    damage = getattr(bullet, 'damage', 8)
                    bullet.kill()
                
                explosion2 = Explosion2(boss2_object.rect.center, explosion2_images)
                explosions2.add(explosion2)
                boss2_health -= damage
                
                if boss2_health <= 0:
                    explosion2 = Explosion2(boss2_object.rect.center, explosion3_images)
                    explosions2.add(explosion2)
                    boss2_object.kill()
                    score += 800
                    wave_system.enemy_killed(800)

                    if random.randint(0, 5) == 0:
                        double_refill = DoubleRefill(
                            boss2_object.rect.centerx,
                            boss2_object.rect.centery,
                            double_refill_img,
                        )
                        double_refill_group.add(double_refill)

        for boss2_bullet in boss2_bullets:
            if boss2_bullet.rect.colliderect(player.rect):
                player_life -= 20
                explosion = Explosion(player.rect.center, explosion3_images)
                explosions.add(explosion)
                boss2_bullet.kill()

    if boss2_group:
        boss2_object = boss2_group.sprites()[0]
        boss2_health_bar_rect.center = (boss2_object.rect.centerx, boss2_object.rect.top - 5)
        pygame.draw.rect(screen, (255, 0, 0), boss2_health_bar_rect)
        health_width = max(0, boss2_health)
        pygame.draw.rect(screen, (0, 255, 0), (boss2_health_bar_rect.left, boss2_health_bar_rect.top, health_width, boss2_health_bar_rect.height))

    # Boss3
    for boss3_object in boss3_group:
        boss3_object.update(boss3_bullets, player)
        boss3_group.draw(screen)
        boss3_bullets.update()
        boss3_bullets.draw(screen)

        if boss3_object.rect.colliderect(player.rect):
            player_life -= 1
            explosion2 = Explosion2(boss3_object.rect.center, explosion2_images)
            explosions2.add(explosion2)

        for bullet in bullets:
            if boss3_object.rect.colliderect(bullet.rect):
                if isinstance(bullet, LaserBullet):
                    if not bullet.can_hit(boss3_object):
                        continue
                    damage = bullet.damage
                else:
                    damage = getattr(bullet, 'damage', 6)
                    bullet.kill()
                
                explosion2 = Explosion2(boss3_object.rect.center, explosion2_images)
                explosions2.add(explosion2)
                boss3_health -= damage
                
                if boss3_health <= 0:
                    explosion2 = Explosion2(boss3_object.rect.center, explosion3_images)
                    explosions2.add(explosion2)
                    boss3_object.kill()
                    score += 1000
                    wave_system.enemy_killed(1000)

                    if random.randint(0, 5) == 0:
                        double_refill = DoubleRefill(
                            boss3_object.rect.centerx,
                            boss3_object.rect.centery,
                            double_refill_img,
                        )
                        double_refill_group.add(double_refill)

        for boss3_bullet in boss3_bullets:
            if boss3_bullet.rect.colliderect(player.rect):
                player_life -= 20
                explosion = Explosion(player.rect.center, explosion3_images)
                explosions.add(explosion)
                boss3_bullet.kill()

    if boss3_group:
        boss3_object = boss3_group.sprites()[0]
        boss3_health_bar_rect.center = (boss3_object.rect.centerx, boss3_object.rect.top - 5)
        pygame.draw.rect(screen, (255, 0, 0), boss3_health_bar_rect)
        health_width = max(0, boss3_health)
        pygame.draw.rect(screen, (0, 255, 0), (boss3_health_bar_rect.left, boss3_health_bar_rect.top, health_width, boss3_health_bar_rect.height))

    # Draw player
    player_image_copy = player.image.copy()
    screen.blit(player_image_copy, player.rect)

    # Draw explosions
    for explosion in explosions:
        explosion.update()
        screen.blit(explosion.image, explosion.rect)

    for explosion2 in explosions2:
        explosion2.update()
        screen.blit(explosion2.image, explosion2.rect)

    # Update bullets and handle homing missile targeting
    for bullet in bullets:
        if isinstance(bullet, HomingMissile):
            bullet.find_target(get_all_enemy_groups())
        bullet.update()
        screen.blit(bullet.image, bullet.rect)

        if bullet.rect.bottom < 0:
            bullet.kill()

    # Draw HUD - Life bar
    player_life_surface = pygame.Surface((200, 25), pygame.SRCALPHA, 32)
    player_life_surface.set_alpha(216)

    player_life_bar_width = int(player_life / 200 * 200)
    player_life_bar_width = max(0, min(player_life_bar_width, 200))

    player_life_bar = pygame.Surface((player_life_bar_width, 30), pygame.SRCALPHA, 32)
    player_life_bar.set_alpha(216)

    life_bar_image = pygame.image.load("images/life_bar.png").convert_alpha()

    if player_life > 50:
        player_life_bar.fill((152, 251, 152))
    else:
        player_life_bar.fill((0, 0, 0))

    player_life_surface.blit(life_bar_image, (0, 0))
    player_life_surface.blit(player_life_bar, (35, 0))

    life_x_pos = 10
    screen.blit(player_life_surface, (life_x_pos, 10))

    # Draw HUD - Bullet bar
    bullet_counter_surface = pygame.Surface((200, 25), pygame.SRCALPHA, 32)
    bullet_counter_surface.set_alpha(216)
    bullet_counter_bar = pygame.Surface(((bullet_counter / 200) * 200, 30), pygame.SRCALPHA, 32)
    bullet_counter_bar.set_alpha(216)
    bullet_bar_image = pygame.image.load("images/bullet_bar.png").convert_alpha()
    if bullet_counter > 50:
        bullet_counter_bar.fill((255, 23, 23))
    else:
        bullet_counter_bar.fill((0, 0, 0))
    bullet_counter_surface.blit(bullet_bar_image, (0, 0))
    bullet_counter_surface.blit(bullet_counter_bar, (35, 0))
    bullet_x_pos = 10
    bullet_y_pos = player_life_surface.get_height() + 20
    screen.blit(bullet_counter_surface, (bullet_x_pos, bullet_y_pos))

    # Draw weapon indicator
    draw_weapon_indicator()

    # Draw score
    score_surface = pygame.font.SysFont('Comic Sans MS', 30).render(f'{score}', True, (238, 232, 170))
    score_image_rect = score_surface.get_rect()
    score_image_rect.x, score_image_rect.y = WIDTH - score_image_rect.width - extra_score_img.get_width() - 10, 10

    screen.blit(extra_score_img, (score_image_rect.right + 5, score_image_rect.centery - extra_score_img.get_height()//2))
    screen.blit(score_surface, score_image_rect)

    # Draw high score
    hi_score_surface = pygame.font.SysFont('Comic Sans MS', 20).render(f'HI-SCORE: {hi_score}', True, (255, 255, 255))
    hi_score_surface.set_alpha(128)
    hi_score_x_pos = (screen.get_width() - hi_score_surface.get_width()) // 2
    hi_score_y_pos = 0
    screen.blit(hi_score_surface, (hi_score_x_pos, hi_score_y_pos))

    # Draw wave system HUD
    wave_system.draw_hud(screen)
    wave_system.draw_wave_banner(screen)
    wave_system.draw_wave_complete(screen, wave_system.get_wave_bonus())

    pygame.display.flip()
    clock.tick(FPS)

pygame.mixer.music.stop()
pygame.quit()
sys.exit()
