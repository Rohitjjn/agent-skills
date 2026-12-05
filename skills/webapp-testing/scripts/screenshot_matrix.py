#!/usr/bin/env python3
"""Capture a page across widths and colour schemes, and report what a person would notice.

    python screenshot_matrix.py http://localhost:5173
    python screenshot_matrix.py index.html --out shots --widths 360 768 1280 --schemes light dark
    python screenshot_matrix.py page.html --reduced-motion --full-page --wait-for "#app"
    python screenshot_matrix.py page.html --ignore "fonts\\.(googleapis|gstatic)\\.com"   # offline sandbox

For every width and colour scheme it saves a PNG and reports: console errors, uncaught exceptions, failed or
4xx/5xx requests, horizontal overflow (with the elements causing it) and images without alt text. Exit code is 1
when any capture has a fault. Needs Playwright with Chromium. Use the PNGs for design review: look at each one.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # pragma: no cover
    sys.exit("Playwright is required: pip install playwright && playwright install chromium")

OVERFLOW_JS = """() => {
  const w = window.innerWidth, out = [];
  for (const el of document.querySelectorAll('body *')) {
    const r = el.getBoundingClientRect();
    if (r.width > 0 && r.right > w + 1) {
      const id = el.id ? '#' + el.id : '', cls = el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\\s+/)[0] : '';
      out.push(el.tagName.toLowerCase() + id + cls + ' (right edge ' + Math.round(r.right) + 'px)');
      if (out.length >= 5) break;
    }
  }
  return {scrollWidth: document.documentElement.scrollWidth, innerWidth: w, offenders: out,
          imgsWithoutAlt: document.querySelectorAll('img:not([alt])').length};
}"""


def target_url(t: str) -> str:
    if re.match(r"^[a-z]+://", t):
        return t
    p = Path(t)
    if not p.exists():
        sys.exit(f"error: {t} is neither a URL nor an existing file")
    return p.resolve().as_uri()


def run(args) -> list[dict]:
    url = target_url(args.target)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = re.sub(r"[^A-Za-z0-9]+", "-", Path(args.target).stem or "page").strip("-") or "page"
    ignore = re.compile(args.ignore) if args.ignore else None
    results = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in args.widths:
            for scheme in args.schemes:
                ctx = browser.new_context(viewport={"width": width, "height": args.height}, color_scheme=scheme,
                                          reduced_motion="reduce" if args.reduced_motion else "no-preference")
                page = ctx.new_page()
                problems: list[str] = []
                page.on("console", lambda m, p=problems: p.append(f"console error: {m.text}") if m.type == "error" else None)
                page.on("pageerror", lambda e, p=problems: p.append(f"uncaught: {e}"))
                page.on("requestfailed", lambda r, p=problems: None if ignore and ignore.search(r.url) else p.append(f"request failed: {r.url}"))
                page.on("response", lambda r, p=problems: p.append(f"HTTP {r.status}: {r.url}") if r.status >= 400 and not (ignore and ignore.search(r.url)) else None)
                page.goto(url, wait_until="load")
                if args.wait_for:
                    page.wait_for_selector(args.wait_for, timeout=10000)
                info = page.evaluate(OVERFLOW_JS)
                if info["scrollWidth"] > info["innerWidth"] + 1:
                    problems.append(f"horizontal scroll at {width}px (content {info['scrollWidth']}px wide): " + "; ".join(info["offenders"]))
                if info["imgsWithoutAlt"]:
                    problems.append(f"{info['imgsWithoutAlt']} image(s) without alt text")
                shot = out_dir / f"{stem}-{width}-{scheme}.png"
                page.screenshot(path=str(shot), full_page=args.full_page)
                ctx.close()
                results.append({"width": width, "scheme": scheme, "screenshot": str(shot), "problems": problems})
        browser.close()
    return results


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", help="URL or local HTML file")
    ap.add_argument("--out", default="screenshots")
    ap.add_argument("--widths", type=int, nargs="+", default=[360, 768, 1280])
    ap.add_argument("--schemes", nargs="+", default=["light"], choices=["light", "dark"])
    ap.add_argument("--height", type=int, default=900)
    ap.add_argument("--full-page", action="store_true")
    ap.add_argument("--reduced-motion", action="store_true")
    ap.add_argument("--wait-for", help="CSS selector to wait for before capturing")
    ap.add_argument("--ignore", help="regex of request URLs to ignore (fonts or CDNs blocked in a sandbox)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    results = run(args)
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            status = "ok  " if not r["problems"] else "FAIL"
            print(f"{status} {r['width']:>4}px {r['scheme']:<5} {r['screenshot']}")
            for p in r["problems"]:
                print(f"       {p}")
    return 1 if any(r["problems"] for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
