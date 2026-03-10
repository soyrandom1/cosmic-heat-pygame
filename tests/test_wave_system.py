import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'

import pygame
pygame.init()


from classes.wave_system import WaveSystem, WaveState, ProceduralWaveGenerator, IWaveGenerator


class MockWaveGenerator(IWaveGenerator):
    def __init__(self, config=None):
        self.config = config or [("enemy1", 5, 30)]
    
    def generate_wave(self, wave_number):
        return self.config


class TestWaveSystem(unittest.TestCase):
    def setUp(self):
        self.wave_system = WaveSystem(wave_generator=MockWaveGenerator())
    
    def test_initial_state(self):
        self.assertEqual(self.wave_system.current_wave, 0)
        self.assertEqual(self.wave_system.state, WaveState.WAITING)
    
    def test_start_new_wave(self):
        self.wave_system.start_new_wave()
        self.assertEqual(self.wave_system.current_wave, 1)
        self.assertEqual(self.wave_system.state, WaveState.ACTIVE)
    
    def test_enemy_killed_decrements_remaining(self):
        self.wave_system.start_new_wave()
        initial = self.wave_system.enemies_remaining
        self.wave_system.enemy_killed(100)
        self.assertEqual(self.wave_system.enemies_remaining, initial - 1)
    
    def test_wave_completes_when_all_killed(self):
        self.wave_system = WaveSystem(wave_generator=MockWaveGenerator([("enemy1", 1, 0)]))
        self.wave_system.start_new_wave()
        
        for _ in range(100):
            self.wave_system.update(1)
        
        self.wave_system.enemy_killed(100)
        self.assertEqual(self.wave_system.state, WaveState.COMPLETE)
    
    def test_reset(self):
        self.wave_system.start_new_wave()
        self.wave_system.reset()
        self.assertEqual(self.wave_system.current_wave, 0)
        self.assertEqual(self.wave_system.state, WaveState.WAITING)
    
    def test_is_active(self):
        self.assertFalse(self.wave_system.is_active())
        self.wave_system.start_new_wave()
        self.assertTrue(self.wave_system.is_active())


class TestProceduralWaveGenerator(unittest.TestCase):
    def setUp(self):
        self.generator = ProceduralWaveGenerator()
    
    def test_generates_wave_config(self):
        config = self.generator.generate_wave(1)
        self.assertIsInstance(config, list)
        self.assertGreater(len(config), 0)
    
    def test_wave_scaling(self):
        config1 = self.generator.generate_wave(1)
        config10 = self.generator.generate_wave(10)
        
        count1 = sum(c[1] for c in config1)
        count10 = sum(c[1] for c in config10)
        
        self.assertGreater(count10, count1)
    
    def test_boss_spawns_on_correct_waves(self):
        config5 = self.generator.generate_wave(5)
        boss_types = [c[0] for c in config5]
        self.assertIn("boss1", boss_types)


if __name__ == '__main__':
    unittest.main()
