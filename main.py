import sys
import pygame
import random

from controls import move_player, move_player_with_joystick
from classes.constants import WIDTH, HEIGHT, FPS, SHOOT_DELAY
from functions import show_game_over, music_background
from menu import main as show_menu

from classes.player import Player
from classes.bullets import Bullet
from classes.weapons import WeaponSystem, WeaponType, LaserBullet, HomingMissile
from classes.bullet_pool import BulletPoolManager, PooledLaserBullet, PooledHomingMissile
from classes.shop import Shop
from classes.wave_system import WaveSystem, WaveState
from classes.save_system import GameProgress, SaveSlotManager
from classes.refill import BulletRefill, HealthRefill, DoubleRefill, ExtraScore
from classes.meteors import Meteors, Meteors2, BlackHole
from classes.explosions import Explosion, Explosion2
from classes.enemies import Enemy1, Enemy2
from classes.bosses import Boss1, Boss2, Boss3


pygame.init()


class GameStateManager:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.surface = pygame.Surface((WIDTH, HEIGHT))
        pygame.display.set_caption("Cosmic Heat")
        self.clock = pygame.time.Clock()
        
        self.weapon_system = None
        self.wave_system = None
        self.game_progress = None
        self.pool_manager = BulletPoolManager.get_instance()
        
        self._init_sprite_groups()
        self._load_images()
        self._init_boss_state()
        self._init_background()
        self._init_player()
        self._init_game_state()
        self._init_joystick()
    
    def _init_sprite_groups(self):
        self.explosions = pygame.sprite.Group()
        self.explosions2 = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.enemy1_group = pygame.sprite.Group()
        self.enemy2_group = pygame.sprite.Group()
        self.boss1_group = pygame.sprite.Group()
        self.boss2_group = pygame.sprite.Group()
        self.boss3_group = pygame.sprite.Group()
        self.bullet_refill_group = pygame.sprite.Group()
        self.health_refill_group = pygame.sprite.Group()
        self.double_refill_group = pygame.sprite.Group()
        self.meteor_group = pygame.sprite.Group()
        self.meteor2_group = pygame.sprite.Group()
        self.extra_score_group = pygame.sprite.Group()
        self.black_hole_group = pygame.sprite.Group()
        self.enemy2_bullets = pygame.sprite.Group()
        self.boss1_bullets = pygame.sprite.Group()
        self.boss2_bullets = pygame.sprite.Group()
        self.boss3_bullets = pygame.sprite.Group()
    
    def _load_images(self):
        self.explosion_images = [pygame.image.load(f"images/explosion/explosion{i}.png") for i in range(8)]
        self.explosion2_images = [pygame.image.load(f"images/explosion2/explosion{i}.png") for i in range(18)]
        self.explosion3_images = [pygame.image.load(f"images/explosion3/explosion{i}.png") for i in range(18)]
        
        self.enemy1_img = [
            pygame.image.load('images/enemy/enemy1_1.png').convert_alpha(),
            pygame.image.load('images/enemy/enemy1_2.png').convert_alpha(),
            pygame.image.load('images/enemy/enemy1_3.png').convert_alpha()
        ]
        self.enemy2_img = [
            pygame.image.load('images/enemy/enemy2_1.png').convert_alpha(),
            pygame.image.load('images/enemy/enemy2_2.png').convert_alpha()
        ]
        self.boss1_img = pygame.image.load('images/boss/boss1.png').convert_alpha()
        self.boss2_img = pygame.image.load('images/boss/boss2_1.png').convert_alpha()
        self.boss3_img = pygame.image.load('images/boss/boss3.png').convert_alpha()
        
        self.health_refill_img = pygame.image.load('images/refill/health_refill.png').convert_alpha()
        self.bullet_refill_img = pygame.image.load('images/refill/bullet_refill.png').convert_alpha()
        self.double_refill_img = pygame.image.load('images/refill/double_refill.png').convert_alpha()
        
        self.meteor_imgs = [
            pygame.image.load('images/meteors/meteor_1.png').convert_alpha(),
            pygame.image.load('images/meteors/meteor_2.png').convert_alpha(),
            pygame.image.load('images/meteors/meteor_3.png').convert_alpha(),
            pygame.image.load('images/meteors/meteor_4.png').convert_alpha()
        ]
        self.meteor2_imgs = [
            pygame.image.load('images/meteors/meteor2_1.png').convert_alpha(),
            pygame.image.load('images/meteors/meteor2_2.png').convert_alpha(),
            pygame.image.load('images/meteors/meteor2_3.png').convert_alpha(),
            pygame.image.load('images/meteors/meteor2_4.png').convert_alpha()
        ]
        self.extra_score_img = pygame.image.load('images/score/score_coin.png').convert_alpha()
        self.black_hole_imgs = [
            pygame.image.load('images/hole/black_hole.png').convert_alpha(),
            pygame.image.load('images/hole/black_hole2.png').convert_alpha()
        ]
    
    def _init_boss_state(self):
        self.boss1_health = 150
        self.boss1_health_bar_rect = pygame.Rect(0, 0, 150, 5)
        self.boss1_spawned = False
        
        self.boss2_health = 150
        self.boss2_health_bar_rect = pygame.Rect(0, 0, 150, 5)
        self.boss2_spawned = False
        
        self.boss3_health = 200
        self.boss3_health_bar_rect = pygame.Rect(0, 0, 200, 5)
        self.boss3_spawned = False
    
    def _init_background(self):
        self.bg_y_shift = -HEIGHT
        self.background_img = pygame.image.load('images/bg/background.jpg').convert()
        self.background_img2 = pygame.image.load('images/bg/background2.png').convert()
        self.background_img3 = pygame.image.load('images/bg/background3.png').convert()
        self.background_img4 = pygame.image.load('images/bg/background4.png').convert()
        self.background_top = self.background_img.copy()
        self.current_image = self.background_img
        self.new_background_activated = False
    
    def _init_player(self):
        self.initial_player_pos = (WIDTH // 2, HEIGHT - 100)
        self.player = Player()
        self.player_life = 200
        self.bullet_counter = 200
    
    def _init_game_state(self):
        self.score = 0
        self.coins = 0
        self.hi_score = 0
        self.paused = False
        self.running = True
        self.is_shooting = False
        self.last_shot_time = 0
        self.frame_count = 0
    
    def _init_joystick(self):
        self.joystick = None
        if pygame.joystick.get_count() > 0:
            self.joystick = pygame.joystick.Joystick(0)
            self.joystick.init()
    
    def init_game_systems(self, slot_id=None, is_new_game=True):
        self.weapon_system = WeaponSystem(use_pooling=True)
        self.wave_system = WaveSystem()
        self.game_progress = GameProgress()
        
        if is_new_game:
            if slot_id:
                self.game_progress.start_new_game(slot_id)
        else:
            if slot_id:
                self.game_progress.load_from_slot(slot_id)
                self.game_progress.load_weapon_progress(self.weapon_system)
                self.game_progress.load_wave_progress(self.wave_system)
                self.score = self.game_progress.score
                self.coins = self.game_progress.coins
                self.player_life = self.game_progress.player_life
                self.bullet_counter = self.game_progress.bullet_counter
        
        self.hi_score = self.game_progress.hi_score
    
    def get_all_enemy_groups(self):
        return [self.enemy1_group, self.enemy2_group, self.boss1_group, self.boss2_group, self.boss3_group]
    
    def spawn_enemy(self, enemy_type):
        if enemy_type == "enemy1":
            enemy_img = random.choice(self.enemy1_img)
            enemy_object = Enemy1(
                random.randint(100, WIDTH - 50),
                random.randint(-HEIGHT, -50),
                enemy_img,
            )
            self.enemy1_group.add(enemy_object)
            
        elif enemy_type == "enemy2":
            enemy_img = random.choice(self.enemy2_img)
            enemy2_object = Enemy2(
                random.randint(200, WIDTH - 100),
                random.randint(-HEIGHT, -100),
                enemy_img,
            )
            self.enemy2_group.add(enemy2_object)
            
        elif enemy_type == "meteor":
            meteor_img = random.choice(self.meteor_imgs)
            meteor_object = Meteors(
                random.randint(0, 50),
                random.randint(0, 50),
                meteor_img,
            )
            self.meteor_group.add(meteor_object)
            
        elif enemy_type == "meteor2":
            meteor2_img = random.choice(self.meteor2_imgs)
            meteor2_object = Meteors2(
                random.randint(100, WIDTH - 50),
                random.randint(-HEIGHT, -50 - meteor2_img.get_rect().height),
                meteor2_img,
            )
            self.meteor2_group.add(meteor2_object)
            
        elif enemy_type == "boss1" and not self.boss1_spawned:
            pygame.mixer.Sound('game_sounds/warning.mp3').play()
            boss1_object = Boss1(
                random.randint(200, WIDTH - 100),
                random.randint(-HEIGHT, -100),
                self.boss1_img,
            )
            self.boss1_group.add(boss1_object)
            self.boss1_spawned = True
            
        elif enemy_type == "boss2" and not self.boss2_spawned:
            pygame.mixer.Sound('game_sounds/warning.mp3').play()
            boss2_object = Boss2(
                random.randint(200, WIDTH - 100),
                random.randint(-HEIGHT, -100),
                self.boss2_img,
            )
            self.boss2_group.add(boss2_object)
            self.boss2_spawned = True
            
        elif enemy_type == "boss3" and not self.boss3_spawned:
            pygame.mixer.Sound('game_sounds/warning.mp3').play()
            boss3_object = Boss3(
                random.randint(200, WIDTH - 100),
                random.randint(-HEIGHT, -100),
                self.boss3_img,
            )
            self.boss3_group.add(boss3_object)
            self.boss3_spawned = True
    
    def clear_all_groups(self):
        self.bullets.empty()
        self.bullet_refill_group.empty()
        self.health_refill_group.empty()
        self.double_refill_group.empty()
        self.extra_score_group.empty()
        self.black_hole_group.empty()
        self.meteor_group.empty()
        self.meteor2_group.empty()
        self.enemy1_group.empty()
        self.enemy2_group.empty()
        self.boss1_group.empty()
        self.boss2_group.empty()
        self.boss3_group.empty()
        self.explosions.empty()
        self.explosions2.empty()
        self.enemy2_bullets.empty()
        self.boss1_bullets.empty()
        self.boss2_bullets.empty()
        self.boss3_bullets.empty()
    
    def reset_game(self):
        self.boss1_spawned = False
        self.boss1_health = 150
        self.boss2_spawned = False
        self.boss2_health = 150
        self.boss3_spawned = False
        self.boss3_health = 200
        self.score = 0
        self.coins = 0
        self.player_life = 200
        self.bullet_counter = 200
        self.player.rect.topleft = self.initial_player_pos
        self.clear_all_groups()
        self.wave_system.reset()
        
        self.current_image = self.background_img
        self.background_top = self.background_img.copy()
        self.new_background_activated = False
    
    def add_score(self, points):
        self.score += points
    
    def add_coins(self, amount):
        self.coins += amount
    
    def draw_weapon_indicator(self):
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
        
        current = self.weapon_system.current_weapon
        level = self.weapon_system.get_weapon_level(current)
        name = weapon_names.get(current, "UNKNOWN")
        color = weapon_colors.get(current, (255, 255, 255))
        
        text = font.render(f"{name} Lv.{level}", True, color)
        self.screen.blit(text, (15, 75))
        
        available = self.weapon_system.get_available_weapons()
        if len(available) > 1:
            hint = font.render("Q/E: Switch Weapon", True, (150, 150, 150))
            self.screen.blit(hint, (15, 95))
    
    def is_pooled_laser(self, bullet):
        return isinstance(bullet, PooledLaserBullet)
    
    def is_pooled_homing(self, bullet):
        return isinstance(bullet, PooledHomingMissile)


def main():
    menu_result = show_menu()
    if not menu_result:
        return
    
    action, slot_id = menu_result
    
    music_background()
    game = GameStateManager()
    game.init_game_systems(slot_id, is_new_game=(action == 'new_game'))
    game.wave_system.start_new_wave()
    
    while game.running:
        game.frame_count += 1
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game.running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and not game.paused:
                    if game.bullet_counter > 0:
                        enemy_groups = game.get_all_enemy_groups()
                        bullets_used = game.weapon_system.fire(game.player.rect.centerx, game.player.rect.top, game.bullets, enemy_groups)
                        game.bullet_counter = max(0, game.bullet_counter - bullets_used)
                    game.is_shooting = True

                elif event.key == pygame.K_ESCAPE:
                    sys.exit(0)
                elif event.key == pygame.K_p or event.key == pygame.K_PAUSE:
                    game.paused = not game.paused
                elif event.key == pygame.K_q and not game.paused:
                    game.weapon_system.switch_weapon(-1)
                elif event.key == pygame.K_e and not game.paused:
                    game.weapon_system.switch_weapon(1)
                elif not game.paused:
                    if event.key == pygame.K_LEFT:
                        game.player.move_left()
                    elif event.key == pygame.K_RIGHT:
                        game.player.move_right()
                    elif event.key == pygame.K_UP:
                        game.player.move_up()
                    elif event.key == pygame.K_DOWN:
                        game.player.move_down()

            elif event.type == pygame.KEYUP:
                if event.key == pygame.K_SPACE and game.player.original_image is not None:
                    game.player.image = game.player.original_image.copy()
                    game.is_shooting = False
                elif not game.paused:
                    if event.key == pygame.K_LEFT:
                        game.player.stop_left()
                    elif event.key == pygame.K_RIGHT:
                        game.player.stop_right()
                    elif event.key == pygame.K_UP:
                        game.player.stop_up()
                    elif event.key == pygame.K_DOWN:
                        game.player.stop_down()

            elif event.type == pygame.JOYBUTTONDOWN:
                if event.button == 0 and not game.paused:
                    game.is_shooting = True
                    if game.bullet_counter > 0:
                        enemy_groups = game.get_all_enemy_groups()
                        bullets_used = game.weapon_system.fire(game.player.rect.centerx, game.player.rect.top, game.bullets, enemy_groups)
                        game.bullet_counter = max(0, game.bullet_counter - bullets_used)
                elif event.button == 7:
                    game.paused = not game.paused
                elif event.button == 4:
                    game.weapon_system.switch_weapon(-1)
                elif event.button == 5:
                    game.weapon_system.switch_weapon(1)
            elif event.type == pygame.JOYBUTTONUP:
                if event.button == 0 and game.player.original_image is not None:
                    game.is_shooting = False

        if game.is_shooting and not game.paused and game.bullet_counter > 0:
            if game.weapon_system.can_fire(pygame.time.get_ticks()):
                enemy_groups = game.get_all_enemy_groups()
                bullets_used = game.weapon_system.fire(game.player.rect.centerx, game.player.rect.top, game.bullets, enemy_groups)
                game.bullet_counter = max(0, game.bullet_counter - bullets_used)

        if game.joystick:
            if not game.paused:
                move_player_with_joystick(game.joystick, game.player)

        if game.paused:
            font = pygame.font.SysFont('Comic Sans MS', 40)
            text = font.render("PAUSE", True, (255, 255, 255))
            text_rect = text.get_rect(center=(WIDTH / 2, HEIGHT / 2))
            game.screen.blit(text, text_rect)
            pygame.display.flip()
            continue

        keys = pygame.key.get_pressed()

        if not game.paused:
            move_player(keys, game.player)

            game.screen.blit(game.current_image, (0, game.bg_y_shift))
            background_top_rect = game.background_top.get_rect(topleft=(0, game.bg_y_shift))
            background_top_rect.top = game.bg_y_shift + HEIGHT
            game.screen.blit(game.background_top, background_top_rect)

        game.bg_y_shift += 1
        if game.bg_y_shift >= 0:
            game.bg_y_shift = -HEIGHT

        if game.wave_system.current_wave > 5:
            game.bg_y_shift += 1
        if game.wave_system.current_wave > 10:
            game.bg_y_shift += 1

        if game.wave_system.current_wave >= 3 and not game.new_background_activated:
            game.current_image = game.background_img2
            game.background_top = game.background_img2.copy()
            game.new_background_activated = True

        if game.wave_system.current_wave >= 8:
            game.current_image = game.background_img3
            game.background_top = game.background_img3.copy()

        if game.wave_system.current_wave >= 12:
            game.current_image = game.background_img4
            game.background_top = game.background_img4.copy()

        game.screen.blit(game.current_image, (0, game.bg_y_shift))
        background_top_rect = game.background_top.get_rect(topleft=(0, game.bg_y_shift))
        background_top_rect.top = game.bg_y_shift + HEIGHT
        game.screen.blit(game.background_top, background_top_rect)

        if game.score > game.hi_score:
            game.hi_score = game.score
            game.game_progress.update_hi_score(game.score)

        if game.wave_system.is_active():
            enemies_to_spawn = game.wave_system.update(game.frame_count)
            for enemy_type in enemies_to_spawn:
                game.spawn_enemy(enemy_type)
        
        if game.wave_system.should_open_shop():
            game.wave_system.open_shop()
            bonus = game.wave_system.get_wave_bonus()
            game.add_score(bonus)
            wave_coins = game.wave_system.wave_score // 10
            game.add_coins(wave_coins)
            game.game_progress.complete_wave(game.wave_system.current_wave)
            game.game_progress.score = game.score
            game.game_progress.coins = game.coins
            game.game_progress.player_life = game.player_life
            game.game_progress.bullet_counter = game.bullet_counter
            game.game_progress.save_weapon_progress(game.weapon_system)
            game.game_progress.save_wave_progress(game.wave_system)
            
            shop = Shop(game.screen, game.weapon_system, game.game_progress)
            game.score, game.coins = shop.run(game.score, game.coins, game.wave_system.current_wave)
            
            game.game_progress.save_weapon_progress(game.weapon_system)
            game.wave_system.close_shop()
            
            if game.wave_system.current_wave % 5 == 0:
                game.boss1_spawned = False
                game.boss1_health = 150 + game.wave_system.current_wave * 10
            if game.wave_system.current_wave >= 10 and game.wave_system.current_wave % 5 == 0:
                game.boss2_spawned = False
                game.boss2_health = 150 + game.wave_system.current_wave * 10
            if game.wave_system.current_wave >= 15 and game.wave_system.current_wave % 5 == 0:
                game.boss3_spawned = False
                game.boss3_health = 200 + game.wave_system.current_wave * 10
            
            game.wave_system.start_new_wave()

        if random.randint(0, 100) == 0:
            extra_score = ExtraScore(
                random.randint(50, WIDTH - 50),
                random.randint(-HEIGHT, -50 - game.extra_score_img.get_rect().height),
                game.extra_score_img,
            )
            game.extra_score_group.add(extra_score)

        if game.wave_system.current_wave > 3 and random.randint(0, 500) == 0:
            black_hole_img = random.choice(game.black_hole_imgs)
            black_hole_object = BlackHole(
                random.randint(100, WIDTH - 50),
                random.randint(-HEIGHT, -50 - black_hole_img.get_rect().height),
                black_hole_img,
            )
            game.black_hole_group.add(black_hole_object)

        if game.player_life <= 0:
            game.game_progress.update_hi_score(game.score)
            game.game_progress.save_weapon_progress(game.weapon_system)
            show_game_over(game.score)
            game.reset_game()
            game.wave_system.start_new_wave()

        for black_hole_object in game.black_hole_group:
            black_hole_object.update()
            black_hole_object.draw(game.screen)

            if black_hole_object.rect.colliderect(game.player.rect):
                game.player_life -= 1
                black_hole_object.sound_effect.play()

        for bullet_refill in game.bullet_refill_group:
            bullet_refill.update()
            bullet_refill.draw(game.screen)

            if game.player.rect.colliderect(bullet_refill.rect):
                if game.bullet_counter < 200:
                    game.bullet_counter += 50
                    if game.bullet_counter > 200:
                        game.bullet_counter = 200
                bullet_refill.kill()
                bullet_refill.sound_effect.play()

        for health_refill in game.health_refill_group:
            health_refill.update()
            health_refill.draw(game.screen)

            if game.player.rect.colliderect(health_refill.rect):
                if game.player_life < 200:
                    game.player_life += 50
                    if game.player_life > 200:
                        game.player_life = 200
                health_refill.kill()
                health_refill.sound_effect.play()

        for extra_score in game.extra_score_group:
            extra_score.update()
            extra_score.draw(game.screen)

            if game.player.rect.colliderect(extra_score.rect):
                game.add_score(20)
                game.add_coins(5)
                extra_score.kill()
                extra_score.sound_effect.play()

            extra_score.speed = 1 + game.wave_system.current_wave // 3

        for double_refill in game.double_refill_group:
            double_refill.update()
            double_refill.draw(game.screen)

            if game.player.rect.colliderect(double_refill.rect):
                if game.player_life < 200:
                    game.player_life += 50
                    if game.player_life > 200:
                        game.player_life = 200
                if game.bullet_counter < 200:
                    game.bullet_counter += 50
                    if game.bullet_counter > 200:
                        game.bullet_counter = 200
                double_refill.kill()
                double_refill.sound_effect.play()

        for meteor_object in game.meteor_group:
            meteor_object.update()
            meteor_object.draw(game.screen)

            if meteor_object.rect.colliderect(game.player.rect):
                game.player_life -= 10
                explosion = Explosion(meteor_object.rect.center, game.explosion_images)
                game.explosions.add(explosion)
                meteor_object.kill()
                game.add_score(50)
                game.add_coins(5)
                game.wave_system.enemy_killed(50)

            for bullet in game.bullets:
                if meteor_object.rect.colliderect(bullet.rect):
                    if game.is_pooled_laser(bullet) or isinstance(bullet, LaserBullet):
                        if not bullet.can_hit(meteor_object):
                            continue
                    else:
                        if hasattr(bullet, 'deactivate'):
                            bullet.deactivate()
                        else:
                            bullet.kill()
                    
                    explosion = Explosion(meteor_object.rect.center, game.explosion_images)
                    game.explosions.add(explosion)
                    meteor_object.kill()
                    game.add_score(80)
                    game.add_coins(8)
                    game.wave_system.enemy_killed(80)

                    if random.randint(0, 10) == 0:
                        double_refill = DoubleRefill(
                            meteor_object.rect.centerx,
                            meteor_object.rect.centery,
                            game.double_refill_img,
                        )
                        game.double_refill_group.add(double_refill)
                    break

            meteor_object.speed = 2 + game.wave_system.current_wave // 2

        for meteor2_object in game.meteor2_group:
            meteor2_object.update()
            meteor2_object.draw(game.screen)

            if meteor2_object.rect.colliderect(game.player.rect):
                game.player_life -= 10
                explosion = Explosion(meteor2_object.rect.center, game.explosion_images)
                game.explosions.add(explosion)
                meteor2_object.kill()
                game.add_score(20)
                game.add_coins(2)
                game.wave_system.enemy_killed(20)

            for bullet in game.bullets:
                if meteor2_object.rect.colliderect(bullet.rect):
                    if game.is_pooled_laser(bullet) or isinstance(bullet, LaserBullet):
                        if not bullet.can_hit(meteor2_object):
                            continue
                    else:
                        if hasattr(bullet, 'deactivate'):
                            bullet.deactivate()
                        else:
                            bullet.kill()
                    
                    explosion = Explosion(meteor2_object.rect.center, game.explosion_images)
                    game.explosions.add(explosion)
                    meteor2_object.kill()
                    game.add_score(40)
                    game.add_coins(4)
                    game.wave_system.enemy_killed(40)

                    if random.randint(0, 20) == 0:
                        double_refill = DoubleRefill(
                            meteor2_object.rect.centerx,
                            meteor2_object.rect.centery,
                            game.double_refill_img,
                        )
                        game.double_refill_group.add(double_refill)
                    break

            meteor2_object.speed = 2 + game.wave_system.current_wave // 3

        for enemy_object in game.enemy1_group:
            enemy_object.update(game.enemy1_group)
            game.enemy1_group.draw(game.screen)

            if enemy_object.rect.colliderect(game.player.rect):
                game.player_life -= 10
                explosion = Explosion(enemy_object.rect.center, game.explosion_images)
                game.explosions.add(explosion)
                enemy_object.kill()
                game.add_score(20)
                game.add_coins(2)
                game.wave_system.enemy_killed(20)

            for bullet in game.bullets:
                if enemy_object.rect.colliderect(bullet.rect):
                    if game.is_pooled_laser(bullet) or isinstance(bullet, LaserBullet):
                        if not bullet.can_hit(enemy_object):
                            continue
                    else:
                        if hasattr(bullet, 'deactivate'):
                            bullet.deactivate()
                        else:
                            bullet.kill()
                    
                    explosion = Explosion(enemy_object.rect.center, game.explosion_images)
                    game.explosions.add(explosion)
                    enemy_object.kill()
                    game.add_score(50)
                    game.add_coins(5)
                    game.wave_system.enemy_killed(50)

                    if random.randint(0, 8) == 0:
                        bullet_refill = BulletRefill(
                            enemy_object.rect.centerx,
                            enemy_object.rect.centery,
                            game.bullet_refill_img,
                        )
                        game.bullet_refill_group.add(bullet_refill)

                    if random.randint(0, 8) == 0:
                        health_refill = HealthRefill(
                            random.randint(50, WIDTH - 30),
                            random.randint(-HEIGHT, -30),
                            game.health_refill_img,
                        )
                        game.health_refill_group.add(health_refill)
                    break

        for enemy2_object in game.enemy2_group:
            enemy2_object.update(game.enemy2_group, game.enemy2_bullets, game.player)
            game.enemy2_group.draw(game.screen)
            game.enemy2_bullets.update()
            game.enemy2_bullets.draw(game.screen)

            if enemy2_object.rect.colliderect(game.player.rect):
                game.player_life -= 40
                explosion2 = Explosion2(enemy2_object.rect.center, game.explosion2_images)
                game.explosions2.add(explosion2)
                enemy2_object.kill()
                game.add_score(20)
                game.add_coins(2)
                game.wave_system.enemy_killed(20)

            for bullet in game.bullets:
                if enemy2_object.rect.colliderect(bullet.rect):
                    if game.is_pooled_laser(bullet) or isinstance(bullet, LaserBullet):
                        if not bullet.can_hit(enemy2_object):
                            continue
                    else:
                        if hasattr(bullet, 'deactivate'):
                            bullet.deactivate()
                        else:
                            bullet.kill()
                    
                    explosion2 = Explosion2(enemy2_object.rect.center, game.explosion2_images)
                    game.explosions2.add(explosion2)
                    enemy2_object.kill()
                    game.add_score(80)
                    game.add_coins(8)
                    game.wave_system.enemy_killed(80)

                    if random.randint(0, 20) == 0:
                        double_refill = DoubleRefill(
                            enemy2_object.rect.centerx,
                            enemy2_object.rect.centery,
                            game.double_refill_img,
                        )
                        game.double_refill_group.add(double_refill)
                    break

            for enemy2_bullet in game.enemy2_bullets:
                if enemy2_bullet.rect.colliderect(game.player.rect):
                    game.player_life -= 10
                    explosion = Explosion(game.player.rect.center, game.explosion3_images)
                    game.explosions.add(explosion)
                    enemy2_bullet.kill()

        for boss1_object in game.boss1_group:
            boss1_object.update(game.boss1_bullets, game.player)
            game.boss1_group.draw(game.screen)
            game.boss1_bullets.update()
            game.boss1_bullets.draw(game.screen)

            if boss1_object.rect.colliderect(game.player.rect):
                game.player_life -= 20
                explosion = Explosion2(boss1_object.rect.center, game.explosion2_images)
                game.explosions2.add(explosion)

            for bullet in game.bullets:
                if boss1_object.rect.colliderect(bullet.rect):
                    if game.is_pooled_laser(bullet) or isinstance(bullet, LaserBullet):
                        if not bullet.can_hit(boss1_object):
                            continue
                        damage = bullet.damage
                    else:
                        damage = getattr(bullet, 'damage', 5)
                        if hasattr(bullet, 'deactivate'):
                            bullet.deactivate()
                        else:
                            bullet.kill()
                    
                    explosion2 = Explosion(boss1_object.rect.center, game.explosion2_images)
                    game.explosions2.add(explosion2)
                    game.boss1_health -= damage
                    
                    if game.boss1_health <= 0:
                        explosion = Explosion2(boss1_object.rect.center, game.explosion3_images)
                        game.explosions.add(explosion)
                        boss1_object.kill()
                        game.add_score(400)
                        game.add_coins(50)
                        game.wave_system.enemy_killed(400)

                        if random.randint(0, 5) == 0:
                            double_refill = DoubleRefill(
                                boss1_object.rect.centerx,
                                boss1_object.rect.centery,
                                game.double_refill_img,
                            )
                            game.double_refill_group.add(double_refill)

            for boss1_bullet in game.boss1_bullets:
                if boss1_bullet.rect.colliderect(game.player.rect):
                    game.player_life -= 20
                    explosion = Explosion(game.player.rect.center, game.explosion3_images)
                    game.explosions.add(explosion)
                    boss1_bullet.kill()

        if game.boss1_group:
            boss1_object = game.boss1_group.sprites()[0]
            game.boss1_health_bar_rect.center = (boss1_object.rect.centerx, boss1_object.rect.top - 5)
            pygame.draw.rect(game.screen, (255, 0, 0), game.boss1_health_bar_rect)
            health_width = max(0, game.boss1_health)
            pygame.draw.rect(game.screen, (0, 255, 0), (game.boss1_health_bar_rect.left, game.boss1_health_bar_rect.top, health_width, game.boss1_health_bar_rect.height))

        for boss2_object in game.boss2_group:
            boss2_object.update(game.boss2_bullets, game.player)
            game.boss2_group.draw(game.screen)
            game.boss2_bullets.update()
            game.boss2_bullets.draw(game.screen)

            if boss2_object.rect.colliderect(game.player.rect):
                game.player_life -= 2
                explosion2 = Explosion2(boss2_object.rect.center, game.explosion2_images)
                game.explosions2.add(explosion2)

            for bullet in game.bullets:
                if boss2_object.rect.colliderect(bullet.rect):
                    if game.is_pooled_laser(bullet) or isinstance(bullet, LaserBullet):
                        if not bullet.can_hit(boss2_object):
                            continue
                        damage = bullet.damage
                    else:
                        damage = getattr(bullet, 'damage', 8)
                        if hasattr(bullet, 'deactivate'):
                            bullet.deactivate()
                        else:
                            bullet.kill()
                    
                    explosion2 = Explosion2(boss2_object.rect.center, game.explosion2_images)
                    game.explosions2.add(explosion2)
                    game.boss2_health -= damage
                    
                    if game.boss2_health <= 0:
                        explosion2 = Explosion2(boss2_object.rect.center, game.explosion3_images)
                        game.explosions2.add(explosion2)
                        boss2_object.kill()
                        game.add_score(800)
                        game.add_coins(100)
                        game.wave_system.enemy_killed(800)

                        if random.randint(0, 5) == 0:
                            double_refill = DoubleRefill(
                                boss2_object.rect.centerx,
                                boss2_object.rect.centery,
                                game.double_refill_img,
                            )
                            game.double_refill_group.add(double_refill)

            for boss2_bullet in game.boss2_bullets:
                if boss2_bullet.rect.colliderect(game.player.rect):
                    game.player_life -= 20
                    explosion = Explosion(game.player.rect.center, game.explosion3_images)
                    game.explosions.add(explosion)
                    boss2_bullet.kill()

        if game.boss2_group:
            boss2_object = game.boss2_group.sprites()[0]
            game.boss2_health_bar_rect.center = (boss2_object.rect.centerx, boss2_object.rect.top - 5)
            pygame.draw.rect(game.screen, (255, 0, 0), game.boss2_health_bar_rect)
            health_width = max(0, game.boss2_health)
            pygame.draw.rect(game.screen, (0, 255, 0), (game.boss2_health_bar_rect.left, game.boss2_health_bar_rect.top, health_width, game.boss2_health_bar_rect.height))

        for boss3_object in game.boss3_group:
            boss3_object.update(game.boss3_bullets, game.player)
            game.boss3_group.draw(game.screen)
            game.boss3_bullets.update()
            game.boss3_bullets.draw(game.screen)

            if boss3_object.rect.colliderect(game.player.rect):
                game.player_life -= 1
                explosion2 = Explosion2(boss3_object.rect.center, game.explosion2_images)
                game.explosions2.add(explosion2)

            for bullet in game.bullets:
                if boss3_object.rect.colliderect(bullet.rect):
                    if game.is_pooled_laser(bullet) or isinstance(bullet, LaserBullet):
                        if not bullet.can_hit(boss3_object):
                            continue
                        damage = bullet.damage
                    else:
                        damage = getattr(bullet, 'damage', 6)
                        if hasattr(bullet, 'deactivate'):
                            bullet.deactivate()
                        else:
                            bullet.kill()
                    
                    explosion2 = Explosion2(boss3_object.rect.center, game.explosion2_images)
                    game.explosions2.add(explosion2)
                    game.boss3_health -= damage
                    
                    if game.boss3_health <= 0:
                        explosion2 = Explosion2(boss3_object.rect.center, game.explosion3_images)
                        game.explosions2.add(explosion2)
                        boss3_object.kill()
                        game.add_score(1000)
                        game.add_coins(150)
                        game.wave_system.enemy_killed(1000)

                        if random.randint(0, 5) == 0:
                            double_refill = DoubleRefill(
                                boss3_object.rect.centerx,
                                boss3_object.rect.centery,
                                game.double_refill_img,
                            )
                            game.double_refill_group.add(double_refill)

            for boss3_bullet in game.boss3_bullets:
                if boss3_bullet.rect.colliderect(game.player.rect):
                    game.player_life -= 20
                    explosion = Explosion(game.player.rect.center, game.explosion3_images)
                    game.explosions.add(explosion)
                    boss3_bullet.kill()

        if game.boss3_group:
            boss3_object = game.boss3_group.sprites()[0]
            game.boss3_health_bar_rect.center = (boss3_object.rect.centerx, boss3_object.rect.top - 5)
            pygame.draw.rect(game.screen, (255, 0, 0), game.boss3_health_bar_rect)
            health_width = max(0, game.boss3_health)
            pygame.draw.rect(game.screen, (0, 255, 0), (game.boss3_health_bar_rect.left, game.boss3_health_bar_rect.top, health_width, game.boss3_health_bar_rect.height))

        player_image_copy = game.player.image.copy()
        game.screen.blit(player_image_copy, game.player.rect)

        for explosion in game.explosions:
            explosion.update()
            game.screen.blit(explosion.image, explosion.rect)

        for explosion2 in game.explosions2:
            explosion2.update()
            game.screen.blit(explosion2.image, explosion2.rect)

        game.weapon_system.update_pools()
        
        for bullet in list(game.bullets):
            if hasattr(bullet, 'is_active') and not bullet.is_active():
                game.bullets.remove(bullet)
                continue
            
            if game.is_pooled_homing(bullet) or isinstance(bullet, HomingMissile):
                bullet.find_target(game.get_all_enemy_groups())
            bullet.update()
            game.screen.blit(bullet.image, bullet.rect)

            if bullet.rect.bottom < 0:
                if hasattr(bullet, 'deactivate'):
                    bullet.deactivate()
                else:
                    bullet.kill()

        player_life_surface = pygame.Surface((200, 25), pygame.SRCALPHA, 32)
        player_life_surface.set_alpha(216)

        player_life_bar_width = int(game.player_life / 200 * 200)
        player_life_bar_width = max(0, min(player_life_bar_width, 200))

        player_life_bar = pygame.Surface((player_life_bar_width, 30), pygame.SRCALPHA, 32)
        player_life_bar.set_alpha(216)

        life_bar_image = pygame.image.load("images/life_bar.png").convert_alpha()

        if game.player_life > 50:
            player_life_bar.fill((152, 251, 152))
        else:
            player_life_bar.fill((0, 0, 0))

        player_life_surface.blit(life_bar_image, (0, 0))
        player_life_surface.blit(player_life_bar, (35, 0))

        life_x_pos = 10
        game.screen.blit(player_life_surface, (life_x_pos, 10))

        bullet_counter_surface = pygame.Surface((200, 25), pygame.SRCALPHA, 32)
        bullet_counter_surface.set_alpha(216)
        bullet_counter_bar = pygame.Surface(((game.bullet_counter / 200) * 200, 30), pygame.SRCALPHA, 32)
        bullet_counter_bar.set_alpha(216)
        bullet_bar_image = pygame.image.load("images/bullet_bar.png").convert_alpha()
        if game.bullet_counter > 50:
            bullet_counter_bar.fill((255, 23, 23))
        else:
            bullet_counter_bar.fill((0, 0, 0))
        bullet_counter_surface.blit(bullet_bar_image, (0, 0))
        bullet_counter_surface.blit(bullet_counter_bar, (35, 0))
        bullet_x_pos = 10
        bullet_y_pos = player_life_surface.get_height() + 20
        game.screen.blit(bullet_counter_surface, (bullet_x_pos, bullet_y_pos))

        game.draw_weapon_indicator()

        score_surface = pygame.font.SysFont('Comic Sans MS', 30).render(f'{game.score}', True, (238, 232, 170))
        score_image_rect = score_surface.get_rect()
        score_image_rect.x, score_image_rect.y = WIDTH - score_image_rect.width - game.extra_score_img.get_width() - 10, 10

        game.screen.blit(game.extra_score_img, (score_image_rect.right + 5, score_image_rect.centery - game.extra_score_img.get_height()//2))
        game.screen.blit(score_surface, score_image_rect)

        coins_surface = pygame.font.SysFont('Comic Sans MS', 24).render(f'Coins: {game.coins}', True, (255, 223, 0))
        game.screen.blit(coins_surface, (WIDTH - coins_surface.get_width() - 20, 40))

        hi_score_surface = pygame.font.SysFont('Comic Sans MS', 20).render(f'HI-SCORE: {game.hi_score}', True, (255, 255, 255))
        hi_score_surface.set_alpha(128)
        hi_score_x_pos = (game.screen.get_width() - hi_score_surface.get_width()) // 2
        hi_score_y_pos = 0
        game.screen.blit(hi_score_surface, (hi_score_x_pos, hi_score_y_pos))

        game.wave_system.draw_hud(game.screen)
        game.wave_system.draw_wave_banner(game.screen)
        game.wave_system.draw_wave_complete(game.screen, game.wave_system.get_wave_bonus())

        pygame.display.flip()
        game.clock.tick(FPS)

    pygame.mixer.music.stop()
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
