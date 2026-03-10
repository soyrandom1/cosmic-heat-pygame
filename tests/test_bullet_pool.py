import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'

import pygame
pygame.init()

from classes.bullet_pool import BulletPool, PooledBasicBullet, BulletPoolManager


class TestBulletPool(unittest.TestCase):
    def setUp(self):
        self.pool = BulletPool(PooledBasicBullet, initial_size=10, grow_size=5)
    
    def test_initial_pool_size(self):
        self.assertEqual(self.pool.get_pool_size(), 10)
    
    def test_acquire_returns_bullet(self):
        bullet = self.pool.acquire(100, 100)
        self.assertIsNotNone(bullet)
        self.assertTrue(bullet.is_active())
    
    def test_release_deactivates_bullet(self):
        bullet = self.pool.acquire(100, 100, play_sound=False)
        self.pool.release(bullet)
        self.assertFalse(bullet.is_active())
    
    def test_pool_grows_when_needed(self):
        for _ in range(15):
            self.pool.acquire(100, 100, play_sound=False)
        self.assertGreater(self.pool.get_pool_size(), 10)


class TestBulletPoolManager(unittest.TestCase):
    def test_singleton(self):
        manager1 = BulletPoolManager.get_instance()
        manager2 = BulletPoolManager.get_instance()
        self.assertIs(manager1, manager2)
    
    def test_get_pool(self):
        manager = BulletPoolManager.get_instance()
        pool = manager.get_pool('basic')
        self.assertIsNotNone(pool)


if __name__ == '__main__':
    unittest.main()
