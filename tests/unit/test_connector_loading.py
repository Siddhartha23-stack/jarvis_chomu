import unittest
from unittest.mock import patch
from packages.connector_sdk import Registry, Capability
from packages.connector_sdk.loading import load

class LoadingTests(unittest.TestCase):
    def test_unconfigured_plugin_is_not_loaded(self):
        class Entry:
            name = "untrusted"
            def load(self):
                raise AssertionError("Must not load")
        with patch("packages.connector_sdk.loading.entry_points", return_value=[Entry()]):
            self.assertEqual(load(Registry(), set()), [])
