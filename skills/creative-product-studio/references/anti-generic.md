# Anti-generic design

> **Read when:** checking a concept or a finished design for sameness, reviewing defaults you accepted without deciding, or someone says it looks like every other app or site. **Produces:** the result of ten originality diagnostics with a correction for each weakness. **Skip when:** an existing identity is being preserved on purpose; check consistency instead.

## Contents
- [What generic means](#what-generic-means)
- [Defaults to audit](#defaults-to-audit)
- [The ten diagnostics](#the-ten-diagnostics)
- [Weak decisions and better ones](#weak-decisions-and-better-ones)
- [Measurable help](#measurable-help)
- [Running the audit](#running-the-audit)

## What generic means

A design is generic when its decisions came from habit instead of the product. The tell is not a particular style; it is that the decision would be the same for any product. Nothing in the list below is forbidden. A default earns its place when you can state, in one sentence, why this product needs it. "Everyone does it" and "it looks modern" are not reasons.

## Defaults to audit

- The same layout across unrelated products, and the familiar software-landing-page template: headline, subhead, two buttons, a screenshot, three feature cards, logos, pricing.
- Blue-to-purple gradients, glassmorphism, glow effects and floating panels without a concept behind them.
- Every section as a bento grid, every item as a rounded card, a three-column grid used by reflex.
- Icons inside coloured circles with no meaning; icon-and-heading-and-sentence rows as the only way to say anything.
- The same typeface in every project, gradient text in every headline, decorative particles.
- "AI-powered", "seamless", "supercharge" and similar words in place of a specific benefit.
- Illustration styles that change between screens, emoji used as a mascot.
- Feature grids without a hierarchy; dashboard cards used instead of real functionality.
- Scroll hijacking, long cinematic transitions on repeated tasks, and animation on everything.
- Fake data presented as real; invented testimonials, logos or statistics; controls that do nothing; calls to action that go nowhere.
- A design that looks good at one viewport, or the same composition on phone and desktop.
- An interface that would be unchanged if you swapped its name and logo for an unrelated product's.

## The ten diagnostics

For each: how to run it, what a failure looks like, what to do.

1. **Logo-removal test.** Cover the name and logo. Could this belong to a dozen other products? *Failure:* nothing distinctive is left. *Fix:* strengthen the signature elements and the thesis in the places people look first, usually type, artwork and one interaction.
2. **Category-substitution test.** Swap the content for a product in a different category. Does the design still work unchanged? *Failure:* it does. *Fix:* shape layout, density and tone to this category's real task.
3. **Signature-element test.** Name the two to four things that are recognisably this product's, and where each appears. *Failure:* you cannot, or they appear once. *Fix:* choose them (see `creative-direction.md`), apply them in the main flow, or admit the product is deliberately plain and put the effort into craft.
4. **Hierarchy test.** Blur the screenshot. Does the eye go first, second and third to the right places? *Failure:* everything has equal weight or the focal point is decoration. *Fix:* increase scale contrast and remove competing emphasis.
5. **Emotional-coherence test.** Read the tone, the colour, the motion and the artwork against the emotional target. *Failure:* a calm product with bouncing buttons, a serious product with jokes in errors. *Fix:* align every layer to one register.
6. **Repeated-use test.** Imagine the hundredth visit. Is any effect still charming, or has it become friction? *Failure:* entrance animations, intros or celebrations on frequent paths. *Fix:* shorten, fade with repetition, or remove.
7. **Function-versus-decoration test.** For each element, what job does it do? *Failure:* it does none. *Fix:* remove it or give it a job; replace a decorative card grid with the actual feature.
8. **Visual-redundancy test.** Do three styles say the same thing (border, shadow and background all marking one card)? Are there many near-identical type sizes or greys? *Failure:* yes. *Fix:* collapse to one cue and a smaller scale (the subtraction pass in `aesthetic-craft.md`).
9. **Typography-character test.** Set the headline in the project's face next to the same headline in a neutral system face. Is there a difference you chose? *Failure:* none, or the display face was picked because it was popular. *Fix:* choose a face for the voice you wrote down, and use it with intent (scale, tracking, weight).
10. **Cross-product diversity test.** Put this design beside your last two unrelated designs. Do they share layout, palette logic, type and motion? *Failure:* they look like siblings. *Fix:* change at least the structure and the medium, not just the colours.

## Weak decisions and better ones

| Product | Weak (default) | Better (product-specific) |
|---|---|---|
| Children's reading app | Purple gradient, glass cards, a robot mascot with a speech bubble | Warm paper-and-thread art, a tailorbird that sews progress into a nest, large type in both scripts, no scores |
| Finance app | A dark dashboard with neon charts and a rocket icon | Calm neutrals, tabular numerals, every number opens its source, plain-language fees, no celebration on balances |
| Developer tool | Hero with floating panels and an "AI-powered" badge | A monospace-led single column, exact error messages, command bar, no entrance animation |
| Meditation app | Stock mountain photo, glow orbs, a streak counter | Slow type-led screens, a handmade soundscape the user controls, a session that ends on its own |
| Editorial site | Three-column card grid for articles | A strong measure, an oversized serif for the lead story, margin notes, a reading progress hairline |
| Ecommerce (handmade ceramics) | Generic product grid with white cards | Art-directed photography showing scale and glaze, maker notes beside each piece, true stock and shipping up front |
| Enterprise dashboard | Twelve equal KPI cards | Three questions answered in order: what needs attention, what is trending, detail on demand, with tables people can scan |

## Measurable help

If `frontend-design` is available, its lint (`slop_lint.py`) catches several of these defaults mechanically in HTML and CSS; run it, then judge the rest yourself. This skill's `python scripts/token_drift.py` finds colours and fonts that bypass your tokens, and `python scripts/contrast_check.py` catches readability failures. None of them measures originality or emotional fit. Those are judgement calls, ideally tested with real people.

## Running the audit

Run the diagnostics on the concept before you commit, on the pilot screen, and on the finished product. Record each as pass, fail with the correction, or not applicable (a product that is deliberately plain can pass diagnostic 3 by being plain on purpose and excellent in craft). Correct only what a diagnostic actually failed, and stop. Do not keep adding flourish to escape the generic; the cure is a better idea or more restraint, not more ornament.
