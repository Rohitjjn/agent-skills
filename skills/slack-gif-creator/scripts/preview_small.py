#!/usr/bin/env python3
"""Write a contact sheet that shows a GIF at the sizes an emoji is really seen at.

    python preview_small.py out.gif sheet.png

First, middle and last frames at 128, 64, 32 and 24 px, on a light and a dark background, enlarged
2x with nearest-neighbour so you can judge pixels. Needs Pillow only.
"""
from __future__ import annotations

import argparse
import sys

from PIL import Image, ImageSequence

SIZES = (128, 64, 32, 24)
BACKGROUNDS = {"light": (255, 255, 255), "dark": (26, 29, 33)}


def contact_sheet(gif_path: str) -> Image.Image:
    with Image.open(gif_path) as img:
        frames = [f.convert("RGBA").copy() for f in ImageSequence.Iterator(img)]
    picks = [frames[0], frames[len(frames) // 2], frames[-1]]
    pad, scale = 8, 2
    width = pad + sum(s * scale + pad for s in SIZES)
    row_h = [max(SIZES) * scale + pad] * 2
    sheet = Image.new("RGB", (width * len(picks), sum(row_h) + pad), (128, 128, 128))
    for col, frame in enumerate(picks):
        for row, (_, bg) in enumerate(BACKGROUNDS.items()):
            x = col * width + pad
            y = pad + sum(row_h[:row])
            panel = Image.new("RGB", (width - pad, row_h[row] - pad), bg)
            sheet.paste(panel, (col * width + pad // 2, y - pad // 2))
            for s in SIZES:
                small = frame.resize((s, s), Image.Resampling.LANCZOS)
                big = small.resize((s * scale, s * scale), Image.Resampling.NEAREST)
                layer = Image.new("RGBA", big.size, bg + (255,))
                layer.alpha_composite(big)
                sheet.paste(layer.convert("RGB"), (x, y))
                x += s * scale + pad
    return sheet


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gif")
    ap.add_argument("out", help="PNG to write")
    args = ap.parse_args(argv)
    try:
        sheet = contact_sheet(args.gif)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    sheet.save(args.out)
    print(f"wrote {args.out} ({sheet.size[0]}x{sheet.size[1]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
