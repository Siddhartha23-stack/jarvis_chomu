"""Tests for the initial shared protocol and agent runtime."""
import unittest
from datetime import datetime, timezone
from uuid import uuid4

from agent.windows.runtime import make_heartbeat
from packages.contracts import AgentHeartbeat


class HeartbeatTests(unittest.TestCase):
    def test_heartbeat_serializes_device_and_utc_time(self):
        device = uuid4()
        heartbeat = make_heartbeat(device)
        self.assertEqual(heartbeat.to_dict()["device_id"], str(device))
        self.assertEqual(heartbeat.observed_at.utcoffset().total_seconds(), 0)
        self.assertEqual(heartbeat.to_dict()["protocol_version"], 1)

    def test_rejects_naive_time(self):
        with self.assertRaises(ValueError):
            AgentHeartbeat(uuid4(), datetime(2026, 1, 1))

    def test_rejects_invalid_device(self):
        with self.assertRaises(ValueError):
            AgentHeartbeat("invalid", datetime.now(timezone.utc))

    def test_rejects_unknown_version(self):
        with self.assertRaises(ValueError):
            AgentHeartbeat(uuid4(), datetime.now(timezone.utc), 99)
