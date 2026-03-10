import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'

import pygame
pygame.init()
pygame.display.set_mode((100, 100))

from classes.shop import Shop, WeaponShopItem
from classes.weapons import WeaponSystem, WeaponType


class TestWeaponShopItem(unittest.TestCase):
    def setUp(self):
        self.item = WeaponShopItem(WeaponType.BASIC, "Test Weapon", "Test desc", 100)
    
    def test_get_cost_level_1(self):
        cost = self.item.get_cost(1)
        self.assertEqual(cost, 100)
    
    def test_get_cost_scales_with_level(self):
        cost1 = self.item.get_cost(1)
        cost2 = self.item.get_cost(2)
        self.assertGreater(cost2, cost1)
    
    def test_can_purchase_with_enough_coins(self):
        self.assertTrue(self.item.can_purchase(1000, 1))
    
    def test_cannot_purchase_at_max_level(self):
        self.assertFalse(self.item.can_purchase(10000, 5))


class TestShopPurchases(unittest.TestCase):
    def setUp(self):
        self.screen = pygame.display.get_surface()
        self.weapon_system = WeaponSystem(use_pooling=False)
    
    def test_unlock_weapon_costs_coins(self):
        shop = Shop(self.screen, self.weapon_system)
        initial_level = self.weapon_system.get_weapon_level(WeaponType.SPREAD)
        self.assertEqual(initial_level, 0)
        
        shop._selected_index = 1
        spent = shop._purchase(2000)
        
        self.assertGreater(spent, 0)
        self.assertEqual(self.weapon_system.get_weapon_level(WeaponType.SPREAD), 1)
    
    def test_upgrade_weapon_increases_level(self):
        shop = Shop(self.screen, self.weapon_system)
        initial_level = self.weapon_system.get_weapon_level(WeaponType.BASIC)
        
        shop._selected_index = 0
        shop._purchase(1000)
        
        self.assertEqual(self.weapon_system.get_weapon_level(WeaponType.BASIC), initial_level + 1)


if __name__ == '__main__':
    unittest.main()
