import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from packages.security import provider_store

@unittest.skipUnless(os.name == "nt", "Windows DPAPI required")
class ProviderStoreTests(unittest.TestCase):
    def test_current_user_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "providers.dpapi"
            with patch.dict(os.environ, {"JARVIS_VAULT_PATH": str(path)}):
                provider_store.save({"OPENAI_API_KEY": "test-only"})
                self.assertNotIn(b"test-only", path.read_bytes())
                self.assertEqual(provider_store.load()["OPENAI_API_KEY"], "test-only")
