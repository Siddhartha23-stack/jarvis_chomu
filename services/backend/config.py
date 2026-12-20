"""Backend settings. Environment variables override protected local settings."""
from dataclasses import dataclass, field
import os

@dataclass(frozen=True)
class Settings:
    token: str = field(repr=False)
    openai_key: str = field(repr=False)
    model: str
    eleven_key: str = field(repr=False)
    voice_id: str

    @classmethod
    def from_env(cls):
        from packages.security.provider_store import load
        stored = {} if os.environ.get("JARVIS_DISABLE_VAULT") == "1" else load()
        def value(key):
            return os.environ.get(key) or stored.get(key, "")
        return cls(*(value(key) for key in ("JARVIS_DEV_TOKEN", "OPENAI_API_KEY",
                    "JARVIS_MODEL", "ELEVENLABS_API_KEY", "ELEVENLABS_VOICE_ID")))
