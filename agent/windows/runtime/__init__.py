"""Local Windows agent runtime foundation."""
from datetime import datetime, timezone
from uuid import UUID

from packages.contracts import AgentHeartbeat


def make_heartbeat(device_id: UUID) -> AgentHeartbeat:
    """Create a heartbeat for an enrolled device without transmitting it."""
    return AgentHeartbeat(device_id=device_id, observed_at=datetime.now(timezone.utc))
