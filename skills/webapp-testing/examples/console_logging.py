# Modified by Rohit Badetia from the original in anthropics/skills (Apache License 2.0). See UPGRADE_NOTES.md.
"""Capture everything the browser complains about while you use a page.

    python examples/console_logging.py [URL]        (default http://localhost:5173)
"""
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:5173"
out_dir = Path(os.environ.get("OUTPUT_DIR") or ("/mnt/user-data/outputs" if Path("/mnt/user-data/outputs").is_dir() else "."))
log = []

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 900})

    page.on("console", lambda m: log.append(f"[console.{m.type}] {m.text}"))
    page.on("pageerror", lambda e: log.append(f"[uncaught] {e}"))
    page.on("requestfailed", lambda r: log.append(f"[request failed] {r.url}"))
    page.on("response", lambda r: log.append(f"[HTTP {r.status}] {r.url}") if r.status >= 400 else None)

    page.goto(url, wait_until="domcontentloaded")
    # Interact the way a person would; role locators wait for the element on their own, e.g.:
    # page.get_by_role("link", name="Dashboard").click()
    page.wait_for_load_state("load")

    browser.close()

(out_dir / "console.log").write_text("\n".join(log), encoding="utf-8")
print(f"Captured {len(log)} message(s); saved to {out_dir / 'console.log'}")
