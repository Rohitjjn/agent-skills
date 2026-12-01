# Craft Principles

These five principles describe HOW to build. The priority rules describe WHAT the design must achieve.

Pick the 3-4 principles that best fit this product and write down which ones you chose and why. Do not apply all five mechanically. Apply the principles themselves, never the look of any other product. If your result resembles a well-known brand's interface, you copied the surface and missed the principle.

---

## How the principles serve the priority rules

| Priority rule | Principles that help most |
|---|---|
| Rule 1: 5-Second Clarity | Subtract First, Content is the Hero |
| Rule 3: Uniqueness | Type and Space over Boxes |
| Rule 4: Delight | Natural Motion, Hidden Details |
| Rule 5: Quality Floor | Natural Motion (with reduced-motion fallback), Hidden Details |

---

## 1. Subtract First

**Principle:** Add nothing unless it solves a real problem for the user. When a screen feels busy, remove before you restyle.

**How to apply on the web**
- One primary action per screen. Secondary actions look clearly secondary.
- For every element ask: "What breaks for the user if this is removed?" If the answer is "nothing", remove it.
- Cut decorative borders, dividers, badges, icons, and gradients that carry no information.
- Limit navigation to what the visitor needs for this page's job.
- Prefer one strong element over three weak ones.

**Wrong way**
- Removing things users need: labels on icon-only buttons, form field labels, visible focus states, error explanations.
- Subtracting so much that the page loses its identity (this conflicts with Rule 3). Remove clutter, not character.

**Exception:** The signature moment and the 2-3 delight moments are the places where adding is allowed. Subtraction applies to chrome, not to the idea.

---

## 2. Content is the Hero

**Principle:** The user's content (the product, photo, text, data, or video) is what the page is about. Navigation, toolbars, and controls stay quiet so the content leads.

**How to apply on the web**
- Show the real thing in the hero: the product in use, a live demo, a real result. Avoid abstract blobs or stock imagery that stands in for it.
- Let media go full-bleed or large when it is the point.
- Keep navigation visually light. On reading-heavy pages, let it shrink or tuck away while scrolling, and make it easy to bring back.
- Controls use the lowest visual weight that is still clearly usable.
- Give content the most contrast, size, and space on the page.

**Wrong way**
- Hiding navigation so well that users get lost.
- A huge decorative hero that pushes the real content below the fold.
- Content boxed in by heavy frames, shadows, or ornaments.

---

## 3. Type and Space over Boxes

**Principle:** Create hierarchy and grouping with type size, weight, color, and whitespace, not by wrapping everything in boxes and lines.

**How to apply on the web**
- Define a clear type scale (for example 5-6 steps) with intentional sizes, weights, and line-heights. Use it consistently.
- Group related items by proximity: less space inside a group than between groups.
- Use a border or background only when it encodes meaning (a selected state, an interactive surface, a distinct layer), never as default decoration.
- Typography carries personality. Choose typefaces for this specific product, not the default fonts you would use anywhere (see font rules in `ai-slop-checklist.md`).
- Body text: line length under about 80 characters, line-height around 1.5-1.7 (more for serif and for Devanagari), left-aligned for long reading.
- Use `text-wrap: balance` on headlines and `text-wrap: pretty` on paragraphs where supported (not on text that Pretext measures).
- Make the headline's type treatment part of the design: scale, weight, width, spacing, and layout, not just a neutral container for words.

**Wrong way**
- Chopping content into identical rounded cards with identical shadows.
- Whitespace so extreme that the 5-second test fails or content feels lost.
- Emphasizing a single word in every headline with color or italics (a common generated-page tell).
- Using ALL CAPS micro-labels above every heading.

---

## 4. Natural Motion

**Principle:** Movement should feel like real objects: it accelerates and settles, responds to the speed of the user's hand, and starts the instant the user acts. Motion explains what changed. It is not decoration.

**How to apply on the web**
- Respond to input within 100 ms: pressed states, toggles, drags, and form feedback appear immediately.
- Use spring-like or custom easing for gestures and movable elements instead of default `ease` or `linear`. A spring can be approximated with a CSS `linear()` easing or a small spring function in JS.
- Keep animations interruptible: if the user acts again mid-animation, the element redirects smoothly instead of finishing first.
- Match animation duration to distance and importance: small feedback 100-200 ms, panels and sheets 250-400 ms. Avoid anything over 600 ms for UI feedback.
- Animate `transform` and `opacity` for smoothness. Avoid animating layout properties (width, height, top, left) in loops.
- Non-user-triggered motion is limited to one orchestrated moment, such as a single page-load sequence. No staggered fade-and-slide on every section, and no hover transitions on every card.
- Direct manipulation (drag, scrub, pinch, swipe) is worth adding when it makes the product easier to understand or more fun to use.

**Always (Rule 5)**
- Respect `prefers-reduced-motion`: replace movement with instant state changes or a simple fade, and still show what changed.
- Motion must never delay the main task or hide the headline.

**Wrong way**
- Slow, floaty animations on buttons and forms.
- Parallax or scroll-jacking that fights the user's scroll.
- Loops that run forever without purpose.

---

## 5. Hidden Details

**Principle:** The small things most users never consciously notice are what make a product feel finished and trustworthy. Craft them with the same care as the hero.

**How to apply on the web**
- **Alignment:** optically align icons and text, and align baselines across mixed fonts or scripts.
- **Numbers:** use tabular figures (`font-variant-numeric: tabular-nums`) for prices, tables, counters, and timers so digits do not jump.
- **Typography details:** real quotes, proper dashes, non-breaking spaces where a line break would hurt, correct hyphenation.
- **States:** design every state, not only the happy path: hover, focus, active, disabled, loading, empty, error, success. Empty states give a clear next action. Error states explain what went wrong and how to fix it, without apologizing or being vague.
- **Page details:** a meaningful tab title, a favicon that matches the identity, a themed `meta theme-color`, styled text selection, and a considered 404 page.
- **Forms:** correct input types, helpful `autocomplete`, inline validation that appears at the right moment.
- **One "alive" detail:** a small element that quietly reflects the real world or the user (live time, current status, the user's own name or progress). Choose one that fits the subject, and make it meaningful, not gimmicky.
- **Consistency:** one radius logic tied to hierarchy (nested radius = outer radius minus padding), one spacing scale, one icon style, one name for each action throughout the flow ("Publish" button leads to a "Published" confirmation).

**Wrong way**
- Polishing hidden details while the 5-second test still fails. Fix the priority rules first.
- Adding a gimmick (a cursor trail, random sparkles) and calling it a detail. A detail should have a reason.

---

## Selection Guide

| If the product is... | Lean on |
|---|---|
| A tool people use daily (dashboard, editor, planner) | Subtract First, Natural Motion, Hidden Details |
| A reading or learning experience | Content is the Hero, Type and Space over Boxes |
| A portfolio, brand, or campaign site | Type and Space over Boxes, Hidden Details, one signature moment |
| A store or catalog | Content is the Hero, Subtract First |
| A playful or creative app | Natural Motion, Hidden Details |

Record your choice in the Design Brief, for example: "Principles used: 1, 3, 5. Reason: a calm planner where clarity and small details build trust."

---

## Final Reminder

- These are principles, not a style. Two designs can follow the same principles and look completely different.
- When a principle conflicts with a priority rule, the priority rule wins.