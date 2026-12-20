import tempfile
import unittest
from pathlib import Path
from packages.connectors.files import file_metadata
from packages.connector_sdk import Capability, Registry

class ScopeTests(unittest.TestCase):
    def test_scope(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "allowed"
            root.mkdir()
            (root / "file.txt").write_text("abc")
            (Path(directory) / "outside.txt").write_text("secret")
            self.assertEqual(file_metadata(root, "file.txt")["size"], 3)
            with self.assertRaises(PermissionError):
                file_metadata(root, "../outside.txt")

    def test_registry(self):
        registry = Registry()
        registry.register(Capability("test", 1, True, "local", lambda: 42))
        self.assertEqual(registry.invoke_read_only("test", 1), 42)
        with self.assertRaises(PermissionError):
            registry.invoke_read_only("test", 1, stopped=True)
        with self.assertRaises(ValueError):
            registry.register(Capability("test", 1, True, "local", lambda: 0))
