# Worked examples: art direction with a point of view, and progress without pressure

Both briefs are invented. Do not reuse their looks.

## A. An online exhibition about visible mending

**Request:** "Make an online exhibition about the craft of visible mending. Something memorable, not a template."

**Questions asked (two):** what is there to show (essays, interviews, photographs of the user's own, none)? Who is it for (curious public, craft community)? Reply: "Ten essays and our own close-up photos. Curious public."

**Route:** DESIGN and FRONTEND, autonomy STUDIO, depth SIGNATURE. Archetype: editorial, with a touch of immersive.

**Directions weighed:** a stitched atlas (map of repairs), a mender's workbench (objects laid out), a quiet catalogue (restrained). Chosen: the workbench, borrowing the catalogue's calm text pages.

**Thesis:** every repair is visible.

**Art direction and signature**
- Photographs art-directed per breakpoint, shown large, with the thread colour of each repair picked up as that essay's accent.
- A large text serif for essays; margin notes that open beside the paragraph they annotate.
- Signature motion, in one place only: on the opening page a single repair "stitches closed" as the reader scrolls past. Elsewhere, pages are still.
- Links are underlined with a running stitch drawn in CSS.

**Motion and access:** native scrolling, no hijacking; with reduced motion the repair is shown finished with a caption; no autoplaying sound; all essays readable without JavaScript.

**Scope:** static site, no framework, images in modern formats with fallbacks. **Gates:** measure under 75 characters; images carry real alt text describing the repair; works at 320 px and 200 percent zoom; page weight stated per essay; rights to every photograph confirmed by the user.

**Omitted:** parallax on every section, a mascot, a cookie-banner-driven newsletter popup, a "trending" feed.

## B. A habit app that does not make bad weeks feel like failure

**Request:** "I want a habit tracker that doesn't make me feel terrible when I miss days."

**Questions asked (two):** how many habits and what kind; reminders or none. Reply: "Three or four small ones. Reminders I choose."

**Route:** DISCOVER, CONCEPT, BUILD; autonomy CREATIVE; depth PREMIUM. Archetypes: productivity and wellbeing.

**Concepts weighed:** a sky journal (chosen), a garden (the category's cliché), a quiet editorial log (kept as the fallback layout).

**Thesis:** a bad week is weather, not failure.

**Translations**
- Each day is a patch of sky; effort changes its light; a rest day is a clear sky, not a gap.
- The week is a horizon, the month a band of skies. No streak numbers anywhere.
- Marking effort offers three honest sizes (a little, some, a lot); none is wrong.
- Motion: a slow colour shift when marking; nothing bounces.
- Return after three weeks: "Good to see you. Want to start with one small thing?" and the past is intact.

**Engagement rules:** reminders only at times the person picks, off in one tap; no loss messages; pause any habit; export and delete from the first version.

**Character:** none. A companion would add pressure the person asked to avoid.

**Scope:** local-first web app; data stays on the device; accounts and sync are later and would need their own decision. **Gates:** keyboard and screen-reader mark a day; colour is paired with a label (the sky's light is described in text); reduced motion; data survives reload; export verified.

**Unverified:** whether people find the sky metaphor clear; test with five users asking them to explain yesterday's sky.
