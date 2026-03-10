import unittest
import sys
import os
import tempfile
import shutil
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from classes.save_system import FileSaveStorage, SaveSlotManager, GameProgress


class TestFileSaveStorage(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.storage = FileSaveStorage(save_dir=Path(self.temp_dir))
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir)
    
    def test_save_and_load(self):
        data = {"score": 100, "coins": 50}
        self.storage.save(1, data)
        loaded = self.storage.load(1)
        self.assertEqual(loaded["score"], 100)
        self.assertEqual(loaded["coins"], 50)
    
    def test_exists(self):
        self.assertFalse(self.storage.exists(1))
        self.storage.save(1, {"test": True})
        self.assertTrue(self.storage.exists(1))
    
    def test_delete(self):
        self.storage.save(1, {"test": True})
        self.storage.delete(1)
        self.assertFalse(self.storage.exists(1))


class TestSaveSlotManager(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        storage = FileSaveStorage(save_dir=Path(self.temp_dir))
        self.manager = SaveSlotManager(storage=storage)
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir)
    
    def test_create_new_save(self):
        result = self.manager.create_new_save(1)
        self.assertTrue(result)
        self.assertEqual(self.manager.get_current_slot(), 1)
    
    def test_get_slots_info(self):
        self.manager.create_new_save(1)
        slots = self.manager.get_slots_info()
        self.assertEqual(len(slots), 3)
        self.assertTrue(slots[0]['exists'])
        self.assertFalse(slots[1]['exists'])


if __name__ == '__main__':
    unittest.main()
