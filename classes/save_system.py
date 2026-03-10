import json
import os
from pathlib import Path


class ISaveStorage:
    def save(self, slot_id, data):
        raise NotImplementedError
    
    def load(self, slot_id):
        raise NotImplementedError
    
    def delete(self, slot_id):
        raise NotImplementedError
    
    def exists(self, slot_id):
        raise NotImplementedError
    
    def list_slots(self):
        raise NotImplementedError


class FileSaveStorage(ISaveStorage):
    def __init__(self, save_dir=None):
        self._save_dir = save_dir or Path.home() / ".cosmic_heat" / "saves"
        self._ensure_dir()
    
    def _ensure_dir(self):
        self._save_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_path(self, slot_id):
        return self._save_dir / f"slot_{slot_id}.json"
    
    def save(self, slot_id, data):
        try:
            with open(self._get_path(slot_id), 'w') as f:
                json.dump(data, f, indent=2)
            return True
        except (IOError, OSError):
            return False
    
    def load(self, slot_id):
        try:
            path = self._get_path(slot_id)
            if path.exists():
                with open(path, 'r') as f:
                    return json.load(f)
        except (IOError, OSError, json.JSONDecodeError):
            pass
        return None
    
    def delete(self, slot_id):
        try:
            path = self._get_path(slot_id)
            if path.exists():
                os.remove(path)
            return True
        except OSError:
            return False
    
    def exists(self, slot_id):
        return self._get_path(slot_id).exists()
    
    def list_slots(self):
        slots = []
        for i in range(1, 4):
            if self.exists(i):
                data = self.load(i)
                slots.append({
                    'id': i,
                    'exists': True,
                    'data': data
                })
            else:
                slots.append({
                    'id': i,
                    'exists': False,
                    'data': None
                })
        return slots


class SaveSlotManager:
    MAX_SLOTS = 3
    
    DEFAULT_SLOT_DATA = {
        "score": 0,
        "coins": 0,
        "hi_score": 0,
        "total_coins_earned": 0,
        "waves_completed": 0,
        "weapon_data": None,
        "wave_data": None,
        "player_life": 200,
        "bullet_counter": 200,
        "timestamp": None,
    }
    
    def __init__(self, storage=None):
        self._storage = storage or FileSaveStorage()
        self._current_slot = None
    
    def get_slots_info(self):
        slots = []
        for i in range(1, self.MAX_SLOTS + 1):
            data = self._storage.load(i)
            if data:
                slots.append({
                    'id': i,
                    'exists': True,
                    'hi_score': data.get('hi_score', 0),
                    'waves_completed': data.get('waves_completed', 0),
                    'coins': data.get('coins', 0),
                    'timestamp': data.get('timestamp'),
                })
            else:
                slots.append({
                    'id': i,
                    'exists': False,
                })
        return slots
    
    def create_new_save(self, slot_id):
        if slot_id < 1 or slot_id > self.MAX_SLOTS:
            return False
        import time
        data = self.DEFAULT_SLOT_DATA.copy()
        data['timestamp'] = time.strftime("%Y-%m-%d %H:%M")
        self._storage.save(slot_id, data)
        self._current_slot = slot_id
        return True
    
    def load_slot(self, slot_id):
        if slot_id < 1 or slot_id > self.MAX_SLOTS:
            return None
        data = self._storage.load(slot_id)
        if data:
            self._current_slot = slot_id
        return data
    
    def save_to_current_slot(self, data):
        if self._current_slot is None:
            return False
        import time
        data['timestamp'] = time.strftime("%Y-%m-%d %H:%M")
        return self._storage.save(self._current_slot, data)
    
    def delete_slot(self, slot_id):
        if slot_id < 1 or slot_id > self.MAX_SLOTS:
            return False
        if self._current_slot == slot_id:
            self._current_slot = None
        return self._storage.delete(slot_id)
    
    def get_current_slot(self):
        return self._current_slot
    
    def set_current_slot(self, slot_id):
        self._current_slot = slot_id


class GlobalSaveStorage(ISaveStorage):
    def __init__(self, save_dir=None):
        self._save_dir = save_dir or Path.home() / ".cosmic_heat"
        self._save_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_path(self, slot_id):
        return self._save_dir / "global_save.json"
    
    def save(self, slot_id, data):
        try:
            with open(self._get_path(slot_id), 'w') as f:
                json.dump(data, f, indent=2)
            return True
        except (IOError, OSError):
            return False
    
    def load(self, slot_id):
        try:
            path = self._get_path(slot_id)
            if path.exists():
                with open(path, 'r') as f:
                    return json.load(f)
        except (IOError, OSError, json.JSONDecodeError):
            pass
        return None
    
    def delete(self, slot_id):
        try:
            path = self._get_path(slot_id)
            if path.exists():
                os.remove(path)
            return True
        except OSError:
            return False
    
    def exists(self, slot_id):
        return self._get_path(slot_id).exists()
    
    def list_slots(self):
        return []


class GameProgress:
    def __init__(self, slot_manager=None):
        self._slot_manager = slot_manager or SaveSlotManager()
        self._global_storage = GlobalSaveStorage()
        self.hi_score = 0
        self.total_coins_earned = 0
        self.waves_completed = 0
        self.weapon_data = None
        self.wave_data = None
        self.score = 0
        self.coins = 0
        self.player_life = 200
        self.bullet_counter = 200
        self._load_global()
    
    def _load_global(self):
        data = self._global_storage.load(0)
        if data:
            self.hi_score = data.get('hi_score', 0)
    
    def _save_global(self):
        self._global_storage.save(0, {'hi_score': self.hi_score})
    
    def load_from_slot(self, slot_id):
        data = self._slot_manager.load_slot(slot_id)
        if data:
            self.score = data.get('score', 0)
            self.coins = data.get('coins', 0)
            self.hi_score = max(self.hi_score, data.get('hi_score', 0))
            self.total_coins_earned = data.get('total_coins_earned', 0)
            self.waves_completed = data.get('waves_completed', 0)
            self.weapon_data = data.get('weapon_data')
            self.wave_data = data.get('wave_data')
            self.player_life = data.get('player_life', 200)
            self.bullet_counter = data.get('bullet_counter', 200)
            return True
        return False
    
    def start_new_game(self, slot_id):
        if self._slot_manager.create_new_save(slot_id):
            self.score = 0
            self.coins = 0
            self.total_coins_earned = 0
            self.waves_completed = 0
            self.weapon_data = None
            self.wave_data = None
            self.player_life = 200
            self.bullet_counter = 200
            return True
        return False
    
    def save(self):
        data = {
            'score': self.score,
            'coins': self.coins,
            'hi_score': self.hi_score,
            'total_coins_earned': self.total_coins_earned,
            'waves_completed': self.waves_completed,
            'weapon_data': self.weapon_data,
            'wave_data': self.wave_data,
            'player_life': self.player_life,
            'bullet_counter': self.bullet_counter,
        }
        self._save_global()
        return self._slot_manager.save_to_current_slot(data)
    
    def update_hi_score(self, score):
        if score > self.hi_score:
            self.hi_score = score
            self._save_global()
            return True
        return False
    
    def add_coins(self, amount):
        self.coins += amount
        self.total_coins_earned += amount
    
    def spend_coins(self, amount):
        if self.coins >= amount:
            self.coins -= amount
            return True
        return False
    
    def add_score(self, points):
        self.score += points
    
    def complete_wave(self, wave_number):
        if wave_number > self.waves_completed:
            self.waves_completed = wave_number
    
    def save_weapon_progress(self, weapon_system):
        self.weapon_data = weapon_system.get_save_data()
        self.save()
    
    def load_weapon_progress(self, weapon_system):
        if self.weapon_data:
            weapon_system.load_save_data(self.weapon_data)
    
    def save_wave_progress(self, wave_system):
        self.wave_data = wave_system.get_save_data()
        self.save()
    
    def load_wave_progress(self, wave_system):
        if self.wave_data:
            wave_system.load_save_data(self.wave_data)
    
    def reset(self):
        self.score = 0
        self.coins = 0
        self.total_coins_earned = 0
        self.waves_completed = 0
        self.weapon_data = None
        self.wave_data = None
        self.player_life = 200
        self.bullet_counter = 200
    
    def get_slot_manager(self):
        return self._slot_manager
