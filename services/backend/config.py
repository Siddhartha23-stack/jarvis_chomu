"""Development backend configuration."""
from dataclasses import dataclass
import os

@dataclass(frozen=True)
class Settings:
    token: str
    openai_key: str
    model: str
    eleven_key: str
    voice_id: str

    @classmethod
    def from_env(cls):
        return cls(*(os.environ.get(k, "") for k in (
            "JARVIS_DEV_TOKEN", "OPENAI_API_KEY", "JARVIS_MODEL",
            "ELEVENLABS_API_KEY", "ELEVENLABS_VOICE_ID")))
