#!/usr/bin/env python3
"""Run a generative-art viewer in a headless browser and check the things a person would notice.

    python check_viewer.py viewer.html
    python check_viewer.py viewer.html --p5 node_modules/p5/lib/p5.min.js   # serve p5 locally (no network needed)
    python check_viewer.py viewer.html --seeds 7 8 --json

Checks: the page raises no console or page errors; a canvas exists and is not blank; the same seed gives
identical pixels twice, including after a reload; different seeds give different pixels; the seed buttons and
the Download PNG button work. Expects the template's element ids (seed-input, btn-next, btn-download).
Needs Playwright with Chromium. Exit code 1 when a check fails.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # pragma: no cover
    sys.exit("Playwright is required: pip install playwright && playwright install chromium")


def digest(page) -> str:
    data = page.evaluate("document.querySelector('canvas').toDataURL('image/png')")
    return hashlib.sha256(data.encode()).hexdigest()[:16]


def set_seed(page, n: int):
    page.fill("#seed-input", str(n))
    page.dispatch_event("#seed-input", "change")
    page.wait_for_timeout(150)


def run(args) -> dict:
    results, errors = [], []
    html = Path(args.html).resolve()

    def check(name, ok, detail=""):
        results.append({"check": name, "ok": bool(ok), "detail": detail})

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 900}, accept_downloads=True)
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        if args.p5:
            p5 = Path(args.p5).resolve()
            page.route("**/p5*.js", lambda route: route.fulfill(path=str(p5), content_type="application/javascript"))
            page.route("**/p5.js/**", lambda route: route.fulfill(path=str(p5), content_type="application/javascript"))
        page.goto(html.as_uri())
        page.wait_for_selector("canvas", timeout=10000)
        page.wait_for_timeout(300)
        check("no console or page errors", not errors, "; ".join(errors[:3]))
        size = page.evaluate("[document.querySelector('canvas').width, document.querySelector('canvas').height]")
        check("canvas exists", size[0] > 0 and size[1] > 0, f"{size[0]}x{size[1]}")
        a, b = args.seeds[:2]
        set_seed(page, a)
        h_a1 = digest(page)
        blank = page.evaluate("""() => { const c = document.querySelector('canvas'); const d = c.getContext('2d').getImageData(0,0,c.width,c.height).data;
            const first = [d[0],d[1],d[2]]; for (let i = 0; i < d.length; i += 4*97) { if (d[i]!==first[0]||d[i+1]!==first[1]||d[i+2]!==first[2]) return false; } return true; }""")
        check("canvas is not blank", not blank)
        set_seed(page, b)
        h_b = digest(page)
        check("different seeds differ", h_a1 != h_b, f"{a}:{h_a1} vs {b}:{h_b}")
        set_seed(page, a)
        check("same seed repeats in the same page", digest(page) == h_a1)
        page.reload()
        page.wait_for_selector("canvas")
        page.wait_for_timeout(300)
        set_seed(page, a)
        check("same seed repeats after reload", digest(page) == h_a1)
        page.click("#btn-next")
        page.wait_for_timeout(150)
        seed_now = page.input_value("#seed-input")
        check("Next steps the seed", seed_now == str(a + 1), f"seed is {seed_now}")
        with page.expect_download(timeout=5000) as dl:
            page.click("#btn-download")
        name = dl.value.suggested_filename
        check("Download PNG works", name.endswith(".png"), name)
        browser.close()
    return {"html": str(html), "ok": all(r["ok"] for r in results), "checks": results}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html")
    ap.add_argument("--p5", help="local p5.min.js to serve instead of the CDN copy")
    ap.add_argument("--seeds", type=int, nargs=2, default=[11, 12], metavar=("A", "B"))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    report = run(args)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for r in report["checks"]:
            print(("PASS " if r["ok"] else "FAIL ") + r["check"] + (f"  [{r['detail']}]" if r["detail"] else ""))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
