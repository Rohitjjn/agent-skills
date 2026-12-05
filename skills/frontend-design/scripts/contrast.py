#!/usr/bin/env python3
"""WCAG 2.x contrast checker, with a helper that finds the nearest passing colour.

Standard library only. Examples:

    python contrast.py "#141413" "#faf9f5"             # ratio + AA/AAA verdicts
    python contrast.py "#d97757" "#faf9f5" --suggest   # nearest text-safe variant of the first colour
    python contrast.py "#d97757" "#faf9f5" --min 3     # exit 1 unless the ratio is at least 3 (large text, UI parts)

Exit code is 0 when the ratio meets --min (default 4.5, WCAG AA for body text), otherwise 1.
"""
from __future__ import annotations

import argparse
import colorsys
import json
import re
import sys

HEX_RE = re.compile(r"^#?([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    m = HEX_RE.match(value.strip())
    if not m:
        raise ValueError(f"not a hex colour: {value!r}")
    h = m.group(1)
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return "#{:02x}{:02x}{:02x}".format(*[max(0, min(255, round(c))) for c in rgb])


def _channel(c: int) -> float:
    s = c / 255
    return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4


def luminance(rgb: tuple[int, int, int]) -> float:
    r, g, b = (_channel(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(fg: str, bg: str) -> float:
    a, b = luminance(hex_to_rgb(fg)), luminance(hex_to_rgb(bg))
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)


def verdicts(r: float) -> dict:
    return {
        "ratio": round(r, 2),
        "AA_body_text": r >= 4.5,
        "AA_large_text_and_ui": r >= 3.0,
        "AAA_body_text": r >= 7.0,
    }


def nearest_passing(fg: str, bg: str, target: float = 4.5) -> str | None:
    """Keep the hue and saturation of fg; walk its lightness away from bg until the ratio passes."""
    if ratio(fg, bg) >= target:
        return rgb_to_hex(hex_to_rgb(fg))
    r, g, b = (c / 255 for c in hex_to_rgb(fg))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    darker = luminance(hex_to_rgb(bg)) > 0.18  # on a light background, darken the foreground
    step = -0.005 if darker else 0.005
    while 0.0 <= l <= 1.0:
        l += step
        cand = rgb_to_hex(tuple(c * 255 for c in colorsys.hls_to_rgb(h, min(max(l, 0), 1), s)))
        if ratio(cand, bg) >= target:
            return cand
        if l <= 0.0 or l >= 1.0:
            break
    return None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("foreground")
    ap.add_argument("background")
    ap.add_argument("--min", type=float, default=4.5, help="minimum ratio to pass (default 4.5)")
    ap.add_argument("--suggest", action="store_true", help="print the nearest foreground that meets --min")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args(argv)
    try:
        r = ratio(args.foreground, args.background)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    result = verdicts(r)
    if args.suggest:
        result["suggestion"] = nearest_passing(args.foreground, args.background, args.min)
    if args.json:
        print(json.dumps(result))
    else:
        print(f"{args.foreground} on {args.background}: {result['ratio']}:1  "
              f"AA body {'pass' if result['AA_body_text'] else 'FAIL'}, "
              f"AA large/UI {'pass' if result['AA_large_text_and_ui'] else 'FAIL'}, "
              f"AAA body {'pass' if result['AAA_body_text'] else 'FAIL'}")
        if args.suggest:
            print(f"nearest foreground at >= {args.min}:1 -> {result['suggestion']}")
    return 0 if r >= args.min else 1


if __name__ == "__main__":
    sys.exit(main())
