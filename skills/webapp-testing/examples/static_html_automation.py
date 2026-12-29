# Modified by Rohit Badetia from the original in anthropics/skills (Apache License 2.0). See UPGRADE_NOTES.md.
"""Drive a local HTML file through file:// (no server needed).

    python examples/static_html_automation.py path/to/page.html
"""
import os
import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

html = Path(sys.argv[1] if len(sys.argv) > 1 else "path/to/your/file.html").resolve()
out_dir = Path(os.environ.get("OUTPUT_DIR") or ("/mnt/user-data/outputs" if Path("/mnt/user-data/outputs").is_dir() else "."))

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(html.as_uri())
    page.screenshot(path=str(out_dir / "static_page.png"), full_page=True)

    # Role and label locators find elements the way a person would, and retry until they exist
    page.get_by_role("button", name="Click Me").click()
    page.get_by_label("Name").fill("Asha Rao")
    page.get_by_label("Email").fill("asha@example.com")
    page.get_by_role("button", name="Submit").click()

    # A web-first assertion waits for the result; no fixed sleep
    expect(page.get_by_text("Thanks")).to_be_visible()
    page.screenshot(path=str(out_dir / "after_submit.png"), full_page=True)
    browser.close()

print("Static HTML automation completed")
