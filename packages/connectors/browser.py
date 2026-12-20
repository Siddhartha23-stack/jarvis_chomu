"""Optional Playwright browser adapter for public HTTPS research."""
import ipaddress
import socket
from urllib.parse import urlsplit

def public_url(url, resolver=socket.getaddrinfo):
    parsed = urlsplit(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise PermissionError("Public HTTPS URL required")
    if parsed.port not in (None, 443):
        raise PermissionError("Port denied")
    addresses = resolver(parsed.hostname, 443, type=socket.SOCK_STREAM)
    if not addresses or any(not ipaddress.ip_address(item[4][0]).is_global for item in addresses):
        raise PermissionError("Non-public address denied")
    return url

def research(url):
    from playwright.sync_api import sync_playwright
    public_url(url)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        context = browser.new_context(accept_downloads=False, service_workers="block")
        def guard(route):
            try:
                public_url(route.request.url)
            except (ValueError, OSError, PermissionError):
                route.abort()
            else:
                route.continue_()
        context.route("**/*", guard)
        page = context.new_page()
        try:
            response = page.goto(url, wait_until="domcontentloaded", timeout=20000)
            return {"url": page.url, "title": page.title(),
                    "status": response.status if response else None,
                    "text": page.locator("body").inner_text(timeout=5000)[:20000]}
        finally:
            context.close()
            browser.close()
