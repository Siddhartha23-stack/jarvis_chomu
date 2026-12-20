import unittest
from packages.security.approval import issue, verify
from packages.security.redaction import redact

class ApprovalTests(unittest.TestCase):
    def test_binding_expiry_and_replay(self):
        action = {"tool": "file.write", "target": "report.txt"}
        approval = issue(action, b"test-secret", "nonce", now=100)
        self.assertTrue(verify(approval, action, b"test-secret", set(), now=101))
        self.assertFalse(verify(approval, {**action, "target": "other"}, b"test-secret", set(), now=101))
        self.assertFalse(verify(approval, action, b"test-secret", {"nonce"}, now=101))
        self.assertFalse(verify(approval, action, b"test-secret", set(), now=160))

    def test_redaction(self):
        self.assertEqual(redact({"nested": [{"token": "secret"}]}), {"nested": [{"token": "[REDACTED]"}]})
