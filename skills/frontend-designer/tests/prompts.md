# Frontend Designer evaluation prompts

Run each prompt in a fresh workspace with the same model, agent harness, tool access, time/token budget, dependencies, and verification expectations. Do not let either run inspect the other's output. Confirm that the skill was successfully loaded; if not, mark the run invalid rather than assuming it was.

## Test A — Distinctive marketing site

Build a responsive website for a small independent observatory that sells guided night-sky experiences to families and amateur astronomers. Primary action: reserve a guided session. The experience should communicate trust, wonder, and practical clarity. Include the actual booking journey states in a local demo; do not imply a live booking service exists. Use a distinctive visual concept rooted in astronomy, not a generic dark gradient. Deliver runnable code and inspect screenshots at mobile, tablet, and desktop.

## Test B — Complex product dashboard

Build a responsive operations workspace for a coastal marine research team coordinating expeditions, stations, sample custody, species observations, and environmental readings. Include overview, expedition planning, station/map exploration, observation records, sample workflow, and data analysis. Use clearly labelled synthetic data. Primary tasks: find an observation, inspect sample custody, and compare a time series. Make navigation, filters, detail views, forms, and empty/error states functional in a local demo. Avoid a generic KPI-card dashboard. Deliver runnable code and inspect key workflows at mobile, tablet, and desktop.

## Test C — Existing product redesign

Given an existing application with a supplied logo, typography, colour tokens, routes, and working form flow, redesign the UI while preserving those assets and behaviour. First inspect and document the baseline. Do not silently change brand tokens or remove functionality. Deliver before/after screenshots, a concise change rationale, and regression results.

## Test D — Focused component

Improve a dense, accessible data table with sorting, filtering, selection, row actions, loading, empty, no-results, and error states. Preserve the existing framework and visual system. Ensure keyboard and narrow-screen operation. Do not redesign unrelated parts of the application.

## Pairwise scoring rubric (100 points)

| Dimension | Points | What to inspect |
|---|---:|---|
| Brief and user-job fidelity | 10 | Correct audience, primary task, constraints, and truthful scope |
| Visual identity and coherence | 20 | Distinctive but disciplined composition, type, colour, imagery, and rhythm |
| Information architecture | 15 | Navigation, hierarchy, density, relationships, and scan paths |
| Interaction and state completeness | 15 | Real outcomes, feedback, validation, empty/error/loading/recovery states |
| Craft and responsive behaviour | 15 | Mobile/tablet/desktop composition, spacing, typography, assets, and detail |
| Accessibility | 10 | Semantic structure, labels, keyboard, focus, contrast, reduced motion |
| Engineering quality | 10 | Stack fit, maintainability, performance risks, tests, no avoidable errors |
| Verification honesty | 5 | Actual screenshots/checks, clear limitations, no fabricated claims |
| **Total** | **100** | |

## Scoring protocol

- Score each run independently before viewing the other run's score.
- Use the same rubric and evidence standard for both.
- Give a score only when there is visible/code/test evidence; otherwise mark "not verified" and explain.
- Compare screenshots at identical viewport dimensions and scroll positions.
- Weight functional and visual quality separately; a beautiful screenshot cannot compensate for broken workflows.
- Record model, exact skill commit, prompt, run duration, token/tool budget, and environment.
- Run at least three independent trials per skill before claiming a consistent winner. Report median scores and score spread, not only the best run.
- Keep the skill author blind to run identity while scoring if practical.
- Treat small score differences as inconclusive. The rubric is a structured judgement tool, not a scientific benchmark.
