# Final Critique: Screenshot Loop, Scorecard and Delivery

Read this before you call any build "done". Look at what you built the way a stranger would, then fix what fails. Do not skip it because the code "looks right".

---

## Part 1: The Screenshot Loop

**Loop:** Build → Screenshot → Critique → Fix → Re-check. Maximum 2 fix rounds (see Part 6).

### 1.1 Run the script

```bash
# setup once
npm install -D playwright && npx playwright install chromium

# every verification
node scripts/screenshot.mjs <url-or-html-path>

# Redesign mode: capture the old design BEFORE you change anything
node scripts/screenshot.mjs <url-or-html-path> --label baseline
```

Options: `--out <dir>` (default `screenshots`), `--label <name>`, `--tablet`, `--wait <ms>` (default 800), `--scale <n>` (default 1), `--root <dir>`, `--no-server`, `--strict` (exit code 1 if any check FAILS), `--help`.

For a local HTML file the script serves its folder over a temporary local server so module scripts and fonts load. Use `--root` if the page needs files from a parent folder, and `--no-server` only for a plain `file://` open.

Files written to the output folder (`<label->` is empty unless you pass `--label`):

| File | What it shows |
|---|---|
| `<label->mobile-375-fold.png` | First screen at 375px. Use it for the 5-second test. |
| `<label->mobile-375.png` | Full page at 375px |
| `<label->mobile-375-reduced.png` | Full page at 375px with `prefers-reduced-motion: reduce` |
| `<label->tablet-768-fold.png`, `<label->tablet-768.png` | Same at 768px (only with `--tablet`) |
| `<label->desktop-1280-fold.png` | First screen at 1280px. Use it for the 5-second test. |
| `<label->desktop-1280.png` | Full page at 1280px |
| `<label->desktop-1280-focus.png` | Desktop view after pressing Tab, to see the focus style |
| `<label->desktop-1280-reduced.png` | Full page at 1280px with reduced motion |
| `<label->report.json` | Every check, machine-readable |

### 1.2 What the script checks (and what it does not)

Levels: **FAIL** = a bug to fix. **WARN** = review it and decide. **INFO** = context. **PASS**.

| Check | Where it runs |
|---|---|
| Horizontal overflow (also overflow hidden by `overflow-x: hidden`) | 375, 768, 1280 |
| Console errors, failed requests, 4xx/5xx responses | 375, 768, 1280 |
| Tap targets under 44x44px (inline text links excluded) | 375, 768 |
| Images: missing `alt`, broken, missing `width`/`height` | 375, 768, 1280 |
| Fonts: failed to load, fallback showing, habit fonts, more than 2 families | 1280 |
| Semantics: `lang`, viewport meta, `title`, favicon link, one `h1`, `main`, heading order, field labels, unnamed controls | 1280 |
| Looping animations | 1280 |
| Keyboard focus: Tab reaches elements, visible focus style (heuristic) | 1280 |
| Reduced motion: animations still running, text shorter, text left invisible | 375, 1280 |
| Devanagari text found (INFO) | 1280 |

**Not checked:** colour contrast, layout quality, hierarchy, copy, whether the design is unique. Compute contrast with the helper in `references/design-input-and-palettes.md` (4.5:1 for body text, 3:1 for large text and UI components). The checks are heuristics, and only Chromium is used. Always look at the images.

### 1.3 If Playwright is unavailable
Use the first option that works, and tell the user which one you used:

1. **Playwright + Chromium** (`scripts/screenshot.mjs`). Full checks.
2. **Puppeteer:** write a short throwaway script (outside the project) that opens the page at 375x812 and 1280x800 and saves viewport and full-page screenshots. Do the checks in Part 2 by eye.
3. **Headless Chromium or Chrome CLI:** `chromium --headless --screenshot=out.png --window-size=375,812 <url>`, then again with `1280,800`. Add `--no-sandbox` if you run as root.
4. **Any other browser or preview tool** available in the environment.
5. **Nothing works:** do the code-level audit in Part 4, and say plainly that the page was not rendered.

---

## Part 2: Look at the screenshots

Open every image. Do not rely on the report alone.

- **5-second test (Rule 1):** look at `mobile-375-fold.png` and `desktop-1280-fold.png`. Write down in one sentence what a stranger would say this is, who it is for, and what to do next. If you cannot, fix the hero.
- **Redesign mode:** put `baseline-*` next to the new images. What was kept on purpose? What got better? What got worse?
- **Reduced motion:** compare `-reduced` with the normal image. Is anything missing?
- **Focus:** is the focus ring in `desktop-1280-focus.png` clearly visible?
- **Defects:** clipped or overlapping text, awkward wrapping, tiny text, cramped spacing, broken or empty images, empty boxes where Devanagari should be, broken conjuncts or matras.
- **Uniqueness:** hide the logo in your mind. Would a competitor's name fit? Would another industry's copy still work in this layout? (Rule 3 tests.)

---

## Part 3: Scorecard

Score honestly. Do not round up.

| Rule | How it is scored | Look at |
|---|---|---|
| 0: User's brief wins | Pass / fail: everything the user provided is honored (tokens, copy, constraints), and flags were raised, not silent changes | Brief section 0 |
| 1: 5-Second Clarity | 1-5 | `-fold` images |
| 2: Reason to Visit | 1-5 | "Unlike ___, this ___ for ___" is visible in or near the hero |
| 3: Uniqueness | 1-5 | Logo-hidden test, swap test, one-sentence identity |
| 4: Delight | 1-5 | 2-3 moments, one signature, none blocks the task, no dark patterns (fake urgency, guilt labels, hidden exits, forced actions, endless-scroll traps) |
| 5: Quality Floor | 1-5. Any failing item below means a score under 4. | See list below |

**Score meaning:** 5 = every pass criterion in `priority-rules.md` is met and you saw it. 4 = met with a small, named flaw. 3 or lower = a criterion fails. **Any score below 4 must be fixed before delivery.**

**Rule 5 items:** no horizontal scroll at 375px; contrast 4.5:1 body and 3:1 large text and UI parts (computed, not guessed); visible keyboard focus; touch targets 44x44px; `prefers-reduced-motion` respected; semantic HTML; at most 2 font families and images with dimensions; body line length under about 80 characters. Use the script's FAIL and WARN items as the starting list.

**Also check before scoring:**
- Run the plan review list at the end of `ai-slop-checklist.md` against the built page, not only the plan.
- All design values come from the `:root` variables (`--color-bg`, `--color-text`, `--color-primary`, `--color-accent`, `--color-surface`, `--color-muted`, plus type, spacing, radius, motion). No hardcoded hex values in component CSS.
- No lorem ipsum, invented statistics, or fake testimonials. Placeholders are marked `[Placeholder: ...]`.
- Remove one accessory that does not serve the brief.

---

## Part 4: Code-level audit (only when nothing can render the page)

Read the code and check each item. Report each as "reviewed in code, not seen rendered".

- Viewport meta and `lang` exist; no fixed width above 375px on containers; media queries cover small screens.
- Buttons and links have padding that gives 44x44px targets; `:focus-visible` styles exist.
- `@media (prefers-reduced-motion: reduce)` covers every animation and leaves content visible.
- Every `img` has `alt` and dimensions; every field has a label; one `h1`; headings in order.
- Text colours and backgrounds are computed with the contrast helper.
- Fonts are loaded with `@font-face` or a font service; at most 2 families; Devanagari has a font that includes it.

---

## Part 5: Honest reporting

- Claim only what you ran or saw. Never write "tested on mobile" if you did not render it.
- Never claim contrast passes unless you computed the ratios.
- If the script reported a FAIL or WARN you did not fix, list it in the delivery note with the reason.
- If you used a fallback from 1.3, or no screenshots, say so in the first lines of the delivery note.

---

## Part 6: Fix rounds and delivery

**Maximum 2 fix rounds.** After each round, run the script again and look at the new images.

If after round 2 a Rule 0, 1, or 5 item still fails, do not call the work done. Tell the user what fails, why, and what you suggest.

**Delivery note (short):**
- The concept, the signature moment, and the palette name.
- What you verified and how (tool used, viewports, what the script reported).
- What you did not verify.
- Assumptions made, placeholders left, and open flags about the user's input.
