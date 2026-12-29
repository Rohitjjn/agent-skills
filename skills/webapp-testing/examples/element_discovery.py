# Modified by Rohit Badetia from the original in anthropics/skills (Apache License 2.0). See UPGRADE_NOTES.md.
"""Discover what a page offers before writing selectors.

    python examples/element_discovery.py [URL]      (default http://localhost:5173)
"""
import sys

from playwright.sync_api import sync_playwright

url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:5173"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto(url, wait_until="domcontentloaded")
    page.wait_for_selector("body")  # for an app that renders late, wait for a specific element instead

    # The accessibility tree is the quickest map of the page, and it shows the names role locators use
    print(page.locator("body").aria_snapshot())

    for role in ("button", "link", "textbox"):
        items = page.get_by_role(role).all()
        print(f"\n{len(items)} {role}(s):")
        for item in items[:10]:
            label = item.inner_text().strip() or item.get_attribute("aria-label") or item.get_attribute("name") or "[unnamed]"
            print(f"  - {label}" + (f" -> {item.get_attribute('href')}" if role == "link" else ""))

    page.screenshot(path="page_discovery.png", full_page=True)
    print("\nScreenshot saved to page_discovery.png")
    browser.close()
