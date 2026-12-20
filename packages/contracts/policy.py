"""Deterministic risk classification for registered tools."""
from enum import Enum

class Decision(str, Enum):
    ALLOW = "allow"
    APPROVAL = "approval"
    DENY = "deny"

READ_ONLY = {"system.info", "window.inspect", "file.metadata", "document.inspect", "browser.research", "git.status"}
SENSITIVE = {"file.create", "app.launch", "uia.invoke", "browser.submit", "file.delete"}

def evaluate(tool, *, stopped=False, scoped=False):
    if stopped or not scoped:
        return Decision.DENY
    if tool in READ_ONLY:
        return Decision.ALLOW
    if tool in SENSITIVE:
        return Decision.APPROVAL
    return Decision.DENY
