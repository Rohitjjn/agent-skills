# Design system

> **Read when:** defining design tokens, building or extending components, adding themes, or keeping a growing product consistent without making it generic. **Produces:** `design-tokens.json` (from `assets/templates/design-tokens.json`), CSS variables or the stack's equivalent, component rules. **Skip when:** a one-off page needs no reusable system (QUICK), or an existing system already covers the change.

## Contents
- [Scale the system to the work](#scale-the-system-to-the-work)
- [Token architecture](#token-architecture)
- [What tokens to define](#what-tokens-to-define)
- [Token file and tooling](#token-file-and-tooling)
- [From tokens to code](#from-tokens-to-code)
- [Components](#components)
- [Themes](#themes)
- [Artwork, characters and assets in the system](#artwork-characters-and-assets-in-the-system)
- [Cross-platform consistency](#cross-platform-consistency)
- [Growing without going generic](#growing-without-going-generic)
- [Design debt](#design-debt)

## Scale the system to the work

QUICK: use the project's tokens or a handful of CSS variables. STANDARD: tokens for colour roles, type, space, radius and motion, plus the components the screens need. PREMIUM and above: a tokens file, a component list with states, themes where relevant, documented rules. A design system exists to make the next decision cheap; build the part that does that now and no more.

## Token architecture

Three layers, each referring only to the layer below:

1. **Primitive** tokens hold raw values and carry no meaning: a colour ramp step, a size, a duration.
2. **Semantic** tokens give those values roles: `color.semantic.text.default`, `color.semantic.action.primary`, `space.4`. Components and screens use these.
3. **Component** tokens (optional) bind a role to one component when it needs to diverge: `button.primary.background`.

Themes change semantic tokens to point at different primitives, so no screen code changes. Name tokens by role and scale, not by appearance ("text-muted", not "light-grey"), and never encode the value in the name for semantic tokens. Aliases are written `{color.primitive.leaf-600}`. Keep a dot out of token and group names, because the dot is the path separator.

## What tokens to define

| Group | Define |
|---|---|
| Colour | Primitive ramps; semantic roles: surface (canvas, raised, overlay), text (default, muted, disabled, inverse, on-action), border (subtle, strong), action (default, hover, pressed, disabled), focus ring, status (success, warning, danger, info, each with background, foreground, border) |
| Type | Families by role, a size scale, line heights per script, weights, tracking for display and caps, numeric features |
| Space | A scale on a 4 or 8 px base; layout widths and gutters; touch target size |
| Shape | A short radius scale and the stroke weights |
| Elevation | Two or three shadow levels as layered pairs |
| Motion | Durations by purpose (micro, state, large, signature), easing curves, and their reduced-motion values |
| Breakpoints | Only where content breaks; prefer container queries for components |
| Z-index | A short named scale (base, sticky, overlay, modal, toast) |

Declare the contrast pairs the product actually uses (text on each surface, text on actions, focus ring, status text, graphics) in `contrastPairs`, per theme, and check them with `python scripts/contrast_check.py tokens FILE`. A palette with no declared pairs has not been checked.

## Token file and tooling

The file layout is modelled on the Design Tokens Community Group convention (`$value`, `$type`, aliases, `$type` inherited from groups). It is a community format, not a W3C Recommendation, so confirm the current specification before claiming conformance. The skill ships a schema (`assets/schemas/design-tokens.schema.json`), a filled example (`assets/examples/design-tokens.example.json`) and checks:

- `python scripts/validate_artifacts.py design-tokens FILE` validates shape, alias targets and cycles, value formats, theme overrides and contrast-pair references.
- `python scripts/contrast_check.py tokens FILE` evaluates every declared pair in every theme.
- `python scripts/token_drift.py FILE PROJECT_DIR` finds colours and font families in code that the tokens never declared.

## From tokens to code

Generate or hand-write CSS custom properties (or the stack's equivalent: a Tailwind theme, Sass variables, Swift or Kotlin constants) from the semantic layer, and have components read only those.

The values below are neutral placeholders that show the mechanism; the product supplies its own.

```css
:root {
  --color-surface-canvas: #fafafa;
  --color-text-default: #1a1a1a;
  --space-3: 16px;
  --motion-duration-signature: 600ms;
}
:root[data-theme="dark"] {
  --color-surface-canvas: #141414;
  --color-text-default: #ededed;
}
@media (prefers-reduced-motion: reduce) {
  :root { --motion-duration-signature: 150ms; }
}
```

Respect the project's existing method. If it already has tokens, extend them instead of introducing a second system.

## Components

Build the smallest set that the screens need, from native elements first.

- **Hierarchy.** Primitives (button, input, link, icon) to compositions (field, card, list row) to patterns (form, table, navigation).
- **Variants** express purpose, not decoration: primary, secondary, tertiary, destructive; a few sizes. Avoid a boolean for every cosmetic option; compose instead.
- **States.** Default, hover, focus-visible, active, disabled, loading, selected, error, read-only. A component with missing states is unfinished.
- **Accessibility** is part of the component: use the native element (`button`, `a`, `input`, `dialog`, `details`), pair every input with a label, hint and error by id, announce toasts through a polite live region, follow documented patterns for tabs, menus and comboboxes.
- **Responsive behaviour.** Components adapt to their container, not only to the viewport.
- **Content constraints.** Maximum lengths, truncation rules, long-text and empty-text behaviour.
- **Documentation** per component: purpose, anatomy, variants, states, accessibility notes, tokens used, do and don't. Keep it short enough to be read.

## Themes

Light and dark are re-derived, not inverted: lift surfaces rather than using pure black, lower accent chroma, soften body text, and recheck every contrast pair. Consider a high-contrast theme where audiences need it. Brand themes for multi-tenant products only change semantic tokens. Seasonal or campaign themes are temporary: record them under `lifecycle.temporary` with an expiry so they never replace the stable identity.

## Artwork, characters and assets in the system

Give illustration and character rules the same standing as tokens: construction shapes, stroke and corner rules, the palette subset, scale ladder, safe areas for text, and the character bible. Name asset files by a convention and keep the manifest current, for example `kind-subject-variant-size` (`ill-empty-nest-1x`, `char-darzi-proud`, `icon-search-24`). Reference artwork through components or the manifest, not by scattered paths.

## Cross-platform consistency

Keep identity consistent across platforms, not identical widgets. Share tokens, type, colour roles, voice, artwork and motion character; let each platform's navigation, gestures, controls and system behaviours follow its conventions. A product that fights the platform feels foreign; one that ignores its own identity feels generic.

## Growing without going generic

Systems drift toward sameness because rules get copied as recipes. Counter it by recording the *reasoning* (the thesis, the signature elements, what never appears) next to the rules, so a new screen starts from the idea and not from the last screen's layout. State where freedom is allowed (hero moments, empty states, illustrations) and where it is not (controls, forms, navigation). Review new screens against the thesis and the omissions list, not only against the component library.

## Design debt

Track deviations (one-off colours, hand-rolled components, a second icon style) in a short list with their cost. Run `token_drift.py` after large changes. Deprecate with a date and a replacement, migrate, then remove. Decide which debt is worth paying now: anything that harms accessibility or the core flow first, cosmetic drift later.
