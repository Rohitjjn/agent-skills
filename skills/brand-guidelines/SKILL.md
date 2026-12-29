---
# Edition of anthropics/skills/brand-guidelines maintained by Rohit Badetia. Modified by Rohit Badetia from the original in anthropics/skills (Apache License 2.0). See UPGRADE_NOTES.md.
name: brand-guidelines
description: Applies Anthropic's official brand colours and typography (Poppins headings, Lora body, the warm light and dark palette with orange, blue and green accents) to artifacts. Use when the user asks for Anthropic or Claude branding, an on-brand or Anthropic-style look for slides, documents, pages or graphics, or wants Anthropic's colours, fonts or visual standards. Not a general-purpose theme, because other clients and projects need their own identity (see theme-factory).
license: Complete terms in LICENSE.txt
metadata:
  version: "1.0.0"
  author: "Rohit Badetia"
  original_author: "Anthropic"
  based_on: "anthropics/skills/brand-guidelines (Apache-2.0)"
  tags: "anthropic, brand, colors, typography"
  triggers: "apply Anthropic brand; Claude brand colours and fonts; Anthropic style guide"
---

# Anthropic Brand Styling

Use this when the artifact is Anthropic's or the user asks for Anthropic's look. For anyone else's work, don't borrow it. A warm cream background, serif body text and a terracotta accent is also the most common look in generated design right now, so on a third party's brief it reads as a default rather than an identity. Build theirs with `theme-factory` or `frontend-design`.

## Palette

| Role | Hex | Use |
|---|---|---|
| Dark | `#141413` | Primary text; dark backgrounds |
| Light | `#faf9f5` | Light backgrounds; text on dark |
| Mid Gray | `#b0aea5` | Secondary elements, rules |
| Light Gray | `#e8e6dc` | Subtle backgrounds, bands |
| Orange | `#d97757` | Primary accent |
| Blue | `#6a9bcc` | Secondary accent |
| Green | `#788c5d` | Tertiary accent |

`assets/anthropic-brand.css` and `assets/anthropic-brand.json` carry the same values as tokens.

### Which text colour on which fill

The brand pair, Dark and Light, is the high-contrast one. The accents are not text colours on light backgrounds. Measured with `scripts/contrast.py`:

| Pair | Ratio | Body text (4.5:1)? |
|---|---|---|
| Dark on Light | 17.50:1 | yes |
| Light on Dark | 17.50:1 | yes |
| Dark on Light Gray | 14.73:1 | yes |
| Dark on Mid Gray | 8.29:1 | yes |
| Dark on Orange | 5.90:1 | yes |
| Light on Orange | 2.96:1 | no |
| Orange on Light | 2.96:1 | no |
| Orange on Dark | 5.90:1 | yes |
| Dark on Blue | 6.30:1 | yes |
| Light on Blue | 2.78:1 | no |
| Blue on Dark | 6.30:1 | yes |
| Dark on Green | 5.01:1 | yes |
| Light on Green | 3.49:1 | large text and UI only |
| Green on Light | 3.49:1 | large text and UI only |

So: set text on an orange, blue or green fill in Dark, never Light. Use the accents on a light page for fills, rules, icons and large display type, not for small text or links. Keep each accent's meaning steady within a document (for example orange for the thing to act on).

## Typography

- **Headings**: Poppins, fall back to Arial. Use for titles and any text of 24pt and above.
- **Body**: Lora, fall back to Georgia.

Fonts only help if the reader has them. HTML can load both from Google Fonts with those fallback stacks (the CSS asset does). A `.pptx` or `.docx` names the font and the reader's machine substitutes a default when it is missing, so for files that travel, either tell the recipient to install Poppins and Lora or use the system pair (`--fonts system` below).

## Apply it

- **PowerPoint**: `python scripts/apply_brand_pptx.py in.pptx out.pptx` sets heading and body faces, and corrects any text colour that fails 4.5:1 against its known background (text whose colour or background is inherited from the theme is left alone, except light text is applied on a known dark background). Options: `--fonts system` for Arial and Georgia, `--recolor-shapes` to cycle orange, blue and green over plain filled shapes (it also affects diagrams, so look at the result), `--set-background light|dark`, `--force-colors`, `--dry-run`. Pictures, charts and table cell fills are never touched. Use the pptx skill for anything it doesn't cover.
- **HTML**: link `assets/anthropic-brand.css` and use the variables.
- **Word and others**: Heading styles in Poppins, Normal in Lora, colours from the palette; accents cycle orange, blue, green.

After applying, look at the result. The script fixes measurable problems; whether the slide is well laid out is still your job.
