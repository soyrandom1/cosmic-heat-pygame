import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
pygame.init()
pygame.display.set_mode((1, 1))

from classes.shop import UpgradeShop, UpgradeOption
from classes.weapons import WeaponSystem, WeaponType


class TestUpgradeOption:
    def test_option_stores_name(self):
        option = UpgradeOption("Test", "Description", 100, WeaponType.BASIC)
        assert option.name == "Test"

    def test_option_stores_cost(self):
        option = UpgradeOption("Test", "Description", 500, WeaponType.LASER)
        assert option.cost == 500

    def test_option_stores_weapon_type(self):
        option = UpgradeOption("Test", "Description", 100, WeaponType.HOMING)
        assert option.weapon_type == WeaponType.HOMING

    def test_option_stores_is_unlock_flag(self):
        option = UpgradeOption("Test", "Description", 100, WeaponType.SPREAD, is_unlock=True)
        assert option.is_unlock is True


class TestUpgradeShopInitialization:
    def test_shop_starts_inactive(self):
        system = WeaponSystem()
        shop = UpgradeShop(system)
        assert shop.is_active is False

    def test_shop_references_weapon_system(self):
        system = WeaponSystem()
        shop = UpgradeShop(system)
        assert shop.weapon_system is system

    def test_shop_starts_with_empty_options(self):
        system = WeaponSystem()
        shop = UpgradeShop(system)
        assert shop.options == []


class TestUpgradeShopOpen:
    def test_open_activates_shop(self):
        system = WeaponSystem()
        shop = UpgradeShop(system)
        shop.open()
        assert shop.is_active is True

    def test_open_resets_selected_index(self):
        system = WeaponSystem()
        shop = UpgradeShop(system)
        shop.selected_index = 5
        shop.open()
        assert shop.selected_index == 0

    def test_open_populates_options(self):
        system = WeaponSystem()
        shop = UpgradeShop(system)
        shop.open()
        assert len(shop.options) > 0


class TestUpgradeShopClose:
    def test_close_deactivates_shop(self):
        system = WeaponSystem()
        shop = UpgradeShop(system)
        shop.open()
        shop.close()
        assert shop.is_active is False


class TestUpgradeShopOptions:
    def test_includes_unlock_options_for_locked_weapons(self):
        system = WeaponSystem()
        shop = UpgradeShop(system)
        shop.refresh_options()
        unlock_options = [o for o in shop.options if o.is_unlock]
        assert len(unlock_options) == 3

    def test_includes_upgrade_option_for_basic_weapon(self):
        system = WeaponSystem()
        shop = UpgradeShop(system)
        shop.refresh_options()
        basic_options = [o for o in shop.options if o.weapon_type == WeaponType.BASIC]
        assert len(basic_options) == 1
        assert basic_options[0].is_unlock is False

    def test_includes_continue_option(self):
        system = WeaponSystem()
        shop = UpgradeShop(system)
        shop.refresh_options()
        continue_options = [o for o in shop.options if "Continue" in o.name]
        assert len(continue_options) == 1

    def test_unlocked_weapon_shows_upgrade_instead_of_unlock(self):
        system = WeaponSystem()
        system.unlock_weapon(WeaponType.SPREAD)
        shop = UpgradeShop(system)
        shop.refresh_options()
        spread_options = [o for o in shop.options if o.weapon_type == WeaponType.SPREAD]
        assert len(spread_options) == 1
        assert spread_options[0].is_unlock is False

    def test_max_level_weapon_shows_max_indicator(self):
        system = WeaponSystem()
        for _ in range(4):
            system.upgrade_weapon(WeaponType.BASIC)
        shop = UpgradeShop(system)
        shop.refresh_options()
        basic_options = [o for o in shop.options if o.weapon_type == WeaponType.BASIC]
        assert "MAX" in basic_options[0].name
        assert basic_options[0].cost == 0


class TestUpgradeShopPurchase:
    def test_purchase_with_insufficient_points_fails(self):
        system = WeaponSystem()
        shop = UpgradeShop(system)
        shop.open()
        shop.selected_index = 0
        closed, remaining_points = shop._purchase(0)
        assert remaining_points == 0

    def test_purchase_unlock_deducts_points(self):
        system = WeaponSystem()
        shop = UpgradeShop(system)
        shop.open()
        spread_idx = next(
            i for i, o in enumerate(shop.options)
            if o.weapon_type == WeaponType.SPREAD and o.is_unlock
        )
        shop.selected_index = spread_idx
        cost = shop.options[spread_idx].cost
        _, remaining = shop._purchase(cost + 100)
        assert remaining == 100

    def test_purchase_unlock_unlocks_weapon(self):
        system = WeaponSystem()
        shop = UpgradeShop(system)
        shop.open()
        spread_idx = next(
            i for i, o in enumerate(shop.options)
            if o.weapon_type == WeaponType.SPREAD and o.is_unlock
        )
        shop.selected_index = spread_idx
        cost = shop.options[spread_idx].cost
        shop._purchase(cost)
        assert system.is_weapon_unlocked(WeaponType.SPREAD)

    def test_purchase_upgrade_increases_level(self):
        system = WeaponSystem()
        initial_level = system.get_weapon_level(WeaponType.BASIC)
        shop = UpgradeShop(system)
        shop.open()
        basic_idx = next(
            i for i, o in enumerate(shop.options)
            if o.weapon_type == WeaponType.BASIC
        )
        shop.selected_index = basic_idx
        cost = shop.options[basic_idx].cost
        shop._purchase(cost + 1000)
        assert system.get_weapon_level(WeaponType.BASIC) == initial_level + 1

    def test_purchase_continue_closes_shop(self):
        system = WeaponSystem()
        shop = UpgradeShop(system)
        shop.open()
        continue_idx = next(
            i for i, o in enumerate(shop.options) if "Continue" in o.name
        )
        shop.selected_index = continue_idx
        closed, _ = shop._purchase(1000)
        assert closed is True
        assert shop.is_active is False

    def test_purchase_max_level_weapon_fails(self):
        system = WeaponSystem()
        for _ in range(4):
            system.upgrade_weapon(WeaponType.BASIC)
        shop = UpgradeShop(system)
        shop.open()
        basic_idx = next(
            i for i, o in enumerate(shop.options)
            if o.weapon_type == WeaponType.BASIC
        )
        shop.selected_index = basic_idx
        _, remaining = shop._purchase(10000)
        assert remaining == 10000


class TestUpgradeShopNavigation:
    def test_navigate_up_decreases_index(self):
        system = WeaponSystem()
        shop = UpgradeShop(system)
        shop.open()
        shop.selected_index = 2
        event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_UP)
        shop.handle_event(event, 1000)
        assert shop.selected_index == 1

    def test_navigate_down_increases_index(self):
        system = WeaponSystem()
        shop = UpgradeShop(system)
        shop.open()
        shop.selected_index = 1
        event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN)
        shop.handle_event(event, 1000)
        assert shop.selected_index == 2

    def test_navigate_up_wraps_around(self):
        system = WeaponSystem()
        shop = UpgradeShop(system)
        shop.open()
        shop.selected_index = 0
        event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_UP)
        shop.handle_event(event, 1000)
        assert shop.selected_index == len(shop.options) - 1

    def test_navigate_down_wraps_around(self):
        system = WeaponSystem()
        shop = UpgradeShop(system)
        shop.open()
        shop.selected_index = len(shop.options) - 1
        event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN)
        shop.handle_event(event, 1000)
        assert shop.selected_index == 0

    def test_escape_closes_shop(self):
        system = WeaponSystem()
        shop = UpgradeShop(system)
        shop.open()
        event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)
        closed, _ = shop.handle_event(event, 1000)
        assert closed is True
        assert shop.is_active is False


class TestUpgradeShopCosts:
    def test_spread_unlock_cost(self):
        assert UpgradeShop.UNLOCK_COSTS[WeaponType.SPREAD] == 500

    def test_laser_unlock_cost(self):
        assert UpgradeShop.UNLOCK_COSTS[WeaponType.LASER] == 800

    def test_homing_unlock_cost(self):
        assert UpgradeShop.UNLOCK_COSTS[WeaponType.HOMING] == 1000

    def test_upgrade_cost_increases_with_level(self):
        system = WeaponSystem()
        shop = UpgradeShop(system)
        shop.open()
        basic_option = next(o for o in shop.options if o.weapon_type == WeaponType.BASIC)
        cost_at_level_1 = basic_option.cost

        system.upgrade_weapon(WeaponType.BASIC)
        shop.refresh_options()
        basic_option = next(o for o in shop.options if o.weapon_type == WeaponType.BASIC)
        cost_at_level_2 = basic_option.cost

        assert cost_at_level_2 > cost_at_level_1


class TestUpgradeShopHandleEventInactive:
    def test_inactive_shop_ignores_events(self):
        system = WeaponSystem()
        shop = UpgradeShop(system)
        event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)
        closed, points = shop.handle_event(event, 1000)
        assert closed is False
        assert points == 1000
