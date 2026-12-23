# Aesthetic craft

> **Read when:** making or critiquing the visual layer: hierarchy, composition, spacing, typography, colour, shape, depth, restraint, responsive composition. **Produces:** visual rules and the values that go into design tokens. **Skip when:** the existing design system already decides these and the task only applies it.

## Contents
- [Hierarchy](#hierarchy)
- [Composition](#composition)
- [Spacing and density](#spacing-and-density)
- [Typography](#typography)
- [Colour](#colour)
- [Shape language](#shape-language)
- [Depth, light, material, texture](#depth-light-material-texture)
- [Detail, tension and restraint](#detail-tension-and-restraint)
- [Responsive composition](#responsive-composition)
- [Reference numbers](#reference-numbers)

## Hierarchy

Every screen has three levels at most: what you read first, what you read next, what you read when you need it. Make the differences large enough to survive the squint test: blur your eyes (or blur the screenshot) and check that the order still reads. Create hierarchy with several levers at once, in this rough order of strength: size and scale contrast, weight and tone contrast, position, colour, and space around an element. One focal point per view; if two things compete, one is wrong. Primary actions get the strongest treatment on the screen, secondary actions are visibly quieter, destructive actions are separated.

## Composition

- **Grid.** Choose one that serves the content: a column grid for editorial and marketing, a modular grid for dashboards, a baseline grid when typography is the product. Break it deliberately, with a rule ("hero art bleeds left, text stays on the grid"), never by accident.
- **Alignment.** Fewer alignment lines read as more designed. Align to the text edge, not to the box edge, when they differ.
- **Balance and asymmetry.** Symmetry reads formal and calm; asymmetric balance (a large mass offset by a small, sharp element) reads dynamic. Both need a visible logic.
- **Scale contrast.** A primary element about twice the size of the secondary one, or more, creates confident hierarchy; many elements at similar sizes read as noise.
- **Negative space.** Treat space as a material. Generous space signals calm and value; tight space signals density and efficiency. Match the archetype, and keep related things closer than unrelated things.
- **Proportion.** Reuse a few ratios for frames and media (1:1, 4:5, 3:2, 16:9) so crops feel related, and divide layouts by simple relationships (2:1, 3:2) rather than arbitrary widths.
- **Editorial composition.** Give each page or section one lead; let headline scale, a decisive crop and a wide margin set the pace, and vary spreads on a constant grid so they read as composed, not repeated.
- **Rhythm.** Repetition with a deliberate interruption. A list of identical cards with no break reads as a template.
- **Gestalt in practice.** Proximity groups, similarity classifies, common regions (a shared background) contain, continuity guides the eye, closure lets you simplify shapes, figure and ground must be unambiguous.
- **Optical corrections.** Round shapes need slight overshoot to look the same size as squares (1 to 3 percent); triangles and play icons sit off the geometric centre; icons of equal bounding box can carry unequal weight, so judge by eye; all-caps and small text need extra tracking.

## Spacing and density

Use a base unit (4 or 8 px) and a small scale built on it. Internal padding should not exceed the space between the element and its neighbours, or groups blur together. Density is a decision per product: calm products spend space, tools spend it carefully. Offer density only where the audience splits (an expert table), not as a general feature.

## Typography

Type is the main design material in most interfaces, so choose it for the product, not from habit.

**Choose by role and personality.** Name the voice you need (warm, exact, literary, technical, playful) and the jobs: display, reading text, interface text, numerals, code. A single flexible family can do several jobs; two families need a reason. Avoid using the same default family in every project.

**Pair by contrast with a shared logic.** Pair a serif with a sans, a geometric with a humanist, a display face with a quiet text face. Avoid pairing two faces that are similar but not the same. Limit weights to three or four.

**Scale.** A ratio keeps sizes related: 1.125 to 1.2 for dense interfaces, 1.25 for general products, 1.333 or more for editorial and display-led work. Fluid sizes with `clamp()` should keep a `rem` term, so people's own text size settings still count.

**Measure and leading.**
- Line length of about 45 to 75 characters, around 66 ideal for body text. For Chinese, Japanese and Korean, about 25 to 40 characters.
- Line height 1.4 to 1.6 for Latin body text, 1.05 to 1.3 for large headings, more leading for longer lines. Devanagari and other scripts with stacked marks need 1.5 to 1.8.
- Body text at 16 px or more on the web. On iOS Safari, form inputs under 16 px trigger an auto-zoom.

**Tracking.** Tighten large display text slightly (roughly -0.01 to -0.03 em). Loosen all-caps and very small text (+0.04 to +0.12 em). Do not letter-space lowercase body text. Never letter-space connected scripts such as Arabic, and do not disable the ligatures a script needs.

**Kerning.** Keep `font-kerning: normal`, and check display pairs such as To, AV and LY in large headings and logotypes; adjust by hand where a gap jumps out.

**Details that show craft.** Tabular figures (`font-variant-numeric: tabular-nums`) in tables and money; proper quotes, dashes and ellipses; hanging punctuation where supported; `text-wrap: balance` for headings and `pretty` for paragraphs as progressive enhancement (check support); no synthesised bold or italic (`font-synthesis: none`) because faked styles look wrong in many scripts.

**Variable fonts.** Use them when you want several weights or widths from one file. Use the optical size axis where it exists: display sizes want tighter spacing and finer detail than text sizes. Confirm the axes you rely on.

**Scripts and languages.** Check that the font covers every script and character the product needs, including punctuation, currency symbols and diacritics. Set `lang` on content so hyphenation and shaping work. Pair a Latin face with a script-matched companion at similar visual weight and x-height. Test long words and right-to-left mirroring.

**Loading and fallback.** Subset to the characters needed, serve modern formats, use `font-display: swap` (or `optional` for non-critical faces), and set a metric-compatible fallback (`size-adjust` and the related descriptors) so the layout does not jump. Two families and a few weights are usually enough. Record each font's source and licence in the DNA; do not bundle fonts you lack the right to ship.

## Colour

**Think in roles, not swatches.** A product needs: surfaces (canvas, raised, overlay), text (default, muted, disabled, inverse, on-action), borders (subtle, strong), action (default, hover, pressed, disabled), a focus ring, and status (success, warning, danger, info, each with background, foreground and border). Name them by role so themes can change values without changing code.

**Relationships.** Lightness (value) carries hierarchy more reliably than hue, so check the design in greyscale first. Neighbouring hues read calm; a complementary accent reads emphatic and should be small. Spend high saturation on the few things that must be noticed.

**Build ramps in a perceptual space.** Create tints and shades in OKLCH or OKLab rather than HSL so equal steps look equal. Shift hue slightly along the ramp (warmer lights, cooler darks), let chroma peak in the middle and taper toward white and black, and check the result in sRGB, because out-of-gamut values get clipped. Tint neutrals a touch toward the brand hue so they belong to the palette. The 60-30-10 proportion is a starting heuristic, not a rule.

**Contrast (WCAG 2.x).** Normal text 4.5:1, large text (24 px, or 18.66 px bold) 3:1, interface components and meaningful graphics 3:1; the enhanced level asks for 7:1 and 4.5:1. Check every real pairing, including text on action colours, placeholders, disabled-looking text that still carries information, and every theme. Use `python scripts/contrast_check.py tokens FILE`. APCA, proposed for WCAG 3, is a useful second opinion on perceived contrast but is a draft: it does not replace WCAG 2.x conformance.

**Colour is never the only carrier.** Roughly one man in twelve has some colour-vision deficiency. Pair colour with text, shape, position or pattern: error text and an icon, a selected state with a mark, chart series with direct labels.

**Dark themes are re-derived, not inverted.** Keep surfaces slightly lifted rather than pure black, show elevation with lighter surfaces, lower the chroma of accents, soften body text a little from pure white, and recheck all contrast pairs.

**Data colour.** Categorical charts distinguish about six to eight hues at most; ordered data uses a single-hue lightness ramp; data with a midpoint uses a diverging scheme with a neutral centre. Label directly where possible, add shape or pattern redundancy, and avoid red-green as the only distinction.

**Restraint.** Most products need one or two characteristic hues, a tinted neutral family and the status colours. A palette of ten equally weighted colours reads as undecided. Avoid default purples and blue-to-purple gradients unless they come from the concept.

## Shape language

Decide what the geometry says. Round forms read friendly and continuous, orthogonal forms stable and exact, diagonals dynamic; these are tendencies that vary by culture, not laws. Pick a radius logic and keep it: a short scale (for example small, medium, large, pill) and the concentric rule that an inner radius equals the outer radius minus the padding. Keep stroke weights to one or two, and one icon grid. Mixed corners are fine when they encode hierarchy and not when they are accidents.

## Depth, light, material, texture

- One light direction for the whole product. Shadows are elevation tokens: a layered pair (a soft ambient shadow and a tighter key shadow) at low opacity. Heavy drop shadows and glows read cheap and cost performance.
- Material is a commitment: paper (soft shadows, grain), glass (blur, thin edge, careful contrast), clay (soft highlights), metal (crisp speculars), ink (flat and linear). Mixing materials without a rule looks accidental.
- Blur and backdrop filters are expensive on low-end devices and can hurt legibility; reserve them for a reason.
- Texture is a whisper: low opacity (a few percent), tiled, never under body text without checking contrast.
- Atmosphere (gradients, light leaks, particles) must come from the concept. Random glow is decoration.

## Detail, tension and restraint

Put detail where attention should go and keep the rest quiet. Create visual tension on purpose (scale contrast, an off-axis element against a strong alignment), then resolve it somewhere nearby.

Run a subtraction pass before you finish: remove one accessory from each element; drop borders where space does the work; drop shadows where contrast does the work; merge styles that differ by accident; cut the type sizes in use to five or six and the colours to the role list. Keep each removal that does not hurt clarity. Knowing what to remove is a larger part of craft than knowing what to add.

## Responsive composition

Recompose instead of shrinking. At narrow widths: reflow columns, change the navigation pattern, move the primary action within reach, re-crop imagery (art-directed crops, not scaled ones), and let wide content scroll inside its own container. Design for a 320 CSS-pixel width without sideways scrolling, 200 percent text zoom, and user text spacing overrides. Use container queries for components that appear in several widths. Wrap long words and strings (`overflow-wrap`). Check intermediate widths where layouts break, not only the usual phone and desktop sizes.

## Reference numbers

| Item | Value |
|---|---|
| Text contrast (AA) | 4.5:1, large text 3:1, components and graphics 3:1 |
| Enhanced text contrast (AAA) | 7:1, large 4.5:1 |
| Touch target | 44 by 44 pt (Apple), 48 by 48 dp (Material), WCAG 2.2 AA minimum 24 by 24 CSS px |
| Body size | 16 px or more |
| Line length | 45 to 75 characters (CJK 25 to 40) |
| Body line height | 1.4 to 1.6 Latin, 1.5 to 1.8 Devanagari |
| Type scale ratios | 1.125 to 1.2 dense, 1.25 general, 1.333 or more editorial |
| Spacing base | 4 or 8 px |
| Reflow | 320 CSS px wide without sideways scrolling |
| Text zoom | 200 percent without loss |
