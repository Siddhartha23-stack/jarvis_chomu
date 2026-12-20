import unittest
from packages.contracts.policy import evaluate, Decision
from packages.connectors.browser_actions import submit
from packages.security.approval import issue

class PolicyTests(unittest.TestCase):
    def test_deny_by_default(self):
        self.assertEqual(evaluate("shell", scoped=True), Decision.DENY)
        self.assertEqual(evaluate("system.info", scoped=True, stopped=True), Decision.DENY)
        self.assertEqual(evaluate("file.create", scoped=True), Decision.APPROVAL)
        self.assertEqual(evaluate("system.info", scoped=True), Decision.ALLOW)
        self.assertEqual(evaluate("system.info"), Decision.DENY)

    def test_submit_rejects_changed_action(self):
        from unittest.mock import patch
        class Page:
            url = "https://example.org"
        with patch("packages.connectors.browser_actions.public_url", side_effect=lambda u: u):
            approval = issue({"tool": "browser.submit", "url": Page.url,
                              "role": "button", "name": "Send"}, b"key", "nonce")
            with self.assertRaises(PermissionError):
                submit(Page(), "button", "Delete", approval, b"key", set())
