import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
pygame.init()
pygame.display.set_mode((1, 1))

from classes.weapons import (
    WeaponType,
    WeaponStats,
    WeaponSystem,
    BasicBullet,
    SpreadBullet,
    LaserBullet,
    HomingMissile,
)


class TestWeaponType:
    def test_weapon_types_are_strings(self):
        assert WeaponType.BASIC == "basic"
        assert WeaponType.SPREAD == "spread"
        assert WeaponType.LASER == "laser"
        assert WeaponType.HOMING == "homing"


class TestWeaponStats:
    def test_basic_weapon_level_1_damage(self):
        stats = WeaponStats(WeaponType.BASIC, level=1)
        assert stats.damage == 10

    def test_basic_weapon_level_3_damage(self):
        stats = WeaponStats(WeaponType.BASIC, level=3)
        assert stats.damage == 16

    def test_spread_weapon_level_1_projectile_count(self):
        stats = WeaponStats(WeaponType.SPREAD, level=1)
        assert stats.projectile_count == 3

    def test_spread_weapon_level_5_projectile_count_capped_at_7(self):
        stats = WeaponStats(WeaponType.SPREAD, level=5)
        assert stats.projectile_count == 7

    def test_laser_weapon_has_highest_base_damage(self):
        laser = WeaponStats(WeaponType.LASER, level=1)
        basic = WeaponStats(WeaponType.BASIC, level=1)
        spread = WeaponStats(WeaponType.SPREAD, level=1)
        homing = WeaponStats(WeaponType.HOMING, level=1)
        assert laser.damage > basic.damage
        assert laser.damage > spread.damage
        assert laser.damage > homing.damage

    def test_fire_rate_decreases_with_level(self):
        stats_lv1 = WeaponStats(WeaponType.BASIC, level=1)
        stats_lv3 = WeaponStats(WeaponType.BASIC, level=3)
        assert stats_lv3.fire_rate < stats_lv1.fire_rate

    def test_fire_rate_has_minimum_cap(self):
        stats = WeaponStats(WeaponType.BASIC, level=100)
        assert stats.fire_rate >= 50

    def test_bullet_speed_increases_with_level(self):
        stats_lv1 = WeaponStats(WeaponType.BASIC, level=1)
        stats_lv5 = WeaponStats(WeaponType.BASIC, level=5)
        assert stats_lv5.bullet_speed > stats_lv1.bullet_speed

    def test_non_spread_weapons_have_single_projectile(self):
        for wtype in [WeaponType.BASIC, WeaponType.LASER, WeaponType.HOMING]:
            stats = WeaponStats(wtype, level=5)
            assert stats.projectile_count == 1

    def test_to_dict_serialization(self):
        stats = WeaponStats(WeaponType.LASER, level=3)
        data = stats.to_dict()
        assert data == {"weapon_type": "laser", "level": 3}

    def test_from_dict_deserialization(self):
        data = {"weapon_type": "homing", "level": 4}
        stats = WeaponStats.from_dict(data)
        assert stats.weapon_type == WeaponType.HOMING
        assert stats.level == 4


class TestWeaponSystem:
    def test_starts_with_basic_weapon_unlocked(self):
        system = WeaponSystem()
        assert system.is_weapon_unlocked(WeaponType.BASIC)

    def test_starts_with_basic_as_current_weapon(self):
        system = WeaponSystem()
        assert system.current_weapon == WeaponType.BASIC

    def test_other_weapons_not_unlocked_initially(self):
        system = WeaponSystem()
        assert not system.is_weapon_unlocked(WeaponType.SPREAD)
        assert not system.is_weapon_unlocked(WeaponType.LASER)
        assert not system.is_weapon_unlocked(WeaponType.HOMING)

    def test_unlock_weapon_returns_true_for_new_weapon(self):
        system = WeaponSystem()
        assert system.unlock_weapon(WeaponType.SPREAD) is True

    def test_unlock_weapon_returns_false_for_already_unlocked(self):
        system = WeaponSystem()
        system.unlock_weapon(WeaponType.SPREAD)
        assert system.unlock_weapon(WeaponType.SPREAD) is False

    def test_unlock_weapon_adds_weapon_at_level_1(self):
        system = WeaponSystem()
        system.unlock_weapon(WeaponType.LASER)
        assert system.get_weapon_level(WeaponType.LASER) == 1

    def test_upgrade_weapon_increases_level(self):
        system = WeaponSystem()
        initial_level = system.get_weapon_level(WeaponType.BASIC)
        system.upgrade_weapon(WeaponType.BASIC)
        assert system.get_weapon_level(WeaponType.BASIC) == initial_level + 1

    def test_upgrade_weapon_returns_false_for_locked_weapon(self):
        system = WeaponSystem()
        assert system.upgrade_weapon(WeaponType.SPREAD) is False

    def test_upgrade_weapon_returns_false_at_max_level(self):
        system = WeaponSystem()
        for _ in range(5):
            system.upgrade_weapon(WeaponType.BASIC)
        assert system.upgrade_weapon(WeaponType.BASIC) is False

    def test_max_weapon_level_is_5(self):
        system = WeaponSystem()
        for _ in range(10):
            system.upgrade_weapon(WeaponType.BASIC)
        assert system.get_weapon_level(WeaponType.BASIC) == 5

    def test_switch_weapon_to_unlocked_weapon(self):
        system = WeaponSystem()
        system.unlock_weapon(WeaponType.HOMING)
        assert system.switch_weapon(WeaponType.HOMING) is True
        assert system.current_weapon == WeaponType.HOMING

    def test_switch_weapon_to_locked_weapon_fails(self):
        system = WeaponSystem()
        assert system.switch_weapon(WeaponType.LASER) is False
        assert system.current_weapon == WeaponType.BASIC

    def test_get_weapon_level_returns_0_for_locked_weapon(self):
        system = WeaponSystem()
        assert system.get_weapon_level(WeaponType.SPREAD) == 0

    def test_current_stats_returns_stats_for_current_weapon(self):
        system = WeaponSystem()
        stats = system.current_stats
        assert stats.weapon_type == WeaponType.BASIC

    def test_to_dict_serialization(self):
        system = WeaponSystem()
        system.unlock_weapon(WeaponType.SPREAD)
        system.upgrade_weapon(WeaponType.BASIC)
        data = system.to_dict()
        assert "weapons" in data
        assert "current_weapon" in data
        assert WeaponType.BASIC in data["weapons"]
        assert WeaponType.SPREAD in data["weapons"]

    def test_from_dict_deserialization(self):
        original = WeaponSystem()
        original.unlock_weapon(WeaponType.LASER)
        original.upgrade_weapon(WeaponType.BASIC)
        original.upgrade_weapon(WeaponType.BASIC)
        original.switch_weapon(WeaponType.LASER)

        data = original.to_dict()
        restored = WeaponSystem.from_dict(data)

        assert restored.current_weapon == WeaponType.LASER
        assert restored.get_weapon_level(WeaponType.BASIC) == 3
        assert restored.get_weapon_level(WeaponType.LASER) == 1
        assert not restored.is_weapon_unlocked(WeaponType.HOMING)


class TestCanFire:
    def test_can_fire_immediately_at_start(self):
        system = WeaponSystem()
        system.last_shot_time = 0
        assert system.can_fire(1000) is True

    def test_cannot_fire_before_fire_rate_delay(self):
        system = WeaponSystem()
        system.last_shot_time = 100
        fire_rate = system.current_stats.fire_rate
        assert system.can_fire(100 + fire_rate - 1) is False

    def test_can_fire_after_fire_rate_delay(self):
        system = WeaponSystem()
        system.last_shot_time = 100
        fire_rate = system.current_stats.fire_rate
        assert system.can_fire(100 + fire_rate) is True


class TestBullets:
    @pytest.fixture
    def bullet_group(self):
        return pygame.sprite.Group()

    def test_basic_bullet_moves_upward(self, bullet_group):
        bullet = BasicBullet(100, 100, 10, 12)
        initial_y = bullet.rect.centery
        bullet.update()
        assert bullet.rect.centery < initial_y

    def test_spread_bullet_with_angle_moves_diagonally(self, bullet_group):
        bullet = SpreadBullet(100, 100, 6, 10, angle=30)
        initial_x = bullet.x
        initial_y = bullet.y
        bullet.update()
        assert bullet.x != initial_x
        assert bullet.y < initial_y

    def test_spread_bullet_zero_angle_moves_straight_up(self, bullet_group):
        bullet = SpreadBullet(100, 100, 6, 10, angle=0)
        initial_x = bullet.x
        bullet.update()
        assert abs(bullet.x - initial_x) < 0.001

    def test_laser_bullet_size_increases_with_level(self, bullet_group):
        laser_lv1 = LaserBullet(100, 100, 15, 20, level=1)
        laser_lv5 = LaserBullet(100, 100, 15, 20, level=5)
        assert laser_lv5.rect.width > laser_lv1.rect.width

    def test_homing_missile_tracks_target(self, bullet_group):
        class MockEnemy(pygame.sprite.Sprite):
            def __init__(self, x, y):
                super().__init__()
                self.rect = pygame.Rect(x, y, 50, 50)

        enemy_group = pygame.sprite.Group()
        enemy = MockEnemy(200, 50)
        enemy_group.add(enemy)

        missile = HomingMissile(100, 400, 8, 8, [enemy_group])
        initial_x = missile.x
        missile.update()
        assert missile.x > initial_x

    def test_homing_missile_moves_up_without_targets(self, bullet_group):
        missile = HomingMissile(100, 400, 8, 8, [])
        initial_y = missile.y
        missile.update()
        assert missile.y < initial_y


class TestWeaponSystemFire:
    @pytest.fixture
    def bullet_group(self):
        return pygame.sprite.Group()

    def test_fire_basic_adds_one_bullet(self, bullet_group):
        system = WeaponSystem()
        system.fire(100, 100, bullet_group)
        assert len(bullet_group) == 1

    def test_fire_spread_adds_multiple_bullets(self, bullet_group):
        system = WeaponSystem()
        system.unlock_weapon(WeaponType.SPREAD)
        system.switch_weapon(WeaponType.SPREAD)
        bullets_fired = system.fire(100, 100, bullet_group)
        assert bullets_fired >= 3
        assert len(bullet_group) == bullets_fired

    def test_fire_laser_adds_one_bullet(self, bullet_group):
        system = WeaponSystem()
        system.unlock_weapon(WeaponType.LASER)
        system.switch_weapon(WeaponType.LASER)
        bullets_fired = system.fire(100, 100, bullet_group)
        assert bullets_fired == 1

    def test_fire_homing_adds_one_bullet(self, bullet_group):
        system = WeaponSystem()
        system.unlock_weapon(WeaponType.HOMING)
        system.switch_weapon(WeaponType.HOMING)
        bullets_fired = system.fire(100, 100, bullet_group, enemy_groups=[])
        assert bullets_fired == 1

    def test_fire_updates_last_shot_time(self, bullet_group):
        system = WeaponSystem()
        system.last_shot_time = 0
        system.fire(100, 100, bullet_group)
        assert system.last_shot_time > 0
