import os
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

from services.backend.devices import validate_heartbeat
from services.backend.usage import reserve

class DeviceTests(unittest.TestCase):
    def test_enrolled_device_only(self):
        device = str(uuid4())
        payload = {"device_id": device, "observed_at": datetime.now(timezone.utc).isoformat(),
                   "protocol_version": 1}
        with patch.dict(os.environ, {"JARVIS_DEVICE_ID": device}):
            self.assertEqual(validate_heartbeat(payload), device)
            with self.assertRaises(ValueError):
                validate_heartbeat({**payload, "device_id": str(uuid4())})
            with self.assertRaises(ValueError):
                validate_heartbeat({**payload, "observed_at": "2000-01-01T00:00:00+00:00"})

    def test_request_ceiling(self):
        with tempfile.TemporaryDirectory() as directory:
            env = {"JARVIS_LEDGER_PATH": str(Path(directory) / "usage.sqlite"),
                   "JARVIS_DAILY_REQUEST_LIMIT": "1"}
            with patch.dict(os.environ, env):
                reserve("chat")
                with self.assertRaises(ValueError):
                    reserve("speech")
