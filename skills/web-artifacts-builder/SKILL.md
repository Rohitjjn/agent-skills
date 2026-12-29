---
# Edition of anthropics/skills/web-artifacts-builder maintained by Rohit Badetia. Modified by Rohit Badetia from the original in anthropics/skills (Apache License 2.0). See UPGRADE_NOTES.md.
name: web-artifacts-builder
description: Suite of tools for building elaborate, multi-component claude.ai HTML artifacts with React, TypeScript, Tailwind CSS and shadcn/ui, bundled into a single HTML file. Use for artifacts that need state management, routing or shadcn/ui components, and not for simple single-file HTML or JSX artifacts. Includes a step that replaces shadcn's default look with a theme chosen for the subject.
license: Complete terms in LICENSE.txt
metadata:
  version: "1.0.0"
  author: "Rohit Badetia"
  original_author: "Anthropic"
  based_on: "anthropics/skills/web-artifacts-builder (Apache-2.0)"
  tags: "react, tailwind, shadcn, artifacts"
  triggers: "complex claude.ai artifact; React app bundled into one HTML file; artifact with shadcn components"
---

# Web Artifacts Builder

1. Initialize the project: `bash scripts/init-artifact.sh <project-name>`, then `cd <project-name>`.
2. Set the identity before building any component (below).
3. Develop the artifact by editing `src/`.
4. Bundle to one HTML file: `bash scripts/bundle-artifact.sh`, which writes `bundle.html`.
5. Share `bundle.html` with the user as the artifact.
6. Optionally test it (below).

**Stack**: React 19, TypeScript and Vite (from the current create-vite template), Parcel for bundling, Tailwind CSS 3.4.1, and 40+ shadcn/ui components with their Radix dependencies. Needs Node 20.19 or newer and access to the npm registry; pnpm is installed if it is missing.

## Step 1: what init-artifact.sh gives you

A configured project with path aliases (`@/`), the shadcn/ui components in `src/components/ui/`, `components.json`, and a Parcel setup that supports the aliases. The default tokens in `src/index.css` are shadcn's neutral greys.

## Step 2: set the identity first

shadcn's default tokens (grey on white, a half-rem radius on everything, the system font) are the look every generated artifact shares. Components built on top of them all inherit that sameness, which is why the artifacts look alike however different the requests were. Change the tokens before you build, and everything you build after inherits a look made for the subject.

1. Decide the identity for this subject: palette roles, two typefaces, radius. `theme-factory` produces and validates this (its `make_theme.py`: `python make_theme.py spec.json --out theme/`), and `frontend-design` covers the layout, typography and motion decisions. The shorthand for what to avoid: excessive centred layouts, purple gradients, one rounded corner on everything, the default Inter-on-white.
2. Apply it: `python scripts/apply_theme.py theme/theme.json`. This rewrites the `:root` block in `src/index.css` (colours as shadcn's HSL tokens, plus the radius), and adds the display and body font rules. Pass `--dark dark-theme.json` for a dark mode, or delete the `.dark` block if the artifact has none.
3. Load the fonts. A Google Fonts `<link>` in `index.html` is the external host that reliably works in an artifact. Give each face a real fallback stack (the theme already carries one).

## Step 3: develop

Edit the generated files. Import components like `import { Button } from '@/components/ui/button'`. Style with Tailwind's semantic classes (`bg-background`, `text-muted-foreground`, `border-border`) rather than literal colours, so the theme stays the single source of truth. Keep state in React state: claude.ai's artifact preview has no `localStorage` or `sessionStorage`.

## Step 4: bundle

`bash scripts/bundle-artifact.sh` from the project root (an `index.html` must sit there). It installs Parcel, the tspaths resolver and html-inline, builds without source maps, and inlines everything into `bundle.html`. pnpm 11 and newer refuse to install packages that ship build scripts until approved, and Parcel's native parts are exactly that, so the script approves those few by name. A fresh scaffold bundles to roughly 300 KB.

## Step 5: share

Share `bundle.html` in the conversation so the user can open it as an artifact.

## Step 6: test (optional)

Skip this when speed matters; test later if asked or if something looks wrong. To check it, load `bundle.html` in a headless browser (the `webapp-testing` skill, Playwright or Puppeteer), watch the console for errors, exercise the main interaction, and take a screenshot at phone and desktop widths.

## Reference

shadcn/ui components: https://ui.shadcn.com/docs/components
