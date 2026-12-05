#!/usr/bin/env python3
"""Check a canvas layout for the faults you can measure: falling off the page, intruding on
the margin, and colliding elements. Keep a ledger of every element as you place it.

Library use (Pillow is needed only for text_box):

    from layout_ledger import Ledger, text_box
    led = Ledger(1080, 1350, margin=64)
    led.add("title", *text_box("canvas-fonts/BigShoulders-Bold.ttf", 180, "TIDE", 64, 64))
    led.add("rule", 64, 300, 952, 4)
    led.add("ground", 0, 0, 1080, 1350, layer="background")      # background layers may overlap anything
    problems = led.check()                                        # [] when clean

Command line, on a ledger saved as JSON:

    python layout_ledger.py ledger.json
    {"width": 1080, "height": 1350, "margin": 64,
     "elements": [{"name": "title", "x": 64, "y": 64, "w": 300, "h": 180},
                  {"name": "photo", "x": 0, "y": 0, "w": 1080, "h": 600, "layer": "bleed"},
                  {"name": "label", "x": 80, "y": 90, "w": 120, "h": 20, "allow_overlap": ["photo"]}]}

Layers: "content" (default) must sit inside the margin and may not overlap other content;
"bleed" may touch or cross the page edge; "background" may overlap anything.
Exit code is 1 when a problem is found. Units are whatever you draw in (px or pt).
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field


@dataclass
class Element:
    name: str
    x: float
    y: float
    w: float
    h: float
    layer: str = "content"
    allow_overlap: set = field(default_factory=set)

    @property
    def x2(self):
        return self.x + self.w

    @property
    def y2(self):
        return self.y + self.h


class Ledger:
    def __init__(self, width: float, height: float, margin: float = 0):
        self.width, self.height, self.margin = width, height, margin
        self.elements: list[Element] = []

    def add(self, name: str, x: float, y: float, w: float, h: float, layer: str = "content", allow_overlap=()):
        if layer not in {"content", "bleed", "background"}:
            raise ValueError(f"unknown layer {layer!r}")
        self.elements.append(Element(name, x, y, w, h, layer, set(allow_overlap)))

    def check(self, min_gap: float = 0.0) -> list[str]:
        out = []
        m = self.margin
        for e in self.elements:
            if e.layer == "content":
                if e.x < 0 or e.y < 0 or e.x2 > self.width or e.y2 > self.height:
                    out.append(f"{e.name}: falls off the page ({e.x:g},{e.y:g})-({e.x2:g},{e.y2:g}) on a {self.width:g}x{self.height:g} canvas")
                elif e.x < m or e.y < m or e.x2 > self.width - m or e.y2 > self.height - m:
                    out.append(f"{e.name}: inside the {m:g} margin ({e.x:g},{e.y:g})-({e.x2:g},{e.y2:g})")
        content = [e for e in self.elements if e.layer == "content"]
        for i, a in enumerate(content):
            for b in content[i + 1:]:
                if b.name in a.allow_overlap or a.name in b.allow_overlap:
                    continue
                ox = min(a.x2, b.x2) - max(a.x, b.x)
                oy = min(a.y2, b.y2) - max(a.y, b.y)
                if ox > 0 and oy > 0:
                    out.append(f"{a.name} overlaps {b.name} by {ox:g}x{oy:g}")
                elif min_gap and ox > -min_gap and oy > -min_gap and (ox > 0 or oy > 0 or (ox > -min_gap and oy > -min_gap)):
                    gap = max(-ox, -oy)
                    if 0 <= gap < min_gap:
                        out.append(f"{a.name} and {b.name} are {gap:g} apart (wanted at least {min_gap:g})")
        return out


def text_box(font_path: str, size: float, text: str, x: float, y: float, line_spacing: float = 1.2):
    """Measure text with the real font. Returns (x, y, w, h) with (x, y) as the top-left of the ink."""
    from PIL import ImageFont  # local import: the rest of the module is stdlib only

    font = ImageFont.truetype(font_path, size)
    lines = text.split("\n")
    boxes = [font.getbbox(line) for line in lines]
    width = max((b[2] - b[0] for b in boxes), default=0)
    top = boxes[0][1]
    bottom = boxes[-1][3] + (len(lines) - 1) * size * line_spacing
    return x + boxes[0][0], y + top, width, bottom - top


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ledger", help="ledger JSON file")
    ap.add_argument("--min-gap", type=float, default=0.0, help="also flag neighbours closer than this")
    args = ap.parse_args(argv)
    try:
        data = json.load(open(args.ledger, encoding="utf-8"))
        led = Ledger(data["width"], data["height"], data.get("margin", 0))
        for e in data["elements"]:
            led.add(e["name"], e["x"], e["y"], e["w"], e["h"], e.get("layer", "content"), e.get("allow_overlap", ()))
    except (OSError, KeyError, ValueError) as exc:
        print(f"error: bad ledger: {exc}", file=sys.stderr)
        return 2
    problems = led.check(args.min_gap)
    for p in problems:
        print("PROBLEM", p)
    print(f"{len(led.elements)} element(s), {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
