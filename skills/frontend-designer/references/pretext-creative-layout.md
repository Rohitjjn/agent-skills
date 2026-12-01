# Pretext Creative Layout

`@chenglou/pretext` measures and lays out multiline text in pure JavaScript, without touching the DOM. This file explains when it can lift a design and when it should stay out.

This file runs at step 6 of the workflow. The decision is recorded in Design Brief section 8.

- Repo: https://github.com/chenglou/pretext
- npm: https://www.npmjs.com/package/@chenglou/pretext
- Install: `npm install @chenglou/pretext`

**A library serves an idea. It is never the idea.** Pretext comes after Rules 0-5 in priority. If it weakens 5-second clarity or the quality floor, remove it.

---

## Step 0: Verify the API before writing code

The library is young and its API may change. The names and signatures below were checked against the README and type definitions of **version 1.0.0**. Before you write code:

1. Run `npm ls @chenglou/pretext` (or read `package.json`). If the version is newer than 1.0.0, read the current README at the repo link or in `node_modules/@chenglou/pretext/README.md` and re-check every call you use.
2. If you cannot install the package or read the README, say so and choose a CSS fallback instead of guessing.

Verified in 1.0.0 (arguments in this exact order):

| Call | Returns |
|---|---|
| `prepare(text, font, options?)` | opaque handle |
| `layout(prepared, maxWidth, lineHeight)` | `{ height, lineCount }` |
| `prepareWithSegments(text, font, options?)` | handle that supports line text |
| `layoutWithLines(prepared, maxWidth, lineHeight)` | `{ height, lineCount, lines }`, each line `{ text, width, start, end }` |
| `layoutNextLine(prepared, maxWidth, start?)` | one line `{ text, width, start, end }`, or `null` when the text is used up |

The cursor is `{ segmentIndex, graphemeIndex }` (type `LayoutCursor`). `options` can hold `whiteSpace`, `wordBreak`, and `letterSpacing`. Other exports exist (`walkLineRanges`, `measureLineStats`, `layoutNextLineRange`, `clearCache`, `setLocale`, and `@chenglou/pretext/rich-inline`); read the README before using them.

---

## What it does

- **Measures text without the DOM.** No `getBoundingClientRect()` and no `offsetHeight`, so no forced reflow and no layout thrash. It needs Canvas 2D text measurement, so it throws in plain Node unless you supply a measuring shim (see the README).
- **Two phases:**
  1. **Prepare:** analyze and measure the text once for a given font. Cache the result.
  2. **Layout:** given a width and line height, compute line count, height, and line breaks quickly from the cache. This is cheap enough to run on every resize, drag, or animation frame.
- **Many scripts.** The README says it supports many languages and shows CJK, Arabic, and emoji. It does not name Devanagari, so test real Hindi text in a real browser (see Multilingual Notes).
- **Variable line width:** each line can have a different available width, which enables text that flows around shapes.

---

## Decision Gate: Is Pretext justified?

Answer these in Design Brief section 8. Pretext is allowed for four kinds of idea only:

| Idea | Why plain CSS is not enough | Example |
|---|---|---|
| **Shape-wrapping text** | CSS `shape-outside` works for static floats, not for shapes that move, morph, or follow the cursor | A headline that reflows around a draggable object |
| **Streaming chat** (exact heights before render) | Virtualized lists, streaming responses, and card walls need heights in advance, or the scroll jumps | A chat or AI-response UI that streams with zero scroll jitter |
| **Canvas kinetic type** | Canvas has no automatic wrapping, and you need per-line positions | Lyrics that animate line by line, text that breaks apart or reacts to physics |
| **Multilingual layout** | Hand-rolled wrapping breaks on Devanagari, CJK, or Arabic in custom layouts | A Hindi editorial layout with correct line breaks around artwork |

### Do NOT use it when

- A normal paragraph, heading, or list in CSS does the job.
- The only reason is to look technically impressive.
- `shape-outside`, CSS columns, `text-wrap: balance`, or `text-wrap: pretty` already solve the problem.
- The text count is small and nothing resizes, scrolls, or animates under pressure.
- It would hide, delay, or complicate the headline or the primary action (Rule 1).

### The removal test
Ask: "If I remove Pretext and use plain CSS, what gets worse for the user?" If the answer is "nothing important", do not use it.

---

## Required workflow

### 1. Load the font with the real text
Measurements depend on the real font. Before preparing text:

```js
await document.fonts.load('400 18px "Your Font"', text); // pass the text itself
await document.fonts.ready;
```

Passing the text matters: a font split by `unicode-range` loads only the parts the text needs, and `document.fonts.ready` alone does not wait for a font nothing has used yet. If a web font arrives after you prepared text, call `clearCache()` and prepare again.

### 2. Match the CSS exactly
The `font` string must match the CSS font shorthand: weight, size (in px), and family list.

- CSS: `font: 400 18px/28px "Your Font", serif`
- Pretext font: `'400 18px "Your Font", serif'`
- Line height is passed separately to layout and must equal the CSS line height.
- Name a real font for each script the text uses. Do not rely on `system-ui` or a generic family alone.
- Set `lang` on `<html>` (for example `lang="hi"`). If you change it, prepare again.

A mismatch produces wrong line breaks. If text and layout disagree by a line, check these first.

### 3. Prepare once, cache, layout many times
- Run prepare only when the **text** or the **font** changes.
- Store the prepared object (in a `Map` keyed by text id plus font, or in component state).
- Run layout on width changes, drags, and frames.
- Never query the DOM inside a resize, scroll, or animation loop.

### 4. Keep real text in the DOM
If you draw text on canvas, or position lines manually:
- Also keep the real text in the DOM (visually hidden, or as `aria-label` on the canvas) so it is selectable, searchable, and readable by screen readers.
- Do not make essential information canvas-only.

---

## Patterns

Snippets match `@chenglou/pretext` 1.0.0.

### Pattern A: Simple measurement (exact heights)
Use for virtualized lists, streaming chat, and card walls.

```js
import { prepare, layout } from '@chenglou/pretext';

const FONT = '400 16px "Your Font", serif';
const LINE_HEIGHT = 24;

await document.fonts.load(FONT, messageText);

const prepared = prepare(messageText, FONT);                 // once, cache it
const { height, lineCount } = layout(prepared, width, LINE_HEIGHT);
// use `height` as the item's size in the virtual list
```

To paint the text in the DOM, give the element the same `font`, `line-height`, and content `width`, plus `overflow-wrap: break-word`. The browser then wraps it to the same lines.

Streaming: when tokens arrive, prepare the changed message again, then layout. Keep the previous height until the new one is computed to avoid flicker.

### Pattern B: Per-line layout (canvas text, line-by-line animation)

```js
import { prepareWithSegments, layoutWithLines } from '@chenglou/pretext';

const prepared = prepareWithSegments(text, FONT);
const { lines, height } = layoutWithLines(prepared, width, LINE_HEIGHT);
// lines[i].text and lines[i].width -> draw each line at y = i * LINE_HEIGHT
```

### Pattern C: Text flowing around a shape (different width per line)

```js
import { prepareWithSegments, layoutNextLine } from '@chenglou/pretext';

const prepared = prepareWithSegments(text, FONT);
let cursor = { segmentIndex: 0, graphemeIndex: 0 };
let y = 0;

while (true) {
  const available = widthAtY(y);                          // container width minus the shape's slice at this y
  const line = layoutNextLine(prepared, available, cursor); // maxWidth comes BEFORE the cursor
  if (!line) break;
  place(line, { x: offsetAtY(y), y });                    // DOM span or canvas fillText
  cursor = line.end;                                      // continue where this line stopped
  y += LINE_HEIGHT;
}
```

Notes:
- For a circle of radius `r` centered at `(cx, cy)`, compute the blocked horizontal span for each line's y with simple geometry, then pass the remaining width.
- Recompute per frame when the shape moves. The cached preparation keeps this fast.
- Set a minimum usable line width. If the gap is too narrow for a word, skip that row instead of forcing ugly one-word lines (the starter does this).

---

## Creative ideas it unlocks

Pick **one** that fits the subject. Do not stack several.

- **Text that parts around the cursor or a finger**, then settles back (interruptible).
- **A headline that wraps around the product illustration**, so image and words feel like one composition.
- **Streaming responses with exact bubble sizes**, so new text appears with no scroll jump.
- **Lyrics, poems, or quotes that reveal line by line on canvas**, timed to the content.
- **A shape that morphs on scroll or drag**, with the text continuously re-wrapping around it.
- **Hindi or Devanagari editorial layout** with correct line breaks around artwork.

Tie the idea to the subject (for example, text wrapping around a steel dabba for a tiffin brand, or around a kite for a festival site). A generic "floating text blob" is slop.

---

## Quality Floor (Rule 5 applies in full)

- **Reduced motion:** with `prefers-reduced-motion: reduce`, show a static layout (laid out once, no per-frame updates).
- **Small screens:** shape-wrapping often fails in narrow widths. At 375px, fall back to a simple single-column CSS layout, unless the effect has been tested and truly works there.
- **Progressive enhancement:** render real DOM text first with plain CSS. Enhance with Pretext afterward. If the script fails or the font is missing, the page must still be readable.
- **Selection and search:** text must stay selectable and findable.
- **Performance:** layout work per frame stays light. Prepare once, never inside a frame loop. Cap the number of animated text blocks.
- **Headline safety:** the main headline must be visible and readable immediately. Do not delay it for a layout effect.
- **Keyboard and touch:** if the user can drag a shape that moves text, provide a non-drag alternative (arrow keys or buttons), and keep touch targets at 44x44px or larger.
- **Fonts:** one or two families only. Load only the weights you use.

---

## Multilingual Notes

- Test with **real text** in the actual script, not English placeholder text.
- **Devanagari:** use a font that truly includes it (for example Noto Sans Devanagari, Mukta, Hind, Tiro Devanagari Hindi). Use a taller line height than Latin (about 1.6-1.8) and pass the same value to layout. Check conjuncts (संयुक्ताक्षर) and matras (मात्राएँ) in the final render, not only in the measurement.
- **Mixed scripts (Hindi + English):** list a named font for each script in the font string and the CSS, so Pretext measures the same fonts the browser paints. Check matching visual size and aligned baselines.
- **Right-to-left (Arabic, Hebrew):** Pretext gives no bidi order. For mixed-direction text, render each paragraph as one DOM element with its direction set. Lines drawn one by one on canvas are each ordered as their own paragraph.
- If measured lines do not match what the browser renders, the cause is almost always a font mismatch, a font not yet loaded, a wrong `lang`, or a line-height mismatch.

---

## Common Mistakes

| Mistake | Fix |
|---|---|
| Measuring before the font loads | `await document.fonts.load(font, text)` first |
| Font string differs from the CSS | Copy the CSS shorthand; sizes in px |
| `layoutNextLine(prepared, cursor, width)` | The order is `(prepared, maxWidth, cursor)` |
| Preparing inside a resize or animation loop | Prepare once and cache; only layout in loops |
| Line height in layout differs from CSS | Use one shared constant |
| `text-wrap: balance`, `text-wrap: pretty`, or `hyphens: auto` on measured text | Remove them there: Pretext predicts default wrapping |
| `system-ui` or a generic family as the only font | Name a real font for each script |
| Canvas text with no DOM copy | Add visually hidden real text |
| Using Pretext for a simple paragraph | Use plain CSS |
| Wrapping effect left on at 375px | Fall back to single column |
| Guessing API names | Check the version, then the README |
| Text effect delays the headline | Show the headline immediately, animate after |
| Phone browsers inflate text size and shift lines | Set `-webkit-text-size-adjust: 100%` on the page |

---

## Starter File

`assets/pretext-starter.ts` is a small example (text wrapping around a draggable circle, with keyboard moves and a plain-CSS fallback below 560px). It was type-checked against `@chenglou/pretext` 1.0.0. Copy it as a starting point, and confirm the installed version first (Step 0).

---

## Checklist Before Delivering

- [ ] Installed version checked, and API calls confirmed against the README
- [ ] The removal test passed: the experience is clearly better with Pretext
- [ ] The idea is one of the four allowed kinds and is tied to the subject
- [ ] Font loaded with the real text; font string, `lang`, and line height match the CSS
- [ ] Prepare cached; layout only in loops; no DOM reads in loops
- [ ] Real text remains in the DOM (selectable, accessible)
- [ ] Reduced-motion and 375px fallbacks work
- [ ] Headline and primary action are visible instantly (Rule 1 still passes)
- [ ] Tested with real Hindi/Indic text if the interface uses it
- [ ] Section 8 of the Design Brief records the decision
