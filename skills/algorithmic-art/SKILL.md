---
# Edition of anthropics/skills/algorithmic-art maintained by Rohit Badetia. Modified by Rohit Badetia from the original in anthropics/skills (Apache License 2.0). See UPGRADE_NOTES.md.
name: algorithmic-art
description: Create generative art with p5.js, using seeded randomness and an interactive viewer with parameter controls, seed navigation and PNG export. Use when the user asks for generative art, algorithmic art, creative coding, flow fields, particle systems, procedural patterns or an interactive art piece in code. Produces a short algorithmic philosophy (.md) and one self-contained HTML viewer, and includes a headless check for determinism and export.
license: Complete terms in LICENSE.txt
metadata:
  version: "1.0.0"
  author: "Rohit Badetia"
  original_author: "Anthropic"
  based_on: "anthropics/skills/algorithmic-art (Apache-2.0)"
  tags: "generative-art, p5.js, creative-coding, visuals"
  triggers: "generative art; algorithmic art; flow field sketch; creative coding with p5.js; seeded artwork"
---

# Algorithmic Art

Two steps, two deliverables: an algorithmic philosophy (`.md`) and a single self-contained HTML viewer with the algorithm inside it. The philosophy is a short statement of a computational aesthetic. The viewer lets the user explore it: change parameters, step through seeds, download a PNG.

## 1. Write the algorithmic philosophy

Name the movement in one or two words and write four to six short paragraphs about the process: the rule the system follows, how randomness and structure share the work, how it behaves over space and over time, and which qualities of it the viewer should be able to tune. Be concrete about mechanism ("each agent steers away from the densest neighbour and leaves a mark where it turns") and leave the code to step 3. The request's subject enters as a quiet thread in the system's rules (what accumulates, what erodes, what repeats), not as literal imagery.

## 2. Choose a mechanism, not a pattern

Ask what process would express this philosophy, then pick the mechanism that does. Growth and branching (diffusion-limited aggregation, L-systems), relaxation and erosion, recursive subdivision, agents leaving traces, cellular automata and reaction-diffusion, wave interference and moiré, strange attractors, tiling and packing, permutation and sorting, harmonographs and string art, type turned into points. Each of these is a different kind of picture.

The defaults to be wary of are the ones everyone reaches for: thousands of translucent particles in a Perlin-noise flow field, a rainbow HSB gradient, pastel circle packing, neon on black, radial mandalas, stacked sine waves. They are fine when the philosophy truly calls for them. They are not a starting point. If you have made a piece in this conversation already, change at least two of: mechanism, palette family, rendering style (strokes, fills, stipple, pixel).

Palette follows the philosophy, chosen on purpose and named for what each colour comes from, never random RGB. Keep the visual hierarchy even where the process is random: one dominant structure, quiet surroundings.

## 3. Build from the template

Start from `templates/viewer.html`. It already works: its sample algorithm is a throwaway recursive subdivision that proves the plumbing, and you replace it. Change three regions and leave the rest:

1. **Tokens.** The interface colours and fonts. Take them from this piece's identity so the chrome recedes or echoes the art. There is no house style to keep. (If the user asks for Anthropic's look, use the `brand-guidelines` tokens.)
2. **Parameters.** One control for every parameter the algorithm reads: counts, scales, probabilities, ratios, angles, thresholds. Pick the parameters the system needs to be tunable, not "pattern types".
3. **Algorithm.** Draw in the fixed 1200 by 1200 design space. The page scales it to fit and exports at that size.

Already handled: seed input with Prev, Next and Random; Regenerate, Reset and Download PNG; arrow keys step the seed; real buttons with visible focus; a responsive canvas. `templates/generator_template.js` shows structure for larger systems (parameter objects, seeded randomness, classes, performance). Use it as a reference, not a menu.

## Determinism

A seed should always give the same piece. The template makes that true as long as you follow three rules:

- All randomness goes through `rand()` and `pick()`, which use the template's own seeded PRNG, so the result doesn't depend on the p5 version. Don't call `Math.random()` or `Date.now()` inside the algorithm.
- p5 is pinned to 1.11.13, the last 1.x release, on cdnjs. `noise()` is reproducible only for that version, so don't bump it casually. The p5 2.x line exists and its API differs; the template targets 1.x.
- `pixelDensity(1)`, so every screen produces the same pixels.

p5 in global mode puts its API on `window` (`split`, `color`, `map`, `shuffle`, `join`, `sort`, and more). A function of your own with one of those names is silently replaced, and the failure looks like an unrelated error. Name your functions something else (`subdivide`, not `split`).

## Motion, performance and access

Most pieces are best as still images that regenerate. If the piece moves, remove `noLoop()` and start paused when `matchMedia('(prefers-reduced-motion: reduce)').matches`, with a Play/Pause button, because motion the user didn't ask for is a barrier for some people. Avoid flashing faster than three times per second. Cap element counts so the piece stays smooth on a phone, and keep controls usable from the keyboard.

## Check it

`python scripts/check_viewer.py viewer.html` opens the viewer in headless Chromium and checks: no console errors, the canvas isn't blank, the same seed gives identical pixels twice and after a reload, different seeds differ, Next steps the seed, and Download PNG works. It needs Playwright; where the sandbox has no network, serve p5 locally with `--p5 path/to/p5.min.js` (`npm install p5@1.11.13`). Then look at several seeds with your own eyes, because passing checks only prove that it works, not that it is good.

## Variations

Seed navigation covers exploring. For a curated set, add seed preset buttons ("Seed 42", "Seed 127") or a gallery that draws several seeds as thumbnails, all inside the same file. It is a series of prints from one plate: the algorithm is constant and each seed shows a different side of it.
