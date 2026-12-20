"""Optional local Chromium smoke test. Run with JARVIS_BROWSER_SMOKE=1."""
import os
import unittest

@unittest.skipUnless(os.environ.get("JARVIS_BROWSER_SMOKE") == "1", "optional browser smoke")
class BrowserSmoke(unittest.TestCase):
    def test_semantic_access(self):
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                page = browser.new_page()
                page.set_content('<html><title>Test</title><button>Example</button></html>')
                self.assertEqual(page.title(), "Test")
                self.assertEqual(page.get_by_role("button", name="Example").count(), 1)
            finally:
                browser.close()
