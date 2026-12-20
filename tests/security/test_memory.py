import tempfile
import unittest
from pathlib import Path
from services.backend.memory import Memory

class MemoryTests(unittest.TestCase):
    def test_owner_and_opt_in(self):
        with tempfile.TemporaryDirectory() as directory:
            memory = Memory(Path(directory) / "memory.sqlite")
            with self.assertRaises(PermissionError):
                memory.add("a", "hello")
            key = memory.add("a", "hello", enabled=True)
            self.assertEqual(memory.retrieve("b"), [])
            memory.forget("b", key)
            self.assertEqual(memory.retrieve("a")[0][1], "hello")
            memory.forget("a", key)
            self.assertEqual(memory.retrieve("a"), [])
