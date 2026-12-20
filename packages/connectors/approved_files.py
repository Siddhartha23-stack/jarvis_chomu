"""Create a new scoped file after an action-bound approval."""
from pathlib import Path
from packages.security.approval import verify

def create_file(root, relative, text, approval, secret, used):
    base = Path(root).resolve(strict=True)
    target = (base / relative).resolve()
    if not target.is_relative_to(base) or target == base or len(text) > 100000:
        raise PermissionError("Invalid scope")
    action = {"tool": "file.create", "target": str(target), "text": text}
    if not verify(approval, action, secret, used):
        raise PermissionError("Approval invalid")
    used.add(approval.nonce)
    with target.open("x", encoding="utf-8") as stream:
        stream.write(text)
    return {"path": str(target), "bytes": target.stat().st_size}
