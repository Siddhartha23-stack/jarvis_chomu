"""Semantic browser interaction with action-bound approval."""
from packages.security.approval import verify
from packages.connectors.browser import public_url

def submit(page, role, name, approval, secret, used):
    url = public_url(page.url)
    action = {"tool": "browser.submit", "url": url, "role": role, "name": name}
    if not verify(approval, action, secret, used):
        raise PermissionError("Approval invalid")
    locator = page.get_by_role(role, name=name, exact=True)
    if locator.count() != 1:
        raise PermissionError("Ambiguous target")
    used.add(approval.nonce)
    locator.click(timeout=5000)
    return {"previous_url": url, "current_url": page.url, "verification": "requires postcondition"}
