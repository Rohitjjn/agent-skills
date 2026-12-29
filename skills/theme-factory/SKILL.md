---
# Edition of anthropics/skills/theme-factory maintained by Rohit Badetia. Modified by Rohit Badetia from the original in anthropics/skills (Apache License 2.0). See UPGRADE_NOTES.md.
name: theme-factory
description: Build and apply a visual identity (palette, typefaces, shape and motion rules) for slides, documents, reports and HTML pages. Use whenever someone asks to theme, style, brand or restyle an artifact, wants "a colour scheme" or "a look", or has an artifact that needs one consistent identity and no brand to follow. Designs a bespoke theme from the brief by default and validates it for contrast and generic-default tells; ten ready-made presets remain for people who want to pick from a menu.
license: Complete terms in LICENSE.txt
metadata:
  version: "1.0.0"
  author: "Rohit Badetia"
  original_author: "Anthropic"
  based_on: "anthropics/skills/theme-factory (Apache-2.0)"
  tags: "theme, palette, typography, styling"
  triggers: "theme this slide deck or report; pick a colour palette and fonts; apply a visual theme"
---

# Theme Factory

A theme is a set of decisions about identity: what this subject looks like and how it feels to use. The swatch card is only the visible part. This skill makes those decisions for the brief in front of you, checks the arithmetic (contrast, gamut, closeness to common defaults), and gives the artifact one set of tokens to draw from so it can't drift.

## Pick the route

- **A brand is supplied** (guide, logo, hex codes, a site to match): use it faithfully. Put its colours and fonts in the spec, run the checks, and report any pair that fails contrast instead of quietly changing the brand.
- **The brief has a subject but no look** (the usual case): design a bespoke theme, below.
- **The user wants to browse or pick** ("show me options", "use one of your themes"): show `theme-showcase.pdf` unmodified, let them choose, then read `themes/<slug>.md`. Offer to adapt it.
- **A throwaway artifact and no detail**: choose the preset whose mood fits, and say which and why in one line.

## Design a bespoke theme

1. Name the subject, the audience, and where the artifact will be seen: projected in a bright room, printed in greyscale, read outdoors on a phone. The viewing condition settles more of the palette than a mood word does.
2. Collect three concrete things from the subject's world: materials, tools, documents, places (a tide table, a seed packet, a ship's manifest). Palette, type and shape come from these. "Modern" and "trustworthy" are not sources.
3. Write the spec. `python scripts/make_theme.py --example` prints a complete one. It holds the six colour roles (`bg`, `surface`, `text`, `muted`, `accent`, `accent_text`, plus extras named for their job such as `flag`), a display and a body font each with a fallback stack and a source, radius steps, a type-scale ratio, a motion stance and a `best_for` line. Name colours after the thing they come from ("kelp", "brine"): a name forces a reason.
4. Validate and emit: `python scripts/make_theme.py spec.json --out theme/`. Errors (text under 4.5:1, missing fonts) must be fixed; the message includes the nearest passing colour. Each warning is a default being offered to you: change it, or keep it and be ready to say in one line why this subject wants it.
5. Apply the tokens (below), then look at the result. A slide or page screenshot tells you what the hex values can't. Passing contrast does not make a palette good.
6. Report the theme in two or three lines: its name, the idea behind it, and any font the reader must have installed. Apply it without waiting for approval unless the user asked to review first, and offer one alternative direction.

## Choosing well

- One accent doing one job. A second chromatic colour needs its own job, such as a warning.
- Tint neutrals toward the brand hue. The generated neutral ramp does this; reaching for pure grey or `#111` is the generic move.
- Dark mode is a second design, not an inversion: re-derive surface, text and accent contrast.
- Typefaces come from the subject's world, one family or two clearly different ones. A font only counts if it loads where the artifact is opened. HTML can use a web font with a fallback stack. In `.pptx` and `.docx` a font missing on the reader's machine is silently replaced, so use faces the audience has or tell them what to install.
- Floors: 4.5:1 for body text, 3:1 for large text and interface parts, and never colour alone for meaning. `python scripts/contrast.py "#fg" "#bg" --suggest` checks a pair and proposes the nearest passing colour.
- The defaults the checker warns about (cream with terracotta, near-black with one acid accent, purple on white, tinted black, the usual overused typefaces) will shift over time. The lasting test is whether you would produce this palette for any similar brief.

## Apply the tokens

- **HTML/CSS**: paste `tokens.css`, then use `var(--color-*)`, `var(--font-*)`, `var(--radius-*)`. No colour literals in components.
- **PowerPoint**: `pptx-theme.json` has hex values without `#` and the font names. Set them on the slide master or theme rather than per shape so later edits stay consistent (see the pptx skill).
- **Word**: map text, accent and fonts onto the Normal and Heading styles; band tables with `surface`.
- **Anything else**: define each value once and reference it everywhere.

## Presets

Ten presets live in `themes/`: Ocean Depths, Sunset Boulevard, Forest Canopy, Modern Minimalist, Golden Hour, Arctic Frost, Desert Rose, Tech Innovation, Botanical Garden, Midnight Galaxy. `themes/themes.json` indexes them by role (bg, text, accent, accent_text) with measured contrast and notes where a preset's own colours fall short of AA, for example fills that can only carry large labels. Their fonts (DejaVu, FreeSans) are the ones present on a bare Linux machine: they render everywhere and look like it. For polished work, pair a preset palette with a real typeface. The checker warns when a new palette sits within a hair of a preset.
