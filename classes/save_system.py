"""
Save/load system for persisting player progress.
"""

import json
import os
from pathlib import Path


class SaveSystem:
    """Handles saving and loading game progress."""
    
    SAVE_DIR = Path.home() / ".cosmic_heat"
    SAVE_FILE = SAVE_DIR / "save_data.json"
    
    DEFAULT_DATA = {
        "hi_score": 0,
        "total_points_earned": 0,
        "waves_completed": 0,
        "weapon_data": None,
    }
    
    @classmethod
    def ensure_save_dir(cls):
        """Create save directory if it doesn't exist."""
        cls.SAVE_DIR.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def save(cls, data):
        """Save game data to file."""
        cls.ensure_save_dir()
        try:
            with open(cls.SAVE_FILE, 'w') as f:
                json.dump(data, f, indent=2)
            return True
        except (IOError, OSError) as e:
            print(f"Failed to save game: {e}")
            return False
    
    @classmethod
    def load(cls):
        """Load game data from file, return default data if not found."""
        try:
            if cls.SAVE_FILE.exists():
                with open(cls.SAVE_FILE, 'r') as f:
                    data = json.load(f)
                # Merge with defaults in case save file is missing keys
                return {**cls.DEFAULT_DATA, **data}
        except (IOError, OSError, json.JSONDecodeError) as e:
            print(f"Failed to load save data: {e}")
        
        return cls.DEFAULT_DATA.copy()
    
    @classmethod
    def delete_save(cls):
        """Delete save file (for reset functionality)."""
        try:
            if cls.SAVE_FILE.exists():
                os.remove(cls.SAVE_FILE)
            return True
        except OSError as e:
            print(f"Failed to delete save: {e}")
            return False
    
    @classmethod
    def save_exists(cls):
        """Check if a save file exists."""
        return cls.SAVE_FILE.exists()


class GameProgress:
    """Tracks and manages game progress."""
    
    def __init__(self):
        self.hi_score = 0
        self.total_points_earned = 0
        self.waves_completed = 0
        self.weapon_data = None
        self.load()
    
    def load(self):
        """Load progress from save file."""
        data = SaveSystem.load()
        self.hi_score = data.get("hi_score", 0)
        self.total_points_earned = data.get("total_points_earned", 0)
        self.waves_completed = data.get("waves_completed", 0)
        self.weapon_data = data.get("weapon_data")
    
    def save(self):
        """Save current progress to file."""
        data = {
            "hi_score": self.hi_score,
            "total_points_earned": self.total_points_earned,
            "waves_completed": self.waves_completed,
            "weapon_data": self.weapon_data,
        }
        return SaveSystem.save(data)
    
    def update_hi_score(self, score):
        """Update high score if new score is higher."""
        if score > self.hi_score:
            self.hi_score = score
            self.save()
            return True
        return False
    
    def add_points(self, points):
        """Track total points earned across all games."""
        self.total_points_earned += points
    
    def complete_wave(self, wave_number):
        """Update waves completed if this is a new record."""
        if wave_number > self.waves_completed:
            self.waves_completed = wave_number
    
    def save_weapon_progress(self, weapon_system):
        """Save weapon upgrade progress."""
        self.weapon_data = weapon_system.get_save_data()
        self.save()
    
    def load_weapon_progress(self, weapon_system):
        """Load weapon upgrade progress into weapon system."""
        if self.weapon_data:
            weapon_system.load_save_data(self.weapon_data)
    
    def reset(self):
        """Reset all progress."""
        self.hi_score = 0
        self.total_points_earned = 0
        self.waves_completed = 0
        self.weapon_data = None
        SaveSystem.delete_save()
