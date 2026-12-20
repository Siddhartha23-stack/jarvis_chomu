import tempfile
import unittest
from pathlib import Path
from uuid import uuid4
from services.backend.identity import enroll, revoke, authenticate

class IdentityTests(unittest.TestCase):
    def test_enrollment_and_revocation(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "identity.sqlite"
            device = uuid4()
            token = enroll(path, device)
            self.assertTrue(authenticate(path, device, token))
            self.assertFalse(authenticate(path, device, "wrong"))
            revoke(path, device)
            self.assertFalse(authenticate(path, device, token))
