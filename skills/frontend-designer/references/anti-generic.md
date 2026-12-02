# Anti-generic design calibration

> Derived from and expanded on Anthropic's frontend-design guidance under Apache-2.0. See NOTICE.md.

These patterns are not forbidden. They are defaults to challenge when the brief leaves the choice open.

## Common generated-design clusters

1. Cream canvas + high-contrast serif + clay accent regardless of subject.
2. Near-black canvas + acid green or vermilion regardless of subject.
3. Broadsheet hairlines, zero radius, and dense columns without editorial purpose.
4. Identical rounded SaaS cards, repeated soft shadows, and gradient washes.
5. Template chrome: ALL-CAPS eyebrows, arbitrary numbering, metadata joined with middle dots, spaced-em-dash labels, monospace labels without data meaning, and arrows appended to every link.
6. Dashboard autopilot: sidebar + four KPI cards + decorative chart + generic table, regardless of the actual workflow.
7. Marketing autopilot: giant headline + abstract gradient + three feature cards + testimonial strip, regardless of the product's real proof.
8. Fake functionality: filters that do not filter, charts with arbitrary values, buttons without outcomes, and status badges that do not reflect state.

## Diagnostic questions

- Can each major choice be explained by the actual product, audience, and task?
- Does the first viewport or primary workspace show the thing users came to do?
- Is the reason to choose this product credible and visible?
- Would a competitor's logo feel wrong here?
- Would a different industry's copy break the composition?
- Are borders, labels, numbering, cards, and motion communicating something?
- Is there a genuine visual or interaction signature, or merely decoration?
- Does the hierarchy still work without colour?
- Does the interface remain useful when data is long, missing, empty, or erroneous?
- Were supplied tokens, assets, and copy preserved?

## Quality floor

- Test relevant small-mobile, tablet, and desktop widths.
- No accidental horizontal overflow or clipped controls.
- Text and non-text contrast meet applicable WCAG 2.2 AA requirements.
- Visible focus, keyboard access, semantic structure, and labelled controls.
- Reduced motion and non-animated fallbacks.
- Useful alt text and reserved media dimensions.
- No misleading data, dead controls, or unverified delivery claims.

The purpose is to expose unexamined defaults—not replace one rigid visual formula with another.
