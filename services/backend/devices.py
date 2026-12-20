"""Validate incoming device heartbeats against a development enrollment."""
from datetime import datetime, timezone
from uuid import UUID
import os

def validate_heartbeat(payload):
    enrolled = os.environ.get("JARVIS_DEVICE_ID", "")
    if not enrolled and not os.environ.get("JARVIS_IDENTITY_DB"):
        raise ValueError("No device enrolled")
    device = UUID(payload["device_id"])
    stamp = datetime.fromisoformat(payload["observed_at"])
    if (enrolled and device != UUID(enrolled)) or payload["protocol_version"] != 1:
        raise ValueError("Device or version mismatch")
    if stamp.tzinfo is None or abs((datetime.now(timezone.utc) - stamp).total_seconds()) > 60:
        raise ValueError("Stale heartbeat")
    return str(device)
