#!/usr/bin/env python3
"""Replace shadcn/ui's default grey tokens in src/index.css with this artifact's own identity.

The scaffold ships shadcn's neutral theme, which is the look every generated artifact shares.
Run this right after init-artifact.sh, before building components, so everything you build
inherits a palette, fonts and radius chosen for the subject.

    python scripts/apply_theme.py theme.json                   # edits ./src/index.css
    python scripts/apply_theme.py theme.json --css app/index.css
    python scripts/apply_theme.py theme.json --dark dark.json  # a second theme for the .dark block

theme.json is the file theme-factory's make_theme.py writes, or any JSON with
  "roles":  {"bg", "surface", "text", "muted", "accent", "accent_text", optional "flag"}
  "fonts":  {"display": {"family", "fallback"}, "body": {...}}        (optional)
  "shape":  {"radius": {"md": "4px"}}                                  (optional)
Safe to run twice. Standard library only.
"""
from __future__ import annotations

import argparse
import colorsys
import json
import re
import sys
from pathlib import Path

REQUIRED = ("bg", "surface", "text", "muted", "accent", "accent_text")
MARK_START, MARK_END = "/* identity-fonts:start */", "/* identity-fonts:end */"


def rgb(hex_: str) -> tuple[int, int, int]:
    h = hex_.lstrip("#")
    h = "".join(c * 2 for c in h) if len(h) == 3 else h
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def hsl(hex_: str) -> str:
    h, l, s = colorsys.rgb_to_hls(*(c / 255 for c in rgb(hex_)))
    return f"{h * 360:.0f} {s * 100:.1f}% {l * 100:.1f}%"


def mix(a: str, b: str, t: float) -> str:
    ra, rb = rgb(a), rgb(b)
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(ra, rb))


def luminance(hex_: str) -> float:
    def ch(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in rgb(hex_))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def on(bg: str, light: str, dark: str) -> str:
    def cr(a, b):
        hi, lo = max(luminance(a), luminance(b)), min(luminance(a), luminance(b))
        return (hi + 0.05) / (lo + 0.05)
    return light if cr(light, bg) >= cr(dark, bg) else dark


def tokens(theme: dict) -> dict[str, str]:
    r = theme["roles"]
    missing = [k for k in REQUIRED if k not in r]
    if missing:
        raise ValueError(f"roles missing: {', '.join(missing)}")
    destructive = r.get("flag", "#b3261e")
    t = {
        "background": r["bg"], "foreground": r["text"],
        "card": r["surface"], "card-foreground": r["text"],
        "popover": r["surface"], "popover-foreground": r["text"],
        "primary": r["accent"], "primary-foreground": r["accent_text"],
        "secondary": r["surface"], "secondary-foreground": r["text"],
        "muted": r["surface"], "muted-foreground": r["muted"],
        "accent": r["surface"], "accent-foreground": r["text"],
        "destructive": destructive, "destructive-foreground": on(destructive, r["bg"], r["text"]),
        "border": mix(r["bg"], r["text"], 0.16), "input": mix(r["bg"], r["text"], 0.16),
        "ring": r["accent"],
    }
    return {k: hsl(v) for k, v in t.items()}


def block(name: str, toks: dict[str, str], radius: str | None) -> str:
    lines = [f"  {name} {{"] + [f"    --{k}: {v};" for k, v in toks.items()]
    if radius:
        lines.append(f"    --radius: {radius};")
    lines.append("  }")
    return "\n".join(lines)


def replace_block(css: str, selector: str, new: str) -> str:
    pattern = re.compile(r"[ \t]*" + re.escape(selector) + r"\s*\{[^{}]*\}", re.S)
    if not pattern.search(css):
        raise ValueError(f"no {selector} block found in the stylesheet")
    return pattern.sub(lambda _m: new, css, count=1)


def font_block(theme: dict) -> str:
    f = theme.get("fonts")
    if not f:
        return ""
    d, b = f["display"], f["body"]
    return (f"\n{MARK_START}\n@layer base {{\n"
            f"  :root {{ --font-display: \"{d['family']}\", {d['fallback']}; --font-body: \"{b['family']}\", {b['fallback']}; }}\n"
            f"  body {{ font-family: var(--font-body); }}\n"
            f"  h1, h2, h3, h4 {{ font-family: var(--font-display); }}\n}}\n{MARK_END}\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("theme", help="theme JSON (theme-factory's theme.json)")
    ap.add_argument("--css", default="src/index.css")
    ap.add_argument("--dark", help="theme JSON for the .dark block")
    args = ap.parse_args(argv)
    try:
        theme = json.loads(Path(args.theme).read_text(encoding="utf-8"))
        css_path = Path(args.css)
        css = css_path.read_text(encoding="utf-8")
        radius = theme.get("shape", {}).get("radius", {}).get("md")
        css = replace_block(css, ":root", block(":root", tokens(theme), radius))
        if args.dark:
            css = replace_block(css, ".dark", block(".dark", tokens(json.loads(Path(args.dark).read_text(encoding="utf-8"))), None))
        css = re.sub(re.escape(MARK_START) + r".*?" + re.escape(MARK_END) + r"\n?", "", css, flags=re.S)
        css = css.rstrip("\n") + "\n" + font_block(theme)
        css_path.write_text(css, encoding="utf-8")
    except (OSError, ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"updated {css_path}: shadcn tokens now follow '{theme.get('name', 'theme')}'")
    if not args.dark:
        print("note: the .dark block still holds shadcn's defaults; remove it if the artifact has no dark mode, or pass --dark")
    if theme.get("fonts"):
        fams = [f["family"] for f in theme["fonts"].values()]
        print("next: load the fonts (e.g. a Google Fonts <link> in index.html) for: " + ", ".join(dict.fromkeys(fams)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
