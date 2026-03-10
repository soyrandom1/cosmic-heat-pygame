import pygame
import math
from .constants import WIDTH, HEIGHT
from .bullet_pool import BulletPoolManager, PooledLaserBullet, PooledHomingMissile


class WeaponType:
    BASIC = "basic"
    SPREAD = "spread"
    LASER = "laser"
    HOMING = "homing"


class WeaponConfig:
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
        level = max(1, min(level, 5))
        return cls.CONFIGS.get(weapon_type, cls.CONFIGS[WeaponType.BASIC]).get(level)


class BaseBullet(pygame.sprite.Sprite):
    def __init__(self, x, y, damage=10, speed=10):
        super().__init__()
        self.damage = damage
        self.speed = speed
        self.pierce_count = 0
        self.max_pierce = 0
        
    def update(self):
        raise NotImplementedError


class BasicBullet(BaseBullet):
    def __init__(self, x, y, damage=10, speed=10, offset_x=0):
        super().__init__(x, y, damage, speed)
        self.image = pygame.image.load('images/bullets/bullet1.png').convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.centerx = x + offset_x
        self.rect.bottom = y - 10
        self.shoot_sound = pygame.mixer.Sound('game_sounds/shooting/shoot.mp3')
        self.shoot_sound.set_volume(0.3)
        self.shoot_sound.play()

    def update(self):
        self.rect.move_ip(0, -self.speed)
        if self.rect.bottom < 0:
            self.kill()


class SpreadBullet(BaseBullet):
    def __init__(self, x, y, angle, damage=6, speed=9):
        super().__init__(x, y, damage, speed)
        self.image_orig = pygame.image.load('images/bullets/bullet2.png').convert_alpha()
        self.image = pygame.transform.rotate(self.image_orig, -angle)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y - 10
        self.angle = angle
        self.vx = math.sin(math.radians(angle)) * speed
        self.vy = -math.cos(math.radians(angle)) * speed

    def update(self):
        self.rect.x += self.vx
        self.rect.y += self.vy
        if self.rect.bottom < 0 or self.rect.right < 0 or self.rect.left > WIDTH:
            self.kill()


class LaserBullet(BaseBullet):
    def __init__(self, x, y, damage=2, speed=20, width=4, max_pierce=1):
        super().__init__(x, y, damage, speed)
        self.max_pierce = max_pierce
        self.width = width
        self.image = pygame.Surface((width, 20), pygame.SRCALPHA)
        pygame.draw.rect(self.image, (0, 255, 255), (0, 0, width, 20))
        pygame.draw.rect(self.image, (255, 255, 255), (width//4, 0, width//2, 20))
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y - 10
        self.hit_enemies = set()

    def update(self):
        self.rect.move_ip(0, -self.speed)
        if self.rect.bottom < 0:
            self.kill()
    
    def can_hit(self, enemy):
        enemy_id = id(enemy)
        if enemy_id in self.hit_enemies:
            return False
        self.hit_enemies.add(enemy_id)
        self.pierce_count += 1
        if self.pierce_count > self.max_pierce:
            self.kill()
        return True


class HomingMissile(BaseBullet):
    def __init__(self, x, y, damage=15, speed=6, turn_rate=3, offset_x=0):
        super().__init__(x, y, damage, speed)
        self.image_orig = pygame.image.load('images/bullets/bullet3.png').convert_alpha()
        self.image = self.image_orig
        self.rect = self.image.get_rect()
        self.rect.centerx = x + offset_x
        self.rect.bottom = y - 10
        self.turn_rate = turn_rate
        self.angle = 0
        self.target = None
        self.vx = 0
        self.vy = -speed
        self.lifetime = 0
        self.shoot_sound = pygame.mixer.Sound('game_sounds/shooting/shoot.mp3')
        self.shoot_sound.set_volume(0.2)
        self.shoot_sound.play()

    def find_target(self, enemy_groups):
        nearest = None
        min_dist = float('inf')
        
        for group in enemy_groups:
            for enemy in group:
                dist = math.hypot(
                    enemy.rect.centerx - self.rect.centerx,
                    enemy.rect.centery - self.rect.centery
                )
                if dist < min_dist:
                    min_dist = dist
                    nearest = enemy
        
        self.target = nearest

    def update(self):
        self.lifetime += 1
        
        if self.target and self.target.alive():
            dx = self.target.rect.centerx - self.rect.centerx
            dy = self.target.rect.centery - self.rect.centery
            target_angle = math.degrees(math.atan2(dx, -dy))
            
            angle_diff = target_angle - self.angle
            while angle_diff > 180:
                angle_diff -= 360
            while angle_diff < -180:
                angle_diff += 360
            
            if abs(angle_diff) < self.turn_rate:
                self.angle = target_angle
            elif angle_diff > 0:
                self.angle += self.turn_rate
            else:
                self.angle -= self.turn_rate
        
        self.vx = math.sin(math.radians(self.angle)) * self.speed
        self.vy = -math.cos(math.radians(self.angle)) * self.speed
        
        self.rect.x += self.vx
        self.rect.y += self.vy
        
        self.image = pygame.transform.rotate(self.image_orig, -self.angle)
        old_center = self.rect.center
        self.rect = self.image.get_rect()
        self.rect.center = old_center
        
        if (self.rect.bottom < 0 or self.rect.top > HEIGHT or 
            self.rect.right < 0 or self.rect.left > WIDTH or
            self.lifetime > 300):
            self.kill()


class IWeaponFiringStrategy:
    def fire(self, x, y, bullet_group, config, pool_manager, enemy_groups=None):
        raise NotImplementedError


class BasicFiringStrategy(IWeaponFiringStrategy):
    def fire(self, x, y, bullet_group, config, pool_manager, enemy_groups=None):
        projectiles = config["projectiles"]
        offsets = self._get_offsets(projectiles, 15)
        pool = pool_manager.get_pool('basic')
        
        for i, offset in enumerate(offsets):
            pool.acquire(x, y, bullet_group,
                damage=config["damage"],
                speed=config["speed"],
                offset_x=offset,
                play_sound=(i == 0)
            )
        
        return projectiles
    
    def _get_offsets(self, count, spacing):
        if count == 1:
            return [0]
        offsets = []
        start = -((count - 1) * spacing) / 2
        for i in range(count):
            offsets.append(int(start + i * spacing))
        return offsets


class SpreadFiringStrategy(IWeaponFiringStrategy):
    _shoot_sound = None
    
    def fire(self, x, y, bullet_group, config, pool_manager, enemy_groups=None):
        projectiles = config["projectiles"]
        spread_angle = config["spread_angle"]
        pool = pool_manager.get_pool('spread')
        
        if SpreadFiringStrategy._shoot_sound is None:
            SpreadFiringStrategy._shoot_sound = pygame.mixer.Sound('game_sounds/shooting/shoot.mp3')
            SpreadFiringStrategy._shoot_sound.set_volume(0.25)
        SpreadFiringStrategy._shoot_sound.play()
        
        angles = []
        if projectiles == 1:
            angles = [0]
        else:
            step = (spread_angle * 2) / (projectiles - 1)
            angles = [-spread_angle + i * step for i in range(projectiles)]
        
        for angle in angles:
            pool.acquire(x, y, bullet_group,
                damage=config["damage"],
                speed=config["speed"],
                angle=angle
            )
        
        return projectiles


class LaserFiringStrategy(IWeaponFiringStrategy):
    _shoot_sound = None
    
    def fire(self, x, y, bullet_group, config, pool_manager, enemy_groups=None):
        if LaserFiringStrategy._shoot_sound is None:
            LaserFiringStrategy._shoot_sound = pygame.mixer.Sound('game_sounds/shooting/shoot.mp3')
            LaserFiringStrategy._shoot_sound.set_volume(0.15)
        LaserFiringStrategy._shoot_sound.play()
        
        pool = pool_manager.get_pool('laser')
        pool.acquire(x, y, bullet_group,
            damage=config["damage"],
            speed=config["speed"],
            width=config["width"],
            max_pierce=config["pierce"]
        )
        return 1


class HomingFiringStrategy(IWeaponFiringStrategy):
    def fire(self, x, y, bullet_group, config, pool_manager, enemy_groups=None):
        projectiles = config["projectiles"]
        offsets = self._get_offsets(projectiles, 20)
        pool = pool_manager.get_pool('homing')
        
        for i, offset in enumerate(offsets):
            missile = pool.acquire(x, y, bullet_group,
                damage=config["damage"],
                speed=config["speed"],
                turn_rate=config["turn_rate"],
                offset_x=offset,
                play_sound=(i == 0)
            )
            if enemy_groups and missile:
                missile.find_target(enemy_groups)
        
        return projectiles
    
    def _get_offsets(self, count, spacing):
        if count == 1:
            return [0]
        offsets = []
        start = -((count - 1) * spacing) / 2
        for i in range(count):
            offsets.append(int(start + i * spacing))
        return offsets


class WeaponSystem:
    def __init__(self, use_pooling=True):
        self.levels = {
            WeaponType.BASIC: 1,
            WeaponType.SPREAD: 0,
            WeaponType.LASER: 0,
            WeaponType.HOMING: 0,
        }
        self.current_weapon = WeaponType.BASIC
        self.last_shot_time = 0
        self._use_pooling = use_pooling
        self._pool_manager = BulletPoolManager.get_instance() if use_pooling else None
        
        self._firing_strategies = {
            WeaponType.BASIC: BasicFiringStrategy(),
            WeaponType.SPREAD: SpreadFiringStrategy(),
            WeaponType.LASER: LaserFiringStrategy(),
            WeaponType.HOMING: HomingFiringStrategy(),
        }
        
    def get_available_weapons(self):
        return [w for w, level in self.levels.items() if level > 0]
    
    def switch_weapon(self, direction=1):
        available = self.get_available_weapons()
        if len(available) <= 1:
            return
        
        current_idx = available.index(self.current_weapon)
        new_idx = (current_idx + direction) % len(available)
        self.current_weapon = available[new_idx]
    
    def can_fire(self, current_time):
        config = WeaponConfig.get_config(self.current_weapon, self.levels[self.current_weapon])
        return current_time - self.last_shot_time >= config["fire_rate"]
    
    def fire(self, x, y, bullet_group, enemy_groups=None):
        current_time = pygame.time.get_ticks()
        if not self.can_fire(current_time):
            return 0
        
        self.last_shot_time = current_time
        level = self.levels[self.current_weapon]
        config = WeaponConfig.get_config(self.current_weapon, level)
        
        if self._use_pooling:
            strategy = self._firing_strategies[self.current_weapon]
            return strategy.fire(x, y, bullet_group, config, self._pool_manager, enemy_groups)
        else:
            return self._fire_legacy(x, y, bullet_group, config, enemy_groups)
    
    def _fire_legacy(self, x, y, bullet_group, config, enemy_groups):
        if self.current_weapon == WeaponType.BASIC:
            return self._fire_basic_legacy(x, y, bullet_group, config)
        elif self.current_weapon == WeaponType.SPREAD:
            return self._fire_spread_legacy(x, y, bullet_group, config)
        elif self.current_weapon == WeaponType.LASER:
            return self._fire_laser_legacy(x, y, bullet_group, config)
        elif self.current_weapon == WeaponType.HOMING:
            return self._fire_homing_legacy(x, y, bullet_group, config, enemy_groups)
        return 0
    
    def _fire_basic_legacy(self, x, y, bullet_group, config):
        projectiles = config["projectiles"]
        offsets = self._get_offsets(projectiles, 15)
        for offset in offsets:
            bullet = BasicBullet(x, y, config["damage"], config["speed"], offset)
            bullet_group.add(bullet)
        return projectiles
    
    def _fire_spread_legacy(self, x, y, bullet_group, config):
        projectiles = config["projectiles"]
        spread_angle = config["spread_angle"]
        
        angles = []
        if projectiles == 1:
            angles = [0]
        else:
            step = (spread_angle * 2) / (projectiles - 1)
            angles = [-spread_angle + i * step for i in range(projectiles)]
        
        for angle in angles:
            bullet = SpreadBullet(x, y, angle, config["damage"], config["speed"])
            bullet_group.add(bullet)
        return projectiles
    
    def _fire_laser_legacy(self, x, y, bullet_group, config):
        bullet = LaserBullet(x, y, config["damage"], config["speed"], 
                            config["width"], config["pierce"])
        bullet_group.add(bullet)
        return 1
    
    def _fire_homing_legacy(self, x, y, bullet_group, config, enemy_groups):
        projectiles = config["projectiles"]
        offsets = self._get_offsets(projectiles, 20)
        for offset in offsets:
            missile = HomingMissile(x, y, config["damage"], config["speed"],
                                   config["turn_rate"], offset)
            if enemy_groups:
                missile.find_target(enemy_groups)
            bullet_group.add(missile)
        return projectiles
    
    def _get_offsets(self, count, spacing):
        if count == 1:
            return [0]
        offsets = []
        start = -((count - 1) * spacing) / 2
        for i in range(count):
            offsets.append(int(start + i * spacing))
        return offsets
    
    def unlock_weapon(self, weapon_type):
        if self.levels[weapon_type] == 0:
            self.levels[weapon_type] = 1
            return True
        return False
    
    def upgrade_weapon(self, weapon_type):
        if self.levels[weapon_type] > 0 and self.levels[weapon_type] < 5:
            self.levels[weapon_type] += 1
            return True
        return False
    
    def get_weapon_level(self, weapon_type):
        return self.levels[weapon_type]
    
    def get_save_data(self):
        return {
            "levels": self.levels.copy(),
            "current_weapon": self.current_weapon,
        }
    
    def load_save_data(self, data):
        if data:
            self.levels = data.get("levels", self.levels)
            current = data.get("current_weapon", WeaponType.BASIC)
            if self.levels.get(current, 0) > 0:
                self.current_weapon = current
            else:
                self.current_weapon = WeaponType.BASIC
    
    def update_pools(self):
        if self._pool_manager:
            self._pool_manager.update_all()
    
    def get_pool_stats(self):
        if self._pool_manager:
            return self._pool_manager.get_stats()
        return {}
