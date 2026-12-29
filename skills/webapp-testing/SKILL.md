---
# Edition of anthropics/skills/webapp-testing maintained by Rohit Badetia. Modified by Rohit Badetia from the original in anthropics/skills (Apache License 2.0). See UPGRADE_NOTES.md.
name: webapp-testing
description: Toolkit for testing and inspecting local web applications with Playwright. Use whenever the user wants a web app or page tested, debugged in a real browser, screenshotted or visually reviewed, including checking a design you just built, reading browser console errors, or exercising a flow end to end. Includes a server-lifecycle helper and a screenshot matrix across screen sizes and colour schemes.
license: Complete terms in LICENSE.txt
metadata:
  version: "1.0.0"
  author: "Rohit Badetia"
  original_author: "Anthropic"
  based_on: "anthropics/skills/webapp-testing (Apache-2.0)"
  tags: "testing, playwright, browser, screenshots, qa"
  triggers: "test my web app; screenshot the page; debug in a real browser; check the UI on mobile widths; Playwright test; check the site on a phone; does my local site render properly"
---

# Web Application Testing

Write native Python Playwright scripts. Two helpers do the fiddly parts. Run each with `--help` first and treat them as black boxes: their source is long and rarely needs reading.

- `scripts/with_server.py` starts one or more servers, waits until their ports answer, runs your command, then stops everything it started, children included. If a server dies at startup it prints that server's last output instead of timing out.
- `scripts/screenshot_matrix.py` captures a page at several widths and colour schemes (optionally with reduced motion) and reports console errors, failed requests, horizontal overflow and images without alt text. Use it to review a design you built, and look at every PNG it writes.

## Choose an approach

```
Task → Is it static HTML?
    ├─ Yes → Open the file via file:// (examples/static_html_automation.py), or read it to find selectors
    └─ No (dynamic app) → Is the server already running?
        ├─ No  → python scripts/with_server.py --help, then wrap your script with it
        └─ Yes → Reconnaissance, then action:
            1. Load the page and take a screenshot or an accessibility snapshot
            2. Choose locators from what is actually rendered
            3. Act and assert
```

```bash
python scripts/with_server.py --server "npm run dev" --port 5173 -- python your_automation.py

python scripts/with_server.py \
  --server "cd backend && python server.py" --port 3000 \
  --server "cd frontend && npm run dev" --port 5173 \
  -- python your_automation.py
```

Your script then contains only Playwright logic; the servers are already up:

```python
from playwright.sync_api import expect, sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto("http://localhost:5173", wait_until="domcontentloaded")
    page.get_by_role("button", name="Save").click()
    expect(page.get_by_text("Saved")).to_be_visible()
    browser.close()
```

## Waiting well

Playwright locators and `expect` assertions wait for elements by themselves, so most scripts need no explicit waits. Prefer these:

- **Locators that resemble how a person finds things**: `get_by_role`, `get_by_label`, `get_by_text`, `get_by_test_id`. They survive markup changes that break CSS selectors.
- **Web-first assertions**: `expect(locator).to_be_visible()`, `to_have_text()`. They retry until they pass or time out.
- **A specific element or response** (`wait_for_selector`, `expect_response`) when the page does background work.

Avoid `wait_for_load_state("networkidle")` as the signal that a page is ready: apps with polling, websockets or analytics never go idle, and Playwright's own documentation discourages it. Avoid fixed `wait_for_timeout()` except while debugging.

## Reconnaissance, then action

1. Inspect the rendered page: `page.screenshot(path="inspect.png", full_page=True)` and `page.locator("body").aria_snapshot()`, which prints the accessibility tree with the names role locators use.
2. Choose locators from that output, not from guesses about the source.
3. Act, then assert on the visible result.

## Evidence when something is wrong

- Console and network: `examples/console_logging.py` records console messages, uncaught errors, failed requests and 4xx/5xx responses.
- A flaky or confusing run: record a trace with `context.tracing.start(screenshots=True, snapshots=True)` and `context.tracing.stop(path="trace.zip")`, then open it with `playwright show-trace trace.zip`.
- Visual checks: `python scripts/screenshot_matrix.py page.html --widths 360 768 1280 --schemes light dark`.

## Habits that keep scripts reliable

- Headless Chromium, and a context manager so the browser always closes.
- A fresh browser context per scenario for isolation. Emulate what matters: `viewport`, `color_scheme`, `reduced_motion`, `locale`. Reuse a login with `storage_state`.
- One scenario per script, kept short.

## Reference

- `examples/element_discovery.py`: map the buttons, links and inputs on a page, with an accessibility snapshot.
- `examples/static_html_automation.py`: drive a local HTML file through `file://`.
- `examples/console_logging.py`: capture console, error and network problems.
