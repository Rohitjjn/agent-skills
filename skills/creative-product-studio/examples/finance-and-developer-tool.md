# Worked examples: where restraint wins

Two illustrative briefs in which the strongest creative answer is a quiet one. Both are invented.

## A. Premium wealth overview

**Request:** "Design the client view for our family-office app. It should feel premium."

**Questions asked (two).** Which single question do clients open it to answer (what changed, what do I own, am I on track)? Is there an existing identity to respect? Reply: "What changed since last month. Keep our navy and our wordmark."

**Route:** FRONTEND and DESIGN, autonomy GUIDED (brand kept), depth PREMIUM. Archetype: financial product: very high trust, tabular figures, plain language, restrained motion.

**Concepts weighed:** an editorial ledger (chosen), an instrument panel (too busy for the audience), a private library (metaphor adds little to numbers).

**Thesis:** every number can explain itself.

**Decisions that follow**
- A serif for headings and the month's narrative; a sans with tabular lining figures for all amounts.
- The home screen is one sentence ("Up 1.8 percent since last month, mostly from equities"), one chart, one list of movements. No card wall.
- Any figure opens its source, as-of time, currency and calculation.
- The existing navy is the only strong colour; gains and losses use a sign, a word and a muted tone, never colour alone.
- Motion: a 150 ms fade for drill-downs. Nothing celebrates.

**Trust gates:** totals reconcile with line items; rounding rules stated; time zone and as-of time visible; stale data labelled; keyboard and screen-reader pass on the figure drill-down; every amount from one formatting function.

**Omitted on purpose:** mascot, gamification, confetti, neon dark dashboard, marketing copy, live tickers. **Would revisit:** a second chart type only if users ask to compare periods.

## B. A JSON explorer for developers

**Request:** "Build me a small web tool where I can paste JSON and explore it. Make it feel good to use."

**Questions asked (three):** data source, what matters most, who else uses it (dialogue 2 in `references/question-bank.md`). Reply: "Pasted and files, speed and keyboard, just me." No mood or colour question; those are the studio's call.

**Route:** FRONTEND, autonomy CREATIVE, depth STANDARD. Archetype: developer tool.

**Thesis:** nothing sits between you and the data.

**Decisions**
- One column for input, one tree for output, a command bar (open, search, copy path). Keyboard map visible on `?`.
- Monospace throughout, one accent used only for the current selection; dark and light follow the system.
- Errors quote the exact position and the offending characters, and offer to jump there.
- Everything runs in the browser; a footer states that nothing is uploaded, and it is true (checked in the network panel).
- No entrance animation, no onboarding modal, no illustrations.

**Signature:** typing `/` filters the tree live by key or value and keeps the matched path visible. That is the whole delight.

**Technical scope:** frontend implementation in plain HTML, CSS and JavaScript; a virtualised list only if a large-file test shows it is needed, not by default. **Gates:** keyboard-only completes open, search and copy path; a 50 MB file does not freeze the tab (or the limit is stated); no network requests while working; 200 percent zoom without loss.

## What the pair shows

Both refuse decoration for different reasons. The finance product earns trust through legibility and traceability; the developer tool earns affection through speed and exactness. Neither needs a mascot, gradient or world, and each still has a recognisable idea you can state in a sentence.
