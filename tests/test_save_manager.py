import pytest
import tempfile
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
pygame.init()

from classes.save_manager import SaveManager
from classes.weapons import WeaponSystem, WeaponType


class TestSaveManagerBasic:
    @pytest.fixture
    def temp_save_file(self):
        fd, path = tempfile.mkstemp(suffix=".json")
        os.close(fd)
        yield path
        if os.path.exists(path):
            os.remove(path)

    def test_save_creates_file(self, temp_save_file):
        manager = SaveManager(temp_save_file)
        system = WeaponSystem()
        result = manager.save(system, 1000, 5, 5000)
        assert result is True
        assert os.path.exists(temp_save_file)

    def test_load_returns_none_for_nonexistent_file(self):
        manager = SaveManager("/nonexistent/path/save.json")
        assert manager.load() is None

    def test_save_and_load_roundtrip(self, temp_save_file):
        manager = SaveManager(temp_save_file)
        system = WeaponSystem()
        system.unlock_weapon(WeaponType.LASER)
        manager.save(system, 1500, 3, 10000)

        data = manager.load()
        assert data is not None
        assert data["points"] == 1500
        assert data["wave"] == 3
        assert data["hi_score"] == 10000


class TestSaveManagerWeaponSystem:
    @pytest.fixture
    def temp_save_file(self):
        fd, path = tempfile.mkstemp(suffix=".json")
        os.close(fd)
        yield path
        if os.path.exists(path):
            os.remove(path)

    def test_load_weapon_system_preserves_unlocks(self, temp_save_file):
        manager = SaveManager(temp_save_file)
        original = WeaponSystem()
        original.unlock_weapon(WeaponType.SPREAD)
        original.unlock_weapon(WeaponType.HOMING)
        manager.save(original, 0, 1, 0)

        loaded = manager.load_weapon_system()
        assert loaded.is_weapon_unlocked(WeaponType.BASIC)
        assert loaded.is_weapon_unlocked(WeaponType.SPREAD)
        assert loaded.is_weapon_unlocked(WeaponType.HOMING)
        assert not loaded.is_weapon_unlocked(WeaponType.LASER)

    def test_load_weapon_system_preserves_levels(self, temp_save_file):
        manager = SaveManager(temp_save_file)
        original = WeaponSystem()
        original.upgrade_weapon(WeaponType.BASIC)
        original.upgrade_weapon(WeaponType.BASIC)
        manager.save(original, 0, 1, 0)

        loaded = manager.load_weapon_system()
        assert loaded.get_weapon_level(WeaponType.BASIC) == 3

    def test_load_weapon_system_preserves_current_weapon(self, temp_save_file):
        manager = SaveManager(temp_save_file)
        original = WeaponSystem()
        original.unlock_weapon(WeaponType.LASER)
        original.switch_weapon(WeaponType.LASER)
        manager.save(original, 0, 1, 0)

        loaded = manager.load_weapon_system()
        assert loaded.current_weapon == WeaponType.LASER

    def test_load_weapon_system_returns_none_if_no_save(self):
        manager = SaveManager("/nonexistent/save.json")
        assert manager.load_weapon_system() is None


class TestSaveManagerLoadHelpers:
    @pytest.fixture
    def temp_save_file(self):
        fd, path = tempfile.mkstemp(suffix=".json")
        os.close(fd)
        yield path
        if os.path.exists(path):
            os.remove(path)

    def test_load_points(self, temp_save_file):
        manager = SaveManager(temp_save_file)
        system = WeaponSystem()
        manager.save(system, 2500, 1, 0)
        assert manager.load_points() == 2500

    def test_load_points_returns_0_if_no_save(self):
        manager = SaveManager("/nonexistent/save.json")
        assert manager.load_points() == 0

    def test_load_wave(self, temp_save_file):
        manager = SaveManager(temp_save_file)
        system = WeaponSystem()
        manager.save(system, 0, 7, 0)
        assert manager.load_wave() == 7

    def test_load_wave_returns_1_if_no_save(self):
        manager = SaveManager("/nonexistent/save.json")
        assert manager.load_wave() == 1

    def test_load_hi_score(self, temp_save_file):
        manager = SaveManager(temp_save_file)
        system = WeaponSystem()
        manager.save(system, 0, 1, 15000)
        assert manager.load_hi_score() == 15000

    def test_load_hi_score_returns_0_if_no_save(self):
        manager = SaveManager("/nonexistent/save.json")
        assert manager.load_hi_score() == 0


class TestSaveManagerDelete:
    @pytest.fixture
    def temp_save_file(self):
        fd, path = tempfile.mkstemp(suffix=".json")
        os.close(fd)
        yield path
        if os.path.exists(path):
            os.remove(path)

    def test_delete_save_removes_file(self, temp_save_file):
        manager = SaveManager(temp_save_file)
        system = WeaponSystem()
        manager.save(system, 0, 1, 0)
        assert os.path.exists(temp_save_file)

        result = manager.delete_save()
        assert result is True
        assert not os.path.exists(temp_save_file)

    def test_delete_save_returns_true_for_nonexistent_file(self):
        manager = SaveManager("/tmp/nonexistent_save_file_xyz.json")
        assert manager.delete_save() is True


class TestSaveManagerHasSave:
    @pytest.fixture
    def temp_save_file(self):
        fd, path = tempfile.mkstemp(suffix=".json")
        os.close(fd)
        yield path
        if os.path.exists(path):
            os.remove(path)

    def test_has_save_returns_true_after_save(self, temp_save_file):
        manager = SaveManager(temp_save_file)
        system = WeaponSystem()
        manager.save(system, 0, 1, 0)
        assert manager.has_save() is True

    def test_has_save_returns_false_for_nonexistent_file(self):
        manager = SaveManager("/tmp/definitely_nonexistent_file.json")
        assert manager.has_save() is False

    def test_has_save_returns_false_after_delete(self, temp_save_file):
        manager = SaveManager(temp_save_file)
        system = WeaponSystem()
        manager.save(system, 0, 1, 0)
        manager.delete_save()
        assert manager.has_save() is False


class TestSaveManagerCorruptedData:
    @pytest.fixture
    def temp_save_file(self):
        fd, path = tempfile.mkstemp(suffix=".json")
        os.close(fd)
        yield path
        if os.path.exists(path):
            os.remove(path)

    def test_load_returns_none_for_invalid_json(self, temp_save_file):
        with open(temp_save_file, "w") as f:
            f.write("not valid json {{{")
        manager = SaveManager(temp_save_file)
        assert manager.load() is None

    def test_load_returns_none_for_missing_version(self, temp_save_file):
        with open(temp_save_file, "w") as f:
            f.write('{"points": 1000}')
        manager = SaveManager(temp_save_file)
        assert manager.load() is None
