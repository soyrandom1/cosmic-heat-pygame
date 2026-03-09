import math
from typing import Dict, List
import pygame
from .constants import WIDTH, HEIGHT


class WeaponType:
    BASIC = "basic"
    SPREAD = "spread"
    LASER = "laser"
    HOMING = "homing"


class WeaponStats:
    def __init__(self, weapon_type: str, level: int = 1):
        self.weapon_type = weapon_type
        self.level = level

    @property
    def damage(self) -> int:
        base_damage = {
            WeaponType.BASIC: 10,
            WeaponType.SPREAD: 6,
            WeaponType.LASER: 15,
            WeaponType.HOMING: 8,
        }
        return base_damage.get(self.weapon_type, 10) + (self.level - 1) * 3

    @property
    def fire_rate(self) -> int:
        base_rate = {
            WeaponType.BASIC: 150,
            WeaponType.SPREAD: 200,
            WeaponType.LASER: 100,
            WeaponType.HOMING: 300,
        }
        reduction = (self.level - 1) * 15
        return max(50, base_rate.get(self.weapon_type, 150) - reduction)

    @property
    def bullet_speed(self) -> int:
        base_speed = {
            WeaponType.BASIC: 12,
            WeaponType.SPREAD: 10,
            WeaponType.LASER: 20,
            WeaponType.HOMING: 8,
        }
        return base_speed.get(self.weapon_type, 10) + (self.level - 1) * 1

    @property
    def projectile_count(self) -> int:
        if self.weapon_type == WeaponType.SPREAD:
            return min(3 + (self.level - 1), 7)
        return 1

    def to_dict(self) -> dict:
        return {"weapon_type": self.weapon_type, "level": self.level}

    @classmethod
    def from_dict(cls, data: dict) -> "WeaponStats":
        return cls(data["weapon_type"], data["level"])


class BaseBullet(pygame.sprite.Sprite):
    def __init__(self, x: int, y: int, damage: int, speed: int):
        super().__init__()
        self.damage = damage
        self.speed = speed
        self.rect = pygame.Rect(x, y, 10, 20)

    def update(self):
        raise NotImplementedError


class BasicBullet(BaseBullet):
    def __init__(self, x: int, y: int, damage: int, speed: int):
        super().__init__(x, y, damage, speed)
        self.image = pygame.image.load("images/bullets/bullet1.png").convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y - 10
        self.shoot_sound = pygame.mixer.Sound("game_sounds/shooting/shoot.mp3")
        self.shoot_sound.set_volume(0.4)
        self.shoot_sound.play()

    def update(self):
        self.rect.move_ip(0, -self.speed)
        if self.rect.top <= 0:
            self.kill()


class SpreadBullet(BaseBullet):
    def __init__(self, x: int, y: int, damage: int, speed: int, angle: float):
        super().__init__(x, y, damage, speed)
        self.image = pygame.image.load("images/bullets/bullet2.png").convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y - 10
        self.angle = angle
        self.vx = math.sin(math.radians(angle)) * speed
        self.vy = -math.cos(math.radians(angle)) * speed
        self.x = float(x)
        self.y = float(y)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.rect.centerx = int(self.x)
        self.rect.centery = int(self.y)
        if self.rect.top <= 0 or self.rect.left < 0 or self.rect.right > WIDTH:
            self.kill()


class LaserBullet(BaseBullet):
    def __init__(self, x: int, y: int, damage: int, speed: int, level: int):
        super().__init__(x, y, damage, speed)
        width = 4 + level * 2
        height = 30 + level * 5
        self.image = pygame.Surface((width, height), pygame.SRCALPHA)
        color = (0, 255, 255, 200)
        core_color = (255, 255, 255, 255)
        pygame.draw.rect(self.image, color, (0, 0, width, height))
        pygame.draw.rect(
            self.image, core_color, (width // 4, 0, width // 2, height)
        )
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y - 10

    def update(self):
        self.rect.move_ip(0, -self.speed)
        if self.rect.top <= 0:
            self.kill()


class HomingMissile(BaseBullet):
    def __init__(
        self, x: int, y: int, damage: int, speed: int, enemy_groups: list
    ):
        super().__init__(x, y, damage, speed)
        self.image = pygame.image.load("images/bullets/bullet3.png").convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y - 10
        self.enemy_groups = enemy_groups
        self.target = None
        self.x = float(x)
        self.y = float(y)
        self.turn_speed = 5

    def find_target(self):
        closest_dist = float("inf")
        closest_enemy = None
        for group in self.enemy_groups:
            for enemy in group:
                dist = math.hypot(
                    enemy.rect.centerx - self.rect.centerx,
                    enemy.rect.centery - self.rect.centery,
                )
                if dist < closest_dist:
                    closest_dist = dist
                    closest_enemy = enemy
        return closest_enemy

    def update(self):
        if self.target is None or not self.target.alive():
            self.target = self.find_target()

        if self.target:
            dx = self.target.rect.centerx - self.x
            dy = self.target.rect.centery - self.y
            dist = math.hypot(dx, dy)
            if dist > 0:
                dx /= dist
                dy /= dist
                self.x += dx * self.speed
                self.y += dy * self.speed
        else:
            self.y -= self.speed

        self.rect.centerx = int(self.x)
        self.rect.centery = int(self.y)

        if (
            self.rect.top <= 0
            or self.rect.bottom >= HEIGHT
            or self.rect.left < 0
            or self.rect.right > WIDTH
        ):
            self.kill()


class WeaponSystem:
    def __init__(self):
        self.weapons: Dict[str, WeaponStats] = {
            WeaponType.BASIC: WeaponStats(WeaponType.BASIC, 1),
        }
        self.current_weapon = WeaponType.BASIC
        self.last_shot_time = 0

    def unlock_weapon(self, weapon_type: str) -> bool:
        if weapon_type not in self.weapons:
            self.weapons[weapon_type] = WeaponStats(weapon_type, 1)
            return True
        return False

    def upgrade_weapon(self, weapon_type: str) -> bool:
        if weapon_type in self.weapons:
            if self.weapons[weapon_type].level < 5:
                self.weapons[weapon_type].level += 1
                return True
        return False

    def get_weapon_level(self, weapon_type: str) -> int:
        if weapon_type in self.weapons:
            return self.weapons[weapon_type].level
        return 0

    def is_weapon_unlocked(self, weapon_type: str) -> bool:
        return weapon_type in self.weapons

    def switch_weapon(self, weapon_type: str) -> bool:
        if weapon_type in self.weapons:
            self.current_weapon = weapon_type
            return True
        return False

    def can_fire(self, current_time: int) -> bool:
        weapon = self.weapons[self.current_weapon]
        return current_time - self.last_shot_time >= weapon.fire_rate

    def fire(
        self,
        x: int,
        y: int,
        bullet_group: pygame.sprite.Group,
        enemy_groups: List = None,
    ) -> int:
        weapon = self.weapons[self.current_weapon]
        self.last_shot_time = pygame.time.get_ticks()
        bullets_fired = 0

        if self.current_weapon == WeaponType.BASIC:
            bullet = BasicBullet(x, y, weapon.damage, weapon.bullet_speed)
            bullet_group.add(bullet)
            bullets_fired = 1

        elif self.current_weapon == WeaponType.SPREAD:
            count = weapon.projectile_count
            spread_angle = 15 * (count - 1)
            start_angle = -spread_angle / 2
            for i in range(count):
                angle = start_angle + (spread_angle / (count - 1)) * i if count > 1 else 0
                bullet = SpreadBullet(x, y, weapon.damage, weapon.bullet_speed, angle)
                bullet_group.add(bullet)
            if count > 0:
                sound = pygame.mixer.Sound("game_sounds/shooting/shoot.mp3")
                sound.set_volume(0.3)
                sound.play()
            bullets_fired = count

        elif self.current_weapon == WeaponType.LASER:
            bullet = LaserBullet(
                x, y, weapon.damage, weapon.bullet_speed, weapon.level
            )
            bullet_group.add(bullet)
            sound = pygame.mixer.Sound("game_sounds/shooting/shoot2.mp3")
            sound.set_volume(0.3)
            sound.play()
            bullets_fired = 1

        elif self.current_weapon == WeaponType.HOMING:
            if enemy_groups is None:
                enemy_groups = []
            bullet = HomingMissile(
                x, y, weapon.damage, weapon.bullet_speed, enemy_groups
            )
            bullet_group.add(bullet)
            sound = pygame.mixer.Sound("game_sounds/shooting/shoot.mp3")
            sound.set_volume(0.3)
            sound.play()
            bullets_fired = 1

        return bullets_fired

    @property
    def current_stats(self) -> WeaponStats:
        return self.weapons[self.current_weapon]

    def to_dict(self) -> dict:
        return {
            "weapons": {k: v.to_dict() for k, v in self.weapons.items()},
            "current_weapon": self.current_weapon,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "WeaponSystem":
        system = cls()
        system.weapons = {
            k: WeaponStats.from_dict(v) for k, v in data["weapons"].items()
        }
        system.current_weapon = data["current_weapon"]
        return system
