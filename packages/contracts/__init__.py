"""Versioned contracts shared by backend and Windows agent."""
from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import UUID

PROTOCOL_VERSION = 1


@dataclass(frozen=True)
class AgentHeartbeat:
    device_id: UUID
    observed_at: datetime
    protocol_version: int = PROTOCOL_VERSION

    def __post_init__(self) -> None:
        if not isinstance(self.device_id, UUID):
            raise ValueError("device_id must be a UUID")
        if self.observed_at.tzinfo is None or self.observed_at.utcoffset() is None:
            raise ValueError("observed_at must be timezone-aware")
        if self.protocol_version != PROTOCOL_VERSION:
            raise ValueError("unsupported protocol version")

    def to_dict(self) -> dict:
        return {
            "device_id": str(self.device_id),
            "observed_at": self.observed_at.astimezone(timezone.utc).isoformat(),
            "protocol_version": self.protocol_version,
        }
