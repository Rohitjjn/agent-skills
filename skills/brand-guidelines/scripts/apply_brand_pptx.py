#!/usr/bin/env python3
"""Apply Anthropic's brand fonts and colours to an existing .pptx.

    python apply_brand_pptx.py in.pptx out.pptx
    python apply_brand_pptx.py in.pptx out.pptx --fonts system          # Arial/Georgia instead of Poppins/Lora
    python apply_brand_pptx.py in.pptx out.pptx --recolor-shapes        # cycle orange, blue, green over plain shapes
    python apply_brand_pptx.py in.pptx out.pptx --set-background light  # solid #faf9f5 on every slide
    python apply_brand_pptx.py in.pptx out.pptx --dry-run               # report only, write nothing

What it does:
  * Headings (title placeholders, or runs at --heading-pt and above) get the heading face; all other text gets the body face.
  * A run's colour is replaced by brand Dark or Light only when its contrast against the known background is under 4.5:1
    (or, with --force-colors, always). Text whose colour or background is inherited from the theme is left alone.
  * With --recolor-shapes, plain filled shapes cycle through the accents. Opt-in because it also touches diagrams.
It never edits pictures, charts or tables' cell fills. Needs python-pptx. Prints a JSON summary.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from contrast import ratio  # noqa: E402

try:
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.dml import MSO_COLOR_TYPE, MSO_FILL
    from pptx.enum.shapes import MSO_SHAPE_TYPE, PP_PLACEHOLDER
    from pptx.util import Pt
except ImportError:  # pragma: no cover
    sys.exit("python-pptx is required: pip install python-pptx")

DARK, LIGHT, MID, PALE = "#141413", "#faf9f5", "#b0aea5", "#e8e6dc"
ACCENTS = ["#d97757", "#6a9bcc", "#788c5d"]
FONTS = {"brand": ("Poppins", "Lora"), "system": ("Arial", "Georgia")}
TITLE_TYPES = {PP_PLACEHOLDER.TITLE, PP_PLACEHOLDER.CENTER_TITLE, PP_PLACEHOLDER.SUBTITLE}


def rgb_hex(rgb: RGBColor) -> str:
    return "#" + str(rgb).lower()


def solid_rgb(fill):
    try:
        if fill.type == MSO_FILL.SOLID and fill.fore_color.type == MSO_COLOR_TYPE.RGB:
            return rgb_hex(fill.fore_color.rgb)
    except (AttributeError, TypeError, ValueError):
        pass
    return None


def walk(shapes):
    for sh in shapes:
        yield sh
        if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from walk(sh.shapes)


def text_frames(shape):
    if shape.has_text_frame:
        yield shape.text_frame
    if getattr(shape, "has_table", False) and shape.has_table:
        for row in shape.table.rows:
            for cell in row.cells:
                yield cell.text_frame


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--fonts", choices=FONTS, default="brand")
    ap.add_argument("--heading-pt", type=float, default=24)
    ap.add_argument("--recolor-shapes", action="store_true")
    ap.add_argument("--force-colors", action="store_true")
    ap.add_argument("--set-background", choices=["light", "dark"])
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    head_font, body_font = FONTS[args.fonts]
    prs = Presentation(args.src)
    area = prs.slide_width * prs.slide_height
    stats = {"slides": len(prs.slides), "heading_runs": 0, "body_runs": 0, "color_fixes": 0, "shapes_recolored": 0, "backgrounds_set": 0}
    accent_i = 0

    for slide in prs.slides:
        if args.set_background:
            slide.background.fill.solid()
            slide.background.fill.fore_color.rgb = RGBColor.from_string((LIGHT if args.set_background == "light" else DARK).lstrip("#").upper())
            stats["backgrounds_set"] += 1
        slide_bg = solid_rgb(slide.background.fill)
        for shape in walk(slide.shapes):
            is_auto = shape.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE
            shape_bg = solid_rgb(shape.fill) if is_auto else None
            if args.recolor_shapes and is_auto and shape_bg and shape.width * shape.height < 0.8 * area:
                accent = ACCENTS[accent_i % 3]
                shape.fill.solid()
                shape.fill.fore_color.rgb = RGBColor.from_string(accent.lstrip("#").upper())
                shape_bg = accent
                accent_i += 1
                stats["shapes_recolored"] += 1
            bg = shape_bg or slide_bg
            is_title = shape.is_placeholder and shape.placeholder_format.type in TITLE_TYPES
            for tf in text_frames(shape):
                for para in tf.paragraphs:
                    for run in para.runs:
                        size = run.font.size or para.font.size
                        heading = is_title or (size is not None and size.pt >= args.heading_pt)
                        run.font.name = head_font if heading else body_font
                        stats["heading_runs" if heading else "body_runs"] += 1
                        if bg is None:
                            continue
                        cur = None
                        if run.font.color is not None and run.font.color.type == MSO_COLOR_TYPE.RGB:
                            cur = rgb_hex(run.font.color.rgb)
                        want = DARK if ratio(DARK, bg) >= ratio(LIGHT, bg) else LIGHT
                        unreadable = cur is not None and ratio(cur, bg) < 4.5
                        inherited_on_dark = cur is None and ratio(LIGHT, bg) > ratio(DARK, bg)
                        if args.force_colors or unreadable or inherited_on_dark:
                            run.font.color.rgb = RGBColor.from_string(want.lstrip("#").upper())
                            stats["color_fixes"] += 1
    if not args.dry_run:
        prs.save(args.dst)
    print(json.dumps(stats))
    return 0


if __name__ == "__main__":
    sys.exit(main())
