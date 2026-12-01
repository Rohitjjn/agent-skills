# Priority Rules

These six rules (numbered 0 to 5) decide what the design must achieve. When two goals conflict, the rule with the lower number wins. Rule 5 is the exception: it is a floor, not a trade-off. It must always pass, whatever else happens.

Use this file in three moments:
1. While filling the Design Brief (answer each rule's question in writing).
2. While reviewing the plan (step 7 of the workflow, pass 2).
3. While scoring the finished build (see `final-critique.md`).

---

## Rule 0: The User's Brief Wins

**Question:** What did the user explicitly ask for or provide?

- Their words, `design.md`, design tokens, brand assets, and stated constraints override every other rule, including the banned-defaults list. If the user asks for a look that is normally a "default" (for example, a dark theme with one bright accent), build it, and do it well.
- Never silently change user-provided tokens, copy, or structure.
- If a user instruction would clearly hurt the user's own goal (for example, body text with 2:1 contrast, or a hero that hides the main action), do not refuse and do not quietly override. Build what was asked, flag the issue in one or two sentences, and offer a specific fix for approval.
- If the brief is silent on an axis (color, type, layout, motion), that axis is yours to design with intention.

---

## Rule 1: 5-Second Clarity

**Question:** Can a first-time visitor tell what this is, who it is for, and what to do next within 3-5 seconds, without scrolling?

**Pass criteria (all must be true):**
- The headline states what the product does in plain words. Clear beats clever.
- The hero shows the thing the visitor came for: the product, a live demo, a search box, a price, a key result.
- There is one primary action, visually dominant, with a label that says exactly what happens ("Start a free trial", not "Get started" or "Submit").
- The three answers (what it is, who it is for, what to do) are visible in the first viewport on both mobile (375px) and desktop (1280px).
- The page still passes this test with all animation and effects turned off.

**Self-test:** Imagine showing the hero screenshot to a stranger for 5 seconds. Write down what they would say this is. If your answer would be vague, fix the hero.

---

## Rule 2: Reason to Visit

**Question:** With thousands of alternatives, why would someone choose this one, and why would they come back?

**Pass criteria:**
- Name 2-3 real alternatives the visitor might use instead (competitors, a spreadsheet, a free tool, doing nothing).
- Complete this sentence in writing: "Unlike ___, this ___ for ___."
- That reason is visible in or near the hero. It is not buried in the footer or an "About" page.
- The reason is specific and provable (speed, price, trust, simplicity, niche focus, community, a unique feature). "Better", "powerful", and "seamless" are not reasons.
- Name one return trigger: something that gives the user a reason to come back (saved progress, fresh content, a habit loop, a result worth revisiting).

---

## Rule 3: Uniqueness

**Question:** If the logo is hidden, would this design still be recognized as belonging to this product, and not to a competitor or any generic template?

**Pass criteria:**
- **Logo-hidden test:** A competitor's name could not be dropped onto this design without it looking out of place.
- **Swap test:** Replacing the text with a different industry's copy would break the design. If it still works, the layout is generic.
- The design is distinct in at least 2 of these 3 areas:
  - **Visual:** palette, typography, imagery, layout structure
  - **Interaction:** how it moves, responds, and is navigated
  - **Voice:** the tone and specificity of the copy
- The visual language comes from the subject's real world (its materials, vocabulary, culture, tools, places), not from a web-design template.
- You can describe the design's identity in one sentence. If you cannot, it does not have one yet.

---

## Rule 4: Delight (2-3 Healthy Moments, One Signature Moment)

**Question:** Which 2-3 moments in this interface will make a user smile, feel rewarded, or want to come back?

**Pass criteria:**
- Choose exactly 2-3 delight moments. For each, write: the moment, its trigger, and why the user will like it.
- Good sources of delight:
  - **Instant feedback:** a satisfying, immediate response to an action
  - **Progress:** a visible sense of moving forward
  - **Ownership:** the user's own name, choices, or content shaping the interface
  - **Surprise:** a small, rare, unexpected touch
  - **Playfulness:** a human moment in an empty state, a success message, or an error page
  - **Try-it-now:** an interactive hero or demo instead of a static picture
- One of the moments should be the page's **signature moment**: the single most memorable thing. Everything else stays quiet.
- Delight never blocks the main task. No animation slows down checkout, forms, search, or reading.
- Non-user-triggered motion is limited to one orchestrated moment (for example, a single page-load sequence). Motion that responds to a user's action is welcome.
- Every animated moment has a `prefers-reduced-motion` fallback that still communicates what changed.

**Banned (dark patterns):** fake urgency or scarcity, guilt-tripping labels, hidden exits (including hidden opt-outs), forced actions, endless-scroll traps, notification bait, and rewards or celebrations that are not tied to something the user really did.

The goal is that users return because it feels good and works well, not because they were tricked.

---

## Rule 5: Quality Floor (Non-Negotiable)

**Question:** Does it work well for everyone, on every device, at a reasonable speed?

This rule is never traded away for style, delight, or technical showpieces. Every item must pass.

- **Responsive:** works from 375px to 1280px and above. No horizontal scrolling at 375px.
- **Contrast:** text meets WCAG AA (4.5:1 for body text, 3:1 for large text and UI components). Compute the ratios with the helper in `design-input-and-palettes.md`; do not guess.
- **Keyboard:** all interactive elements are reachable and show a clearly visible focus state.
- **Touch targets:** at least 44x44px on mobile.
- **Motion:** `prefers-reduced-motion` is respected everywhere.
- **Semantics:** correct HTML structure (landmarks, one `h1`, logical heading order), alt text for meaningful images, labels for form fields, and buttons that are real buttons.
- **Performance:** at most 2 font families, optimized images with dimensions set, no heavy library added unless the idea needs it.
- **Readable text:** body line length under about 80 characters, comfortable line-height, no text baked into images.

---

## After the Rules: Technical Showpieces

Libraries and effects (for example, `@chenglou/pretext`, canvas, WebGL, 3D) come after all of the rules above. They are allowed only when:
1. The concept genuinely needs them (removing them would weaken the idea), and
2. Rules 0-5 are still fully satisfied with them in place.

If an effect hurts clarity (Rule 1) or the quality floor (Rule 5), remove or simplify it.

---

## Conflict Resolution Examples

| Conflict | Winner | Resolution |
|---|---|---|
| A bold animated hero hides the headline for 2 seconds | Rule 1 | Show the headline immediately; animate around it or after it |
| A striking palette gives body text 3:1 contrast | Rule 5 | Adjust the shade until it passes AA, and keep the palette's character |
| The user's tokens use a very common style | Rule 0 | Use the tokens as given; create uniqueness through layout, type treatment, interaction, and copy |
| A delight moment needs a heavy script that slows the page | Rule 5 | Simplify the moment or drop it; pick a lighter one |
| A unique layout makes the main action harder to find | Rule 1 | Move the action forward; keep the unique idea elsewhere |
| A text-wrapping effect looks great but breaks on mobile or in Hindi | Rule 5 | Fall back to a clean CSS layout on small screens; test with real Devanagari text |
| A user asks for a feature that adds clutter | Rule 0 | Build it, then suggest a cleaner placement if it harms clarity |

---

## Scoring Hook

In `final-critique.md`, Rules 1-5 are each scored from 1 to 5. Any score below 4 must be fixed before delivery (for Rule 5, any failing item means a score below 4). Rule 0 is scored as pass/fail: did the build honor everything the user provided?