"""Redact sensitive structured fields before logging."""
SENSITIVE = {"authorization", "api_key", "token", "password", "secret", "cookie",
             "access_token", "refresh_token", "xi-api-key"}

def redact(value):
    if isinstance(value, dict):
        return {key: "[REDACTED]" if str(key).lower() in SENSITIVE else redact(item)
                for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [redact(item) for item in value]
    return value
