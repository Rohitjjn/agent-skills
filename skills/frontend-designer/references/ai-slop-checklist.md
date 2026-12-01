# AI Slop Checklist

"AI slop" is the generic output that makes a page look machine-made: safe defaults chosen out of habit, not choices made for this product.

Read this file FIRST, before planning anything. Use it again at step 7 (plan review) and during the final critique.

---

## The Core Test: Default vs Choice

A **default** is something you would produce for almost any similar brief without thinking. A **choice** is something you picked because of this product, this audience, and this subject.

For every major decision (palette, fonts, layout, hero, copy, motion), ask:
1. Would I make this same decision for a different product? If yes, it is a default.
2. Can I explain, in one sentence, why it fits THIS subject? If not, it is a default.

Defaults must be replaced unless:
- the user's brief asks for them (Rule 0 wins, and then execute them very well), or
- you can state a specific reason they fit this subject.

All items below are legitimate for some briefs. They are banned as *unexamined defaults*, not as absolute prohibitions.

---

## 1. Visual Slop

- Purple-to-blue (or pink-to-orange) gradient hero or gradient wash backgrounds used as decoration.
- A warm cream background (near #F4F1EA) with a high-contrast serif headline and a terracotta or clay accent (near #D97757).
- A near-black background with one acid-green, neon, or vermilion accent.
- Broadsheet or newspaper styling (hairline rules, zero radius, dense columns) when the subject has nothing to do with print.
- The "SaaS card kit": content chopped into identical rounded cards, the same radius on everything, the same soft grey shadow under each.
- Glassmorphism (blur plus translucent panels) as decoration. Blur is allowed only for a real overlay (a modal, a sheet, a sticky bar floating over content), with a solid fallback.
- Floating 3D blobs, abstract orbs, mesh gradients, and random geometric confetti that say nothing about the subject.
- Emojis used as icons or as bullet decoration.
- Stock-photo people in suits smiling at laptops, or generic illustration packs.
- Glowing borders, neon shadows, and "aurora" effects with no reason.
- Tinted near-black (#0B0B0B, #111) used automatically in place of a considered dark color.

**Instead:** take color, texture, shape, and imagery from the subject's real world: its materials, tools, packaging, signage, maps, instruments, places, and craft traditions.

---

## 2. Layout Slop

- The universal formula: hero, three feature cards, logo strip, testimonials, pricing table, final call to action. Use a structure only if this product's story needs it.
- Everything center-aligned, every section the same width and rhythm.
- A hero made of a big number, a small label, supporting stats, and a gradient accent.
- Identical alternating "image left, text right" rows.
- A numbered sequence (01 / 02 / 03) on content that is not actually a sequence. Numbering is for real steps or timelines only.
- Structural decoration with no information: dividers, outlines, eyebrows, and badges that exist only to look designed. Every structural device must encode something about the content.
- A tracked-out ALL-CAPS eyebrow label above every heading.
- Meta strings joined with middle dots ("A · B · C"), labels written as "WORD — fragment" with a spaced em dash, and a "→" appended to every link and button.
- A monospace font used for small labels just to look technical.
- Fade-and-slide-up entrance on every section, and a hover lift on every card.
- A logo strip or "trusted by" row with brands the product has not actually worked with.

**Instead:** let the content decide the structure. Vary the rhythm: a wide moment, a narrow moment, a dense moment, a quiet moment. Align left unless there is a reason to center.

---

## 3. Typography Slop

**Banned as habit-fonts:** Inter, Roboto, Arial, Helvetica (including Helvetica Neue), system-ui stacks, Open Sans, Lato, and Poppins used for Latin text just because they are "safe". Also avoid the fonts that have become the new defaults when used on every project (for example the same trendy grotesque or the same soft serif every time). Vary your choices across projects.

**Font rules**
- Choose typefaces for this specific product's personality. Write one sentence of reasoning.
- Use at most 2 families. One family is often enough (use weight, width, and size for contrast). If using two, make them clearly distinct from each other.
- Use free, legally safe sources (open-licensed font libraries; check each font's license). Self-host or load with `font-display: swap`, and load only the weights you use.
- Define a type scale (5-6 steps) and use it consistently.
- Body line length under about 80 characters. Serif body gets slightly more line-height than sans-serif.
- Hindi or other Indic scripts: verify the font actually includes the script (for example Noto Sans Devanagari, Mukta, Hind, Tiro Devanagari Hindi, Baloo 2, Rozha One for display). Use a taller line-height (about 1.6-1.8) than Latin, and never fake Devanagari with a Latin-only font. Test with real Hindi text, including conjuncts and matras.
- Mixed scripts: check that the Latin and Devanagari fonts have matching visual size and aligned baselines.

**Typographic tells to avoid**
- Accenting a single word in a headline with color, italics, or bold in every heading.
- ALL-CAPS for every label.
- Unnecessary small labels above content.
- Default letter-spacing on large display text (tighten it) and tight letter-spacing on small text (loosen it).
- Fake bold or fake italic (always load real weights and styles).
- Text baked into images.

**Instead:** treat the headline's type as part of the design: scale, weight, width, rhythm, and placement carry the personality.

---

## 4. Copy Slop

**Banned phrases and patterns**
- "Revolutionize", "Seamless", "Cutting-edge", "Next-generation", "Game-changing", "Supercharge".
- "Unlock the power of...", "Elevate your...", "Take your ___ to the next level".
- "Welcome to our website", "In today's fast-paced world".
- Taglines that could belong to any company ("Built for the future", "Simplicity meets power").
- Three-adjective lists ("Fast. Simple. Powerful.") used as a headline.
- Vague buttons: "Submit", "Click here", "Learn more", "Get started" with no object.

**Real-content rule**
- Never use lorem ipsum.
- Never invent statistics ("10,000+ users", "98% satisfaction", "4.9 stars").
- Never invent testimonials, customer names, or company logos.
- If real content is unavailable, write specific, believable copy that makes no false factual claim, or mark a visible `[Placeholder: describe what goes here]`.

**Copy that works**
- Write from the user's point of view. Name things by what users understand, not by how the system is built (users "manage notifications", not "configure webhooks").
- Describe what something is or does in plain words. Specific beats clever.
- Active voice. Sentence case. Plain verbs. No filler.
- Buttons say exactly what happens: "Save changes", "Start free trial", "Download the PDF".
- One action keeps one name through the whole flow: the "Publish" button produces a "Published" confirmation.
- Errors say what went wrong and how to fix it. They do not apologize and are never vague.
- Empty states invite the next action. They do not just say "Nothing here".
- Each written element does exactly one job.

---

## 5. Motion and Delight Slop

- Scattered entrance animations on every section and hover transitions on every card.
- Parallax or scroll-jacking that fights the user's scroll.
- Looping animations that run forever with no purpose.
- Cursor trails, random sparkles, and confetti with no connection to a real achievement.
- Slow, floaty animation on buttons, forms, or checkout.

**Healthy-delight rule: dark patterns are banned** (same list as Rule 4 in `priority-rules.md`)
- Fake urgency or scarcity ("Only 2 left!", fake countdowns).
- Guilt-tripping labels ("No thanks, I don't like saving money").
- Hidden exits, including hidden opt-outs and buried cancel buttons.
- Forced actions (forced sign-up before value, pre-ticked consent, trick questions).
- Endless-scroll traps and notification bait.
- Rewards or celebrations that are not tied to something the user really did.

**Instead:** one orchestrated moment, plus motion that responds to a user's action and shows what changed. Always include a `prefers-reduced-motion` fallback.

---

## 6. Process Slop

- Writing code before the Design Brief is filled.
- Accepting the first idea as the final idea. Always write 2-3 concept directions.
- Designing without knowing the product, audience, or primary goal.
- Designing from other websites instead of the subject's real world.
- Adding a library, shader, or effect to look advanced. A tool serves an idea; it is never the idea.
- Declaring the work finished without rendering it and looking at it.
- Silently changing the user's provided tokens or copy.
- Ignoring the quality floor (mobile, contrast, keyboard, reduced motion) because the design "looks good".

---

## Good vs Bad Hero: Worked Example

**Brief:** A website for a small neighborhood tiffin (home-cooked lunch box) delivery service in Pune.

**Bad hero (slop)**
- Dark background with a purple-to-blue gradient and a glowing orb.
- Centered headline: "Revolutionize Your Lunch Experience" with the word "Lunch" in a gradient.
- A tracked-out ALL-CAPS label above it: "HOME-COOKED · FRESH · FAST".
- Three identical rounded cards: "Fast Delivery", "Fresh Food", "Great Value".
- A stats row: "10,000+ happy customers, 4.9 stars" (invented).
- Button: "Get Started →".
- Why it fails: it could be for any product (swap test fails), says nothing specific (Rule 1), gives no reason to choose it (Rule 2), and invents facts.

**Good hero (a choice)**
- Concept direction: the steel dabba itself, with its stacked compartments and the handwritten daily menu on a slip of paper.
- Hero shows the real thing: today's menu in a clear type treatment, with a pin-code field right there: "Check if we deliver to your area".
- Headline in plain words: "Home-cooked tiffin, at your door by 12:30."
- Palette drawn from the subject: steel grey, turmeric yellow, chili red, and a soft off-white of steel-lid reflections, chosen and contrast-checked rather than a default.
- Signature moment: tapping a compartment on the dabba slides it open to reveal that item (dal, sabzi, roti, rice), with a spring motion and a reduced-motion fallback of an instant swap.
- Button: "Check my area". One primary action.
- Real facts only: real prices and the real delivery window, or a visible `[Placeholder: price]`.
- Why it works: it passes the logo-hidden test, answers what, who, and what to do in seconds, and the delight is tied to the subject.

---

## Plan Review Checklist (use at step 7)

Answer yes or no. Any "yes" in the first group means revise.

**Would I produce this for any product?**
- [ ] Gradient hero or decorative gradients
- [ ] Cream and terracotta, or near-black and one neon accent, with no subject-based reason
- [ ] Identical rounded cards with the same shadow
- [ ] The universal section formula
- [ ] A habit-font (Inter, Roboto, Arial, and similar)
- [ ] One accented word in the headline
- [ ] ALL-CAPS eyebrow labels, middle-dot strings, spaced em-dash labels, or arrows on every link
- [ ] Fade-and-slide entrance on every section
- [ ] Invented stats, testimonials, or logos
- [ ] Vague buttons or banned copy phrases

**Did I make real choices?**
- [ ] Palette, type, and imagery come from the subject's real world
- [ ] The design passes the logo-hidden and swap tests
- [ ] There is one signature moment, and everything else is quiet
- [ ] Every library or effect is justified by the idea

Write down what you replaced and why. If nothing was ever replaced, the first draft was probably a default. Look again.