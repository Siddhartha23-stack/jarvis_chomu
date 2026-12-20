import unittest
from packages.connectors.browser import public_url

def resolve(address):
    return lambda *args, **kwargs: [(2, 1, 6, "", (address, 443))]

class BrowserTests(unittest.TestCase):
    def test_public_only(self):
        self.assertEqual(public_url("https://example.org", resolve("8.8.8.8")), "https://example.org")
        for url, address in [("http://example.org", "8.8.8.8"), ("https://localhost", "127.0.0.1"),
                             ("https://user@example.org", "8.8.8.8"), ("https://example.org", "10.0.0.1")]:
            with self.assertRaises(PermissionError):
                public_url(url, resolve(address))
