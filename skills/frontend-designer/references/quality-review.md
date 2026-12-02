# Quality review: visual, responsive, accessibility, and verification

> Original extension in this skill. See NOTICE.md for the skill's source and licence provenance.

Use this as a release review, not as a checklist to dump into the user's chat. Review the rendered experience and important workflows.

## 1. Visual review

Inspect screenshots at mobile, tablet, and desktop sizes. Review both the first viewport and full page.

Look for unclear purpose or primary action; weak or competing hierarchy; inconsistent spacing, alignment, type scale, radii, borders, or icon style; excessive cards, shadows, gradients, labels, or motion; long content wrapping badly; awkward empty areas; poor image crops or missing assets; desktop-first assumptions that fail on mobile; and states with no visible response.

Do not judge only by the plan or source code. Rendered pixels reveal problems that are difficult to infer from JSX or CSS.

## 2. Responsive review

At minimum, choose representative viewports around:
- **small mobile:** 375–390 CSS px;
- **tablet:** 768–820 CSS px;
- **desktop:** 1280–1440 CSS px.

Also test actual target devices and unusual widths when specified.

Check no accidental horizontal overflow, operable navigation and menus, reachable primary tasks, deliberate table/chart/map/form adaptation, readable typography, usable touch targets, and fixed/sticky elements that do not cover content or focus.

A mobile layout is a re-composition of priorities, not a scaled desktop screenshot.

## 3. Accessibility review

Target WCAG 2.2 Level AA for applicable criteria. At a minimum:
- use semantic landmarks, headings, lists, buttons, links, tables, and form controls appropriately;
- provide programmatic names and visible labels for controls;
- ensure keyboard access and visible focus;
- preserve logical focus order and do not trap focus except in correctly managed dialogs;
- ensure text contrast of at least 4.5:1 for normal text and 3:1 for large text;
- ensure meaningful non-text controls and graphical objects have sufficient contrast (generally 3:1 against adjacent colours);
- do not use colour alone to communicate status or meaning;
- support zoom/reflow and avoid content loss;
- respect reduced-motion preferences;
- use useful alt text for informative images and empty alt text for decorative images;
- provide accessible names for icon-only controls;
- associate error messages with relevant fields.

WCAG 2.2 AA includes a 24 × 24 CSS pixel minimum target-size criterion with defined exceptions; use approximately 44 × 44 CSS pixels where practical for comfortable touch operation. Do not confuse the AA minimum with the 44-pixel enhanced AAA criterion.

Official references: https://www.w3.org/TR/WCAG22/ and https://www.w3.org/WAI/WCAG22/quickref/.

Automated DOM checks and screenshot review can find defects, but they do not prove WCAG conformance. Contrast must be calculated for actual foreground/background pairs; keyboard and assistive-technology behaviour must be exercised.

## 4. Functional review

Test the primary journey end to end: can the user reach the intended task? Do controls produce the promised result? Do changes update dependent areas consistently? Do validation and errors preserve useful input? Can users recover from empty, failed, or accidental states? Does navigation preserve context where expected? Can keyboard users complete the same task?

For a prototype, clearly distinguish simulated features from implemented ones.

## 5. Technical review

Run the checks the project actually provides: lint and formatting, type checking, unit/component tests, build, browser console/runtime errors, and network/asset failure review where relevant.

Do not invent scripts or report unrun checks as passing. Separate pre-existing failures from regressions introduced by the change.

## 6. Performance review

For high-impact pages, inspect asset size, font loading, expensive client-side JavaScript, large images, layout shift, and interaction latency.

Use Core Web Vitals as field-oriented targets rather than pretending a local screenshot can certify them: LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1 at the 75th percentile of real visits. See https://web.dev/articles/defining-core-web-vitals-thresholds.

## 7. Final pass

Fix highest-impact issues first:
1. broken or misleading task flow;
2. inaccessible or nonfunctional controls;
3. unclear hierarchy and poor responsive behaviour;
4. visual inconsistency and distracting decoration;
5. minor polish.

Re-render after fixes. Final delivery must distinguish verified facts from assumptions and untested areas.
