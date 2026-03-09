import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
pygame.init()

from classes.wave_manager import WaveManager


class TestWaveManagerInitialization:
    def test_starts_at_wave_1(self):
        manager = WaveManager()
        assert manager.current_wave == 1

    def test_starts_with_zero_enemies_spawned(self):
        manager = WaveManager()
        assert manager.enemies_spawned == 0

    def test_starts_with_zero_enemies_killed(self):
        manager = WaveManager()
        assert manager.enemies_killed == 0

    def test_starts_with_wave_active(self):
        manager = WaveManager()
        assert manager.wave_active is True

    def test_starts_not_between_waves(self):
        manager = WaveManager()
        assert manager.between_waves is False


class TestWaveManagerEnemiesRequired:
    def test_wave_1_requires_5_enemies(self):
        manager = WaveManager()
        assert manager.enemies_required == 5

    def test_wave_2_requires_8_enemies(self):
        manager = WaveManager()
        manager.current_wave = 2
        assert manager.enemies_required == 8

    def test_wave_5_requires_17_enemies(self):
        manager = WaveManager()
        manager.current_wave = 5
        assert manager.enemies_required == 17


class TestWaveManagerEnemyTracking:
    def test_enemy_killed_increments_count(self):
        manager = WaveManager()
        manager.enemy_killed()
        assert manager.enemies_killed == 1

    def test_enemy_spawned_increments_count(self):
        manager = WaveManager()
        manager.enemy_spawned()
        assert manager.enemies_spawned == 1

    def test_can_spawn_when_below_limit(self):
        manager = WaveManager()
        assert manager.can_spawn_enemy() is True

    def test_cannot_spawn_when_at_limit(self):
        manager = WaveManager()
        for _ in range(manager.enemies_required):
            manager.enemy_spawned()
        assert manager.can_spawn_enemy() is False

    def test_cannot_spawn_when_wave_inactive(self):
        manager = WaveManager()
        manager.wave_active = False
        assert manager.can_spawn_enemy() is False


class TestWaveManagerWaveCompletion:
    def test_wave_not_complete_initially(self):
        manager = WaveManager()
        assert manager.wave_complete is False

    def test_wave_complete_when_all_enemies_killed(self):
        manager = WaveManager()
        for _ in range(manager.enemies_required):
            manager.enemy_killed()
        assert manager.wave_complete is True

    def test_killing_required_enemies_triggers_wave_complete(self):
        manager = WaveManager()
        required = manager.enemies_required
        for _ in range(required):
            manager.enemy_killed()
        assert manager.show_wave_complete is True
        assert manager.wave_active is False


class TestWaveManagerNextWave:
    def test_start_next_wave_increments_wave_number(self):
        manager = WaveManager()
        manager.start_next_wave()
        assert manager.current_wave == 2

    def test_start_next_wave_resets_enemy_counts(self):
        manager = WaveManager()
        manager.enemies_spawned = 10
        manager.enemies_killed = 5
        manager.start_next_wave()
        assert manager.enemies_spawned == 0
        assert manager.enemies_killed == 0

    def test_start_next_wave_activates_wave(self):
        manager = WaveManager()
        manager.wave_active = False
        manager.start_next_wave()
        assert manager.wave_active is True

    def test_start_next_wave_clears_between_waves_flag(self):
        manager = WaveManager()
        manager.between_waves = True
        manager.start_next_wave()
        assert manager.between_waves is False


class TestWaveManagerReset:
    def test_reset_returns_to_wave_1(self):
        manager = WaveManager()
        manager.current_wave = 5
        manager.reset()
        assert manager.current_wave == 1

    def test_reset_clears_enemy_counts(self):
        manager = WaveManager()
        manager.enemies_spawned = 20
        manager.enemies_killed = 15
        manager.reset()
        assert manager.enemies_spawned == 0
        assert manager.enemies_killed == 0

    def test_reset_activates_wave(self):
        manager = WaveManager()
        manager.wave_active = False
        manager.reset()
        assert manager.wave_active is True

    def test_reset_clears_flags(self):
        manager = WaveManager()
        manager.show_wave_complete = True
        manager.between_waves = True
        manager.reset()
        assert manager.show_wave_complete is False
        assert manager.between_waves is False


class TestWaveManagerSetWave:
    def test_set_wave_changes_current_wave(self):
        manager = WaveManager()
        manager.set_wave(10)
        assert manager.current_wave == 10

    def test_set_wave_minimum_is_1(self):
        manager = WaveManager()
        manager.set_wave(0)
        assert manager.current_wave == 1
        manager.set_wave(-5)
        assert manager.current_wave == 1

    def test_set_wave_resets_counts(self):
        manager = WaveManager()
        manager.enemies_spawned = 10
        manager.enemies_killed = 5
        manager.set_wave(3)
        assert manager.enemies_spawned == 0
        assert manager.enemies_killed == 0


class TestWaveManagerModifiers:
    def test_spawn_rate_modifier_increases_with_wave(self):
        manager = WaveManager()
        wave_1_modifier = manager.spawn_rate_modifier
        manager.current_wave = 5
        wave_5_modifier = manager.spawn_rate_modifier
        assert wave_5_modifier > wave_1_modifier

    def test_enemy_health_modifier_increases_with_wave(self):
        manager = WaveManager()
        wave_1_modifier = manager.enemy_health_modifier
        manager.current_wave = 5
        wave_5_modifier = manager.enemy_health_modifier
        assert wave_5_modifier > wave_1_modifier

    def test_enemy_speed_modifier_increases_with_wave(self):
        manager = WaveManager()
        wave_1_modifier = manager.enemy_speed_modifier
        manager.current_wave = 5
        wave_5_modifier = manager.enemy_speed_modifier
        assert wave_5_modifier > wave_1_modifier

    def test_wave_1_modifiers_are_1(self):
        manager = WaveManager()
        assert manager.spawn_rate_modifier == 1.0
        assert manager.enemy_health_modifier == 1.0
        assert manager.enemy_speed_modifier == 1.0


class TestWaveManagerUpdate:
    def test_update_returns_false_when_not_showing_complete(self):
        manager = WaveManager()
        assert manager.update() is False

    def test_update_returns_false_during_delay(self):
        manager = WaveManager()
        manager.show_wave_complete = True
        manager.wave_complete_time = pygame.time.get_ticks()
        assert manager.update() is False

    def test_update_returns_true_after_delay(self):
        manager = WaveManager()
        manager.show_wave_complete = True
        manager.wave_complete_time = pygame.time.get_ticks() - manager.wave_complete_delay - 100
        result = manager.update()
        assert result is True
        assert manager.between_waves is True
        assert manager.show_wave_complete is False
