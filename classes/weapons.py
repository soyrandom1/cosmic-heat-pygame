""" Weapon system with multiple weapon types and upgrade levels.
Each weapon type has distinct behavior and can be leveled up.
"""

import pygame
import math
from .constants import WIDTH, HEIGHT


class WeaponType:
    BASIC = "basic"
    SPREAD = "spread"
    LASER = "laser"
    HOMING = "homing"


class WeaponConfig:
    """Configuration for each weapon type at each level."""

    CONFIGS = {
        WeaponType.BASIC: {
            1: {"damage": 10, "speed": 10, "fire_rate": 150, "projectiles": 1},
            2: {"damage": 15, "speed": 12, "fire_rate": 130, "projectiles": 1},
            3: {"damage": 20, "speed": 14, "fire_rate": 110, "projectiles": 2},
            4: {"damage": 25, "speed": 16, "fire_rate": 90, "projectiles": 2},
            5: {"damage": 35, "speed": 18, "fire_rate": 70, "projectiles": 3},
        },
        WeaponType.SPREAD: {
            1: {"damage": 6, "speed": 9, "fire_rate": 200, "spread_angle": 15, "projectiles": 3},
            2: {"damage": 8, "speed": 10, "fire_rate": 180, "spread_angle": 18, "projectiles": 3},
            3: {"damage": 10, "speed": 11, "fire_rate": 160, "spread_angle": 20, "projectiles": 5},
            4: {"damage": 12, "speed": 12, "fire_rate": 140, "spread_angle": 22, "projectiles": 5},
            5: {"damage": 15, "speed": 14, "fire_rate": 120, "spread_angle": 25, "projectiles": 7},
        },
        WeaponType.LASER: {
            1: {"damage": 2, "speed": 20, "fire_rate": 50, "width": 4, "pierce": 1},
            2: {"damage": 3, "speed": 22, "fire_rate": 45, "width": 6, "pierce": 2},
            3: {"damage": 4, "speed": 24, "fire_rate": 40, "width": 8, "pierce": 3},
            4: {"damage": 5, "speed": 26, "fire_rate": 35, "width": 10, "pierce": 4},
            5: {"damage": 7, "speed": 28, "fire_rate": 30, "width": 12, "pierce": 5},
        },
        WeaponType.HOMING: {
            1: {"damage": 15, "speed": 6, "fire_rate": 400, "turn_rate": 3, "projectiles": 1},
            2: {"damage": 20, "speed": 7, "fire_rate": 350, "turn_rate": 4, "projectiles": 1},
            3: {"damage": 25, "speed": 8, "fire_rate": 300, "turn_rate": 5, "projectiles": 2},
            4: {"damage": 30, "speed": 9, "fire_rate": 250, "turn_rate": 6, "projectiles": 2},
            5: {"damage": 40, "speed": 10, "fire_rate": 200, "turn_rate": 7, "projectiles": 3},
        },
    }

    @classmethod
    def get_config(cls, weapon_type, level):
        """Get configuration for a weapon type at a specific level."""
        if weapon_type not in cls.CONFIGS:
            return cls.CONFIGS[WeaponType.BASIC][1]
        
        level = max(1, min(level, 5))
        return cls.CONFIGS[weapon_type][level]


class BasicBullet(pygame.sprite.Sprite):
    def __init__(self, x, y, config):
        super().__init__()
        self.image = pygame.image.load('images/bullets/bullet1.png').convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y - 10
        self.speed = config['speed']
        self.damage = config['damage']
        self.shoot_sound = pygame.mixer.Sound('game_sounds/shooting/shoot.mp3')
        self.shoot_sound.set_volume(0.4)
        self.shoot_sound.play()

    def update(self):
        self.rect.move_ip(0, -self.speed)
        if self.rect.top <= 1:
            self.kill()


class SpreadBullet(pygame.sprite.Sprite):
    def __init__(self, x, y, angle, config):
        super().__init__()
        self.image = pygame.image.load('images/bullets/bullet2.png').convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y - 10
        self.speed = config['speed']
        self.damage = config['damage']
        self.angle = angle
        self.dx = math.sin(math.radians(angle)) * self.speed
        self.dy = -math.cos(math.radians(angle)) * self.speed
        self.shoot_sound = pygame.mixer.Sound('game_sounds/shooting/shoot.mp3')
        self.shoot_sound.set_volume(0.3)
        self.shoot_sound.play()

    def update(self):
        self.rect.move_ip(self.dx, self.dy)
        if self.rect.top <= 1 or self.rect.bottom >= HEIGHT or self.rect.left <= 1 or self.rect.right >= WIDTH:
            self.kill()


class LaserBullet(pygame.sprite.Sprite):
    def __init__(self, x, y, config):
        super().__init__()
        self.image = pygame.Surface((config['width'], 20), pygame.SRCALPHA)
        self.image.fill((255, 100, 100))
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y - 10
        self.speed = config['speed']
        self.damage = config['damage']
        self.pierce = config['pierce']
        self.hit_enemies = set()
        self.shoot_sound = pygame.mixer.Sound('game_sounds/shooting/laser.mp3')
        self.shoot_sound.set_volume(0.5)
        self.shoot_sound.play()

    def can_hit(self, enemy):
        enemy_id = id(enemy)
        return enemy_id not in self.hit_enemies and len(self.hit_enemies) < self.pierce

    def update(self):
        self.rect.move_ip(0, -self.speed)
        if self.rect.top <= 1:
            self.kill()


class HomingMissile(pygame.sprite.Sprite):
    def __init__(self, x, y, config):
        super().__init__()
        self.image = pygame.image.load('images/bullets/bullet3.png').convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y - 10
        self.speed = config['speed']
        self.damage = config['damage']
        self.turn_rate = config['turn_rate']
        self.target = None
        self.shoot_sound = pygame.mixer.Sound('game_sounds/shooting/missile.mp3')
        self.shoot_sound.set_volume(0.4)
        self.shoot_sound.play()

    def find_target(self, enemy_groups):
        if self.target and self.target.alive():
            return
        
        min_dist = float('inf')
        for group in enemy_groups:
            for enemy in group:
                if enemy.alive():
                    dist = pygame.math.Vector2(enemy.rect.center).distance_to(self.rect.center)
                    if dist < min_dist:
                        min_dist = dist
                        self.target = enemy

    def update(self):
        if self.target and self.target.alive():
            target_vec = pygame.math.Vector2(self.target.rect.center) - pygame.math.Vector2(self.rect.center)
            current_vec = pygame.math.Vector2(0, -1) * self.speed
            
            if target_vec.length() > 0:
                target_vec = target_vec.normalize()
                current_vec = current_vec.normalize()
                
                angle_diff = target_vec.angle_to(current_vec)
                if abs(angle_diff) > self.turn_rate:
                    if angle_diff > 0:
                        angle_diff = -self.turn_rate
                    else:
                        angle_diff = self.turn_rate
                
                rotated = current_vec.rotate(angle_diff)
                self.rect.move_ip(rotated * self.speed)
            else:
                self.rect.move_ip(0, -self.speed)
        else:
            self.rect.move_ip(0, -self.speed)
        
        if self.rect.top <= 1:
            self.kill()


class WeaponSystem:
    def __init__(self):
        self.weapon_levels = {WeaponType.BASIC: 1}
        self.current_weapon = WeaponType.BASIC
        self.last_shot_time = 0
        self.available_weapons = [WeaponType.BASIC]

    def get_weapon_level(self, weapon_type):
        return self.weapon_levels.get(weapon_type, 0)

    def unlock_weapon(self, weapon_type):
        if weapon_type not in self.weapon_levels:
            self.weapon_levels[weapon_type] = 1
            if weapon_type not in self.available_weapons:
                self.available_weapons.append(weapon_type)

    def upgrade_weapon(self, weapon_type):
        if weapon_type in self.weapon_levels:
            current_level = self.weapon_levels[weapon_type]
            if current_level < 5:
                self.weapon_levels[weapon_type] = current_level + 1

    def switch_weapon(self, direction=1):
        if len(self.available_weapons) <= 1:
            return
        
        current_index = self.available_weapons.index(self.current_weapon)
        new_index = (current_index + direction) % len(self.available_weapons)
        self.current_weapon = self.available_weapons[new_index]

    def can_fire(self, current_time):
        config = WeaponConfig.get_config(self.current_weapon, self.get_weapon_level(self.current_weapon))
        return current_time - self.last_shot_time >= config['fire_rate']

    def fire(self, x, y, bullet_group, enemy_groups):
        if not self.can_fire(pygame.time.get_ticks()):
            return 0
        
        config = WeaponConfig.get_config(self.current_weapon, self.get_weapon_level(self.current_weapon))
        self.last_shot_time = pygame.time.get_ticks()
        
        bullets_fired = 0
        
        if self.current_weapon == WeaponType.BASIC:
            for _ in range(config['projectiles']):
                bullet = BasicBullet(x, y, config)
                bullet_group.add(bullet)
                bullets_fired += 1
                
        elif self.current_weapon == WeaponType.SPREAD:
            spread_angle = config['spread_angle']
            total_projectiles = config['projectiles']
            angle_step = spread_angle / (total_projectiles - 1) if total_projectiles > 1 else 0
            start_angle = -spread_angle // 2
            
            for i in range(total_projectiles):
                angle = start_angle + i * angle_step
                bullet = SpreadBullet(x, y, angle, config)
                bullet_group.add(bullet)
                bullets_fired += 1
                
        elif self.current_weapon == WeaponType.LASER:
            for _ in range(config['projectiles']):
                bullet = LaserBullet(x, y, config)
                bullet_group.add(bullet)
                bullets_fired += 1
                
        elif self.current_weapon == WeaponType.HOMING:
            for _ in range(config['projectiles']):
                missile = HomingMissile(x, y, config)
                missile.find_target(enemy_groups)
                bullet_group.add(missile)
                bullets_fired += 1
        
        return bullets_fired

    def get_available_weapons(self):
        return self.available_weapons.copy()

    def get_save_data(self):
        return {
            'weapon_levels': self.weapon_levels.copy(),
            'current_weapon': self.current_weapon
        }

    def load_save_data(self, data):
        if data and 'weapon_levels' in data:
            self.weapon_levels = data['weapon_levels']
            self.available_weapons = [wt for wt in WeaponType.__dict__.values() 
                                   if isinstance(wt, str) and wt in self.weapon_levels]
            if 'current_weapon' in data and data['current_weapon'] in self.available_weapons:
                self.current_weapon = data['current_weapon']
            else:
                self.current_weapon = WeaponType.BASIC
