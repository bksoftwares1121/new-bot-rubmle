# bot.py – Obscura CDP demo (legitimate use only)
import asyncio, random, sys, subprocess, time
from playwright.async_api import async_playwright

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Version/17.0 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/119.0.0.0 Safari/537.36",
]

def get_proxy_url():
    """Return a proxy URL string for Obscura's --proxy flag, or None."""
    try:
        from proxy11 import ProxyClient
        client = ProxyClient()
        rotator = client.rotator(country="us", proxy_type="anonymous", auto_refresh=True)
        p = rotator.next()
        if p.get("username"):
            return f"http://{p['username']}:{p['password']}@{p['server']}"
        return f"http://{p['server']}"
    except Exception as e:
        print(f"[warn] proxy unavailable: {e}", file=sys.stderr)
        return None

async def check_page(url: str):
    """Start Obscura CDP server, connect Playwright, navigate, screenshot."""
    proxy = get_proxy_url()
    cmd = ["obscura", "serve", "--port", "9222", "--stealth"]
    if proxy:
        cmd.extend(["--proxy", proxy])

    proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)

    try:
        async with async_playwright() as p:
            browser = await p.chromium.connect_over_cdp("ws://127.0.0.1:9222")
            context = browser.contexts()[0] if browser.contexts() else await browser.new_context()
            await context.set_extra_http_headers({"User-Agent": random.choice(USER_AGENTS)})
            page = await context.new_page()
            await page.goto(url, timeout=30000, wait_until="domcontentloaded")
            title = await page.title()
            await page.screenshot(path="screenshot.png")
            await browser.close()
            return title
    finally:
        proc.terminate()
        proc.wait(timeout=5)

async def main():
    target = "https://example.com"  # ← replace with your own URL
    title = await check_page(target)
    print(f"OK: {title}")

if __name__ == "__main__":
    asyncio.run(main())
