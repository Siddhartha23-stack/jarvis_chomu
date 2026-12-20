"""Short-lived action-bound approvals for local policy gates."""
from dataclasses import dataclass
import hashlib
import hmac
import json
import time

def digest(action):
    return hashlib.sha256(json.dumps(action, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

@dataclass(frozen=True)
class Approval:
    action_hash: str
    expires: float
    nonce: str
    signature: str

def issue(action, secret, nonce, *, now=None, ttl=60):
    if not secret or not nonce or not 0 < ttl <= 300:
        raise ValueError("Invalid approval parameters")
    expiry = (time.time() if now is None else now) + ttl
    value = digest(action)
    message = json.dumps([value, expiry, nonce]).encode()
    signature = hmac.new(secret, message, hashlib.sha256).hexdigest()
    return Approval(value, expiry, nonce, signature)

def verify(approval, action, secret, used, *, now=None):
    if not secret or approval.nonce in used or (time.time() if now is None else now) >= approval.expires:
        return False
    if not hmac.compare_digest(approval.action_hash, digest(action)):
        return False
    message = json.dumps([approval.action_hash, approval.expires, approval.nonce]).encode()
    return hmac.compare_digest(approval.signature, hmac.new(secret, message, hashlib.sha256).hexdigest())
