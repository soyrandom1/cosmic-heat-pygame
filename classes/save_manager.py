import json
import os
from pathlib import Path
from typing import Optional
from .weapons import WeaponSystem


class SaveManager:
    DEFAULT_SAVE_PATH = "save_data.json"

    def __init__(self, save_path: str = None):
        self.save_path = save_path or self.DEFAULT_SAVE_PATH

    def save(
        self,
        weapon_system: WeaponSystem,
        points: int,
        wave: int,
        hi_score: int,
    ) -> bool:
        data = {
            "version": 1,
            "weapon_system": weapon_system.to_dict(),
            "points": points,
            "wave": wave,
            "hi_score": hi_score,
        }
        try:
            with open(self.save_path, "w") as f:
                json.dump(data, f, indent=2)
            return True
        except (IOError, OSError):
            return False

    def load(self) -> Optional[dict]:
        if not os.path.exists(self.save_path):
            return None
        try:
            with open(self.save_path, "r") as f:
                data = json.load(f)
            if "version" not in data:
                return None
            return data
        except (IOError, OSError, json.JSONDecodeError):
            return None

    def load_weapon_system(self) -> Optional[WeaponSystem]:
        data = self.load()
        if data and "weapon_system" in data:
            return WeaponSystem.from_dict(data["weapon_system"])
        return None

    def load_points(self) -> int:
        data = self.load()
        if data and "points" in data:
            return data["points"]
        return 0

    def load_wave(self) -> int:
        data = self.load()
        if data and "wave" in data:
            return data["wave"]
        return 1

    def load_hi_score(self) -> int:
        data = self.load()
        if data and "hi_score" in data:
            return data["hi_score"]
        return 0

    def delete_save(self) -> bool:
        if os.path.exists(self.save_path):
            try:
                os.remove(self.save_path)
                return True
            except (IOError, OSError):
                return False
        return True

    def has_save(self) -> bool:
        return os.path.exists(self.save_path) and self.load() is not None
