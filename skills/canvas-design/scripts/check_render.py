#!/usr/bin/env python3
"""Inspect a rendered piece (PNG, JPG or one page of a PDF) for faults you can measure.

    python check_render.py poster.png                 # margin = 2% of the shorter side
    python check_render.py poster.pdf --margin 48     # PDFs are rasterised with pdftoppm first
    python check_render.py poster.png --bleed         # edges may carry ink on purpose
    python check_render.py poster.png --max-colors 5 --json

Reports: ink touching the margin on any edge (usually an element that slipped off the page),
how many colours carry real weight (a limited palette reads as intentional), and ink coverage
(nearly empty or nearly full). Exit code 1 when a fault is found. Needs Pillow and numpy.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image


def load(path: Path) -> Image.Image:
    if path.suffix.lower() == ".pdf":
        with tempfile.TemporaryDirectory() as tmp:
            stem = Path(tmp) / "page"
            subprocess.run(["pdftoppm", "-r", "100", "-png", "-f", "1", "-l", "1", str(path), str(stem)], check=True, capture_output=True)
            png = next(Path(tmp).glob("page*.png"))
            return Image.open(png).convert("RGB").copy()
    return Image.open(path).convert("RGB")


def analyse(img: Image.Image, margin: int, bleed: bool, max_colors: int) -> dict:
    arr = np.asarray(img).astype(int)
    h, w, _ = arr.shape
    q = (arr // 8) * 8 + 4
    flat = q.reshape(-1, 3)
    colors, counts = np.unique(flat, axis=0, return_counts=True)
    bg = colors[counts.argmax()]
    dist = np.sqrt(((arr - bg) ** 2).sum(axis=2))
    ink = dist > 40
    faults, edges = [], {}
    strips = {"top": ink[:margin, :], "bottom": ink[h - margin:, :], "left": ink[:, :margin], "right": ink[:, w - margin:]}
    for name, s in strips.items():
        share = float(s.mean()) if s.size else 0.0
        edges[name] = round(share * 100, 2)
        if share > 0.001 and not bleed:
            faults.append(f"ink reaches into the {margin}px {name} margin ({share * 100:.2f}% of it); move or shrink what touches the edge, or pass --bleed if it is a deliberate bleed")
    pal = Image.fromarray(arr.astype("uint8")).quantize(colors=24, method=Image.Quantize.MEDIANCUT)
    palette = pal.getpalette()[:72]
    hist = pal.histogram()[:24]
    total = sum(hist)
    merged: list[list] = []
    for i, n in sorted(enumerate(hist), key=lambda t: -t[1]):
        rgb = np.array(palette[i * 3:i * 3 + 3])
        if n == 0 or rgb.size < 3:
            continue
        for m in merged:
            if np.linalg.norm(np.array(m[0]) - rgb) < 40:
                m[1] += n
                break
        else:
            merged.append([rgb.tolist(), n])
    heavy = [("#%02x%02x%02x" % tuple(int(c) for c in rgb), round(n / total * 100, 1)) for rgb, n in merged if n / total >= 0.01]
    if len(heavy) > max_colors:
        faults.append(f"{len(heavy)} colours carry weight (limit {max_colors}): trim the palette so it reads as chosen")
    coverage = float(ink.mean())
    if coverage < 0.03:
        faults.append(f"ink covers only {coverage * 100:.1f}% of the page: nearly empty")
    if coverage > 0.85:
        faults.append(f"ink covers {coverage * 100:.1f}% of the page: no breathing room")
    return {"size": [w, h], "background": "#%02x%02x%02x" % tuple(int(c) for c in bg), "edge_ink_percent": edges,
            "weighted_colors": heavy, "ink_coverage_percent": round(coverage * 100, 1), "faults": faults}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path")
    ap.add_argument("--margin", type=int, help="margin in pixels (default 2%% of the shorter side)")
    ap.add_argument("--bleed", action="store_true", help="ink may touch the edges")
    ap.add_argument("--max-colors", type=int, default=8)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    p = Path(args.path)
    if not p.is_file():
        print(f"error: {p} not found", file=sys.stderr)
        return 2
    try:
        img = load(p)
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"error: cannot read {p}: {exc}", file=sys.stderr)
        return 2
    margin = args.margin or max(2, round(min(img.size) * 0.02))
    rep = analyse(img, margin, args.bleed, args.max_colors)
    if args.json:
        print(json.dumps(rep, indent=2))
    else:
        print(f"{rep['size'][0]}x{rep['size'][1]}  background {rep['background']}  ink {rep['ink_coverage_percent']}%")
        print("colours:", ", ".join(f"{c} {s}%" for c, s in rep["weighted_colors"]))
        for f in rep["faults"]:
            print("FAULT", f)
        if not rep["faults"]:
            print("nothing measurable is wrong; now judge it by eye")
    return 1 if rep["faults"] else 0


if __name__ == "__main__":
    sys.exit(main())
