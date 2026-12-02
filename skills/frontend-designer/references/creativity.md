# Creativity menu

Use this as a spark after defining the subject and user job—not as a checklist or a template. Verify current versions and licences again when adopting a tool.

## Hero and signature moments

- Live product demo or configurable preview — best when the product's value is something visitors can try; native HTML/CSS/JS (low).
- Data-shaped SVG/canvas illustration — when the product has meaningful real data or geometry; native APIs (low–medium).
- WebGL scene or particle field — when depth or motion belongs to the subject, not as ambient decoration; [three.js](https://github.com/mrdoob/three.js) (MIT, high) or [tsParticles](https://github.com/tsparticles/tsparticles) (MIT, medium–high).
- Interactive 3D product model — when inspecting an object is part of the buying/learning task; [model-viewer](https://github.com/google/model-viewer) (Apache-2.0, medium–high).
- Variable-font or kinetic headline — when the words themselves carry the identity; native CSS and a properly licensed variable font (low–medium).

## Motion systems

- Scroll-linked reveal or story progression — use native CSS scroll-driven animations with a static fallback (platform feature, low).
- Route/page transition — use the View Transitions API where supported and retain an immediate fallback (platform feature, low).
- Smooth scrolling — only for a clear narrative reason, never to take control away from the visitor; [Lenis](https://github.com/darkroomengineering/lenis) (MIT, medium).

## Small moments of delight

- Tactile pressed/selected states and immediate action feedback — native CSS/JS (low).
- Useful empty-state illustration or progress response — native SVG/CSS, tied to a real state (low).
- Quiet easter egg or locale-aware greeting — only when it adds a human detail without distracting; native JS (low).
- Sound toggle — optional, off by default, with a visible control; Web Audio API (platform feature, low–medium).

## Assets and design foundations

- Self-hosted font files and subsets — use [Fontsource](https://github.com/fontsource/fontsource) tooling (MIT); check the selected font family's own licence (often OFL) before shipping (low).
- Token primitives — [Open Props](https://github.com/argyleink/open-props) (MIT, low); use only the properties that fit the project's own system.
- Subject-made texture, patterns, and diagrams — create with SVG/CSS/canvas; no external licence, low cost.
- Advanced text layout — prefer CSS first; use custom canvas/measurement only when the idea requires it and keep real text accessible in the DOM.

## Locale and cultural detail

- Indic type — pair a Latin family with Noto Sans Devanagari, Hind, or Mukta when needed; verify the chosen font file's OFL/licence and test conjuncts and matras (low when self-hosted).
- Regional motifs and palettes — derive them from the actual place, craft, or community; avoid decorative borrowing and explain the connection.

## Selection example

A tea brand might make the steam above its real cup the animated hero detail; that idea comes from tea itself, not from a reusable animation preset.

## Tool verification notes

Repository and licence files checked for the listed projects on 2026-12-02. Repository activity was current at review time for three.js, tsParticles, Lenis, model-viewer, Fontsource, and Open Props. Recheck before adoption; maintenance and browser support can change. Costs are qualitative, not benchmark claims.
