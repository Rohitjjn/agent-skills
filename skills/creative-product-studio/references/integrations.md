# Optional integrations

> **Read when:** another installed skill could strengthen a step, or you need to decide between this skill and another. **Produces:** a decision to invoke or not, with the inputs to hand over and the constraints to keep. **Skip when:** this skill's own guidance is enough, which is the normal case.

## Contents
- [Independent by default](#independent-by-default)
- [How to tell whether a skill is available](#how-to-tell-whether-a-skill-is-available)
- [Contracts](#contracts)
- [Conflict rules](#conflict-rules)
- [When another skill should own the task](#when-another-skill-should-own-the-task)

## Independent by default

Every capability in this skill works without any other skill. Integrations only add depth: a mechanical check, a specialised artefact, a scaffold. Never block, refuse or degrade the work because a sibling is absent, and never tell the user they must install one.

## How to tell whether a skill is available

Use what the runtime itself shows: its list of available skills, or a skill-invocation tool. Invoke a skill only through that mechanism, or by reading its instruction file where the runtime documents that location. Do not assume that naming a skill loads it, do not guess directory paths, and do not hard-code machine paths. Skill scripts run from their own folders; if you cannot locate them, use the fallback.

## Contracts

### frontend-design
- **Supplies:** page-level craft (typography, colour, layout, motion, copy), `slop_lint.py` for generated-page defaults and the accessibility floor, `contrast.py`.
- **Invoke when:** you are implementing or restyling web pages inside this process, especially the visual pilot.
- **Not when:** the task is product-level (discovery, scope, characters, DNA), or the deliverable is not a web page or screen.
- **Hand it:** its six-line identity brief, filled from the Product DNA: subject; audience; primary job; three words for the voice and one it is not; three concrete artefacts from the subject's world; the one memorable thing.
- **Expect:** HTML, CSS or components; run `slop_lint.py` on the built files and judge each finding.
- **Keep:** the thesis, tokens, existing brand and omissions. Its identity exercise refines the DNA and does not replace it.
- **Limits:** page-focused; no product discovery, character system or continuity memory.
- **Without it:** `aesthetic-craft.md` and `anti-generic.md`, plus this skill's `contrast_check.py`.

### canvas-design
- **Supplies:** single-page static art (PNG or PDF) from a written design philosophy, with a render check.
- **Invoke when:** the product needs a poster, key visual, cover or a printed or social artefact.
- **Not when:** building interface, icons or scalable UI art.
- **Hand it:** art direction (medium, palette subset, subject, what never appears), size and use.
- **Expect:** a philosophy note and the piece; add it to the asset manifest with its licence and source.
- **Keep:** DNA palette, type and thesis. Its registers are options, not the identity.
- **Without it:** authored SVG, CSS or procedural art.

### algorithmic-art
- **Supplies:** seeded p5.js generative pieces in a self-contained viewer with a determinism check.
- **Invoke when:** the thesis calls for generative or per-user art, such as a unique seeded emblem.
- **Not when:** art must be specific, figurative or readable.
- **Hand it:** the rule the art expresses, palette, parameters that should vary, determinism needs.
- **Expect:** a viewer and seeds; port the algorithm into the product rather than embedding the viewer.
- **Keep:** reduced-motion behaviour, performance budget, accessible alternative.
- **Without it:** a small seeded Canvas or SVG generator written for the product.

### theme-factory
- **Supplies:** `make_theme.py`, which validates a theme spec (colour roles `bg`, `surface`, `text`, `muted`, `accent`, `accent_text`; display and body fonts; radius steps; type ratio; motion stance) and emits tokens; also presets.
- **Invoke when:** the product has no brand and you want validated tokens quickly.
- **Not when:** an existing brand or token set exists, or originality matters and someone proposes a preset.
- **Hand it:** a spec written from the DNA; name colours after things in the subject's world.
- **Expect:** token files; map them into the product's token layer.
- **Keep:** never let a preset overwrite a brand or the DNA.
- **Without it:** `design-system.md` and `contrast_check.py`.

### webapp-testing
- **Supplies:** browser-based testing helpers, including `screenshot_matrix.py` (widths, light and dark, reduced motion) and `with_server.py`.
- **Invoke when:** you need screenshots and interaction checks of a running build.
- **Not when:** there is nothing running, or no browser is available.
- **Hand it:** the URL or file, the viewports and the flows to exercise.
- **Expect:** screenshots and findings; inspect the images yourself.
- **Keep:** capturing is not inspecting; record what you actually looked at.
- **Without it:** a short Playwright script if Playwright is available, otherwise a written manual checklist marked unverified.

### web-artifacts-builder
- **Supplies:** a React, TypeScript and component-library scaffold bundled into one HTML file (`init-artifact.sh`, `bundle-artifact.sh`).
- **Invoke when:** the deliverable is a complex claude.ai artifact with state and components.
- **Not when:** a simple page, an existing repository, or a non-React stack.
- **Hand it:** tokens and identity first, then components.
- **Keep:** the default component look must be restyled to the DNA.
- **Without it:** one hand-written HTML file or the project's own stack.

### exact-direction-roadmap
- **Supplies:** structured questioning and an approval-gated, resumable roadmap before any execution.
- **Invoke when:** the user asks for a roadmap, plan approval or staged collaboration.
- **Not when:** the user wants the product built; its approval gate would conflict with this skill's proceed-after-discovery behaviour.
- **Hand it:** the discovery state, so nothing is asked twice.
- **Keep:** one owner of the questions per task; never run two discovery rounds.
- **Without it:** `discovery-protocol.md` and `assets/templates/implementation-plan.md`.

### Others
- **brand-guidelines** applies Anthropic's own brand. Use it only when the user asks for Anthropic or Claude branding, never for another product.
- **skill-creator** is for maintaining and evaluating this skill, not for building products.
- **Document skills** (Word, PowerPoint, PDF, spreadsheets) apply when the user asks for a deliverable in that format, such as a brand guide as a PDF.

## Conflict rules

1. The user's explicit direction beats every skill.
2. Then the Product DNA and existing brand, over any skill's defaults, presets or examples.
3. If two skills give different craft advice, follow the one closer to the product's context and record the choice.
4. If a sibling script rejects a deliberate choice (a lint tell the concept requires), keep the choice, note why, and use the tool's documented allow option if it has one.
5. Do not paste whole sibling instructions into this process, and do not create loops where one skill invokes another that invokes the first.

## When another skill should own the task

An isolated page, component or restyle with no product decisions belongs to frontend-design. A poster or print piece belongs to canvas-design; a generative piece to algorithmic-art; a theme for an existing document to theme-factory; a plain document to the document skills; a plan the user wants approved first to exact-direction-roadmap. This skill owns work that spans product, identity, experience and build.
