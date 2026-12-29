---
# Edition of anthropics/skills/canvas-design maintained by Rohit Badetia. Modified by Rohit Badetia from the original in anthropics/skills (Apache License 2.0). See UPGRADE_NOTES.md.
name: canvas-design
description: Create original posters, art pieces and other static visual designs as .png or .pdf, guided by a written design philosophy. Use when the user asks for a poster, cover, print, artwork, event or album graphic, identity piece or any single-page designed visual, including requests that give only a subject and a mood. Produces a short design-philosophy .md plus the finished canvas, and checks the render for margins, collisions and palette discipline.
license: Complete terms in LICENSE.txt
metadata:
  version: "1.0.0"
  author: "Rohit Badetia"
  original_author: "Anthropic"
  based_on: "anthropics/skills/canvas-design (Apache-2.0)"
  tags: "poster, art, print, png, pdf"
  triggers: "design a poster; make a flyer or cover art; event graphic; print artwork as PNG or PDF; concert flyer; fair poster"
---

# Canvas Design

Two steps, two deliverables: a design philosophy (`.md`) and the piece itself (`.pdf` or `.png`, one page unless more are requested). The philosophy fixes a visual language before you draw, so the piece is one idea carried out with conviction instead of a pile of pleasant effects. The piece is mostly image and form, with text as a small, deliberate part of it.

## 1. Read the request for its subject and its job

Work out what the piece is for, who will see it, where (a wall, a screen, a feed) and at what size, and choose the canvas from that. The subject supplies the quiet thread of the piece: a reference someone who knows the subject will feel, while everyone else just sees a strong composition. Think of a jazz musician quoting another song. If the user supplies constraints such as brand colours, a logo or a client's style, those come first and the philosophy works inside them.

## 2. Write the design philosophy

Name the movement in one or two words, then write four to six short paragraphs covering space and form, colour and material, scale and rhythm, composition and balance, and hierarchy. Say each thing once, and say it concretely: what the marks look like, what the palette is made of, how large the largest element is against the smallest. Keep the philosophy about visual language rather than about the subject, so it could serve another brief. The subject enters in step 3 as the quiet thread. Save it as a `.md` file.

Choose a **register** on purpose. `references/registers.md` describes eight (specimen plate, typographic gesture, photographic quiet, pattern and textile, diagrammatic or cartographic, cut-paper collage, Swiss grid, ink and gesture) with the briefs each suits and the usual failure of each. The specimen plate, with its dense systematic marks and clinical labels, is the register this skill used to default to, and it is now the one most often seen from it. Reach for it only when the subject is an invisible system worth documenting. If you have already made a piece in this conversation, change at least two things next time: the register, the palette family, or the composition axis.

Craft shows in decisions, not in claims: a palette small enough to look chosen, one margin kept everywhere, a clear scale of type sizes, alignments that hold. Don't write "meticulously crafted" into the philosophy. Write the decisions.

## 3. Build the canvas

- **Composition.** About ninety percent image and form, ten percent text. Context sets the volume: a punk venue poster can shout, a ceramics studio mark whispers. Thin weights are one option, not a rule.
- **Type.** Choose from `canvas-fonts/` (relative to this skill; the fonts are open-licensed). Use two faces at most. If a face is not there, check whether the environment can fetch it; otherwise take the nearest one in the folder. When the piece is abstract, treat type as form (scaled, rotated, cropped into the structure) rather than as a caption.
- **Palette.** Three to six colours that carry weight, each named for what it comes from.
- **Drawing stack.** Any: Pillow, reportlab, pycairo, matplotlib, SVG, or HTML to PDF through a headless browser. Keep PDFs vector. For PNG, render at twice the target size or more.
- **Keep a ledger.** Record every element's bounding box as you place it. `scripts/layout_ledger.py` flags anything that falls off the page, intrudes on the margin or collides with another element, and its `text_box()` measures text with the real font. Mark intentional overlaps and bleeds with a layer, so the exceptions are on record.

## 4. Check the render

Run `python scripts/check_render.py piece.png --margin 48` (PDFs are rasterised first; needs `pdftoppm`). It reports ink reaching into the margin, how many colours carry weight, and how full or empty the page is. Fix what it finds, or pass `--bleed` where touching the edge is the intent. Then look at the piece with your own eyes: squint until the words blur. One dominant shape and a clear reading order should remain.

## 5. Refine by subtraction

Make one refinement pass. Remove, align, resize and re-space instead of adding. When the urge is to add a new element, ask what the existing composition already offers that could be pushed further. Stop when the piece holds together at a glance and rewards a closer look.

## More than one page

Keep the philosophy, vary the pages, and let them read as a sequence with a quiet story: twists and echoes of the first page, as in a book. Deliver one PDF or numbered PNGs.

## Originality

Make original work. Draw on movements, principles and materials, and don't imitate a living artist's distinctive style or reproduce an existing work.
