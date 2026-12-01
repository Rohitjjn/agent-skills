# Design Brief

Fill every section BEFORE writing UI code. Keep answers short and specific. Write "N/A" only when a section truly does not apply (for example, in Single component mode). Never leave a blank.

---

## 0. Mode and Inputs (Rule 0)

- **Mode:** New build / Redesign / Single component
- **User's explicit requests and constraints:** (quote their words)
- **Design input received:** design.md / design tokens / brand assets / none
- **If none:** 5 palettes proposed? yes / no. Palette approved by user: (name) / pending
- **Flags raised about user input** (contrast problems, clutter, etc.), with the fix suggested:

---

## 1. Basics

- **Product or subject (one line):**
- **Audience** (who they are, age range, context, device they will mostly use):
- **Primary goal of this page or screen (only one):**
- **Subject's real world** (3-5 materials, objects, places, vocabulary, or cultural references this product lives in):
- **Language(s) of the interface** (if Hindi or another Indic script is used, note it for font and line-height checks):
- **Assumptions made** (anything the user did not confirm):

---

## 2. Gate 1: 5-Second Clarity (Rule 1)

- **What it is (plain words):**
- **Who it is for:**
- **Primary action and exact button label:**
- **What the hero shows** (the real thing the visitor came for):
- **Headline draft** (states what the product does, not a slogan):
- **Pass check:** All three answers (what, who, what to do) visible in the first viewport at 375px and 1280px, and still clear with effects off? yes / no

---

## 3. Gate 2: Reason to Visit (Rule 2)

- **2-3 real alternatives** the visitor might use instead:
- **"Unlike ___, this ___ for ___."**
- **Where this reason appears on the page** (must be in or near the hero):
- **Proof of the reason** (a specific feature, number, or fact that is real, not invented):
- **Return trigger** (why someone comes back):

---

## 4. Gate 3: Uniqueness (Rule 3)

- **Identity in one sentence:**
- **Distinct in which areas** (at least 2): Visual / Interaction / Voice
  - Visual idea:
  - Interaction idea:
  - Voice idea (tone and sample line):
- **Logo-hidden test:** Would a competitor's name look out of place on this design? yes / no. If no, what changes:
- **Swap test:** Would the layout break if another industry's copy replaced the text? yes / no. If no, what changes:

---

## 5. Concept Directions

Write 2-3 one-line directions, each rooted in the subject's real world (not in web templates). Then choose one.

1. **Direction A:**
2. **Direction B:**
3. **Direction C:**

- **Chosen:**
- **Why it beats the others:**

---

## 6. Gate 4: Delight (Rule 4)

Choose 2-3 healthy moments. Mark one as the signature moment.

| # | Moment | Trigger | Why the user will like it | Reduced-motion fallback |
|---|---|---|---|---|
| 1 (signature) | | | | |
| 2 | | | | |
| 3 (optional) | | | | |

- **Blocks the main task?** Must be "no" for every moment.
- **Dark patterns present?** Must be "none" (no fake urgency, guilt labels, hidden exits, forced actions, endless-scroll traps, or unearned rewards).
- **Only one non-user-triggered motion moment?** yes / no

---

## 7. Craft Principles Chosen

Pick 3-4 from `craft-principles.md` (1-2 in Single component mode).

- **Chosen principles and reason:**
- **Not chosen and why:**

---

## 8. Creative Text Layout Decision

- **Is `@chenglou/pretext` needed?** yes / no
- **If yes:** which idea needs it (shape-wrapping text, streaming chat, canvas kinetic type, multilingual layout), and what would weaken if it were removed:
- **If no:** state "plain CSS is enough" and why:
- **Fallback if it fails or on small screens:**

---

## 9. Design Tokens

All values become CSS variables on `:root`.

**Colors** (4-6 named hex values, with role):

| Variable | Name | Hex | Role |
|---|---|---|---|
| `--color-bg` | | | page background |
| `--color-text` | | | body text |
| `--color-primary` | | | main action |
| `--color-accent` | | | one small highlight (optional second accent) |
| `--color-surface` | | | raised or secondary areas |
| `--color-muted` | | | secondary text, borders |

- **Contrast check** (body text on background, button text on primary): ratios and pass or fail for WCAG AA:

**Type**

| Role | Family | Weight / width | Size and line-height |
|---|---|---|---|
| Display / headlines | | | |
| Body | | | |

- Maximum 2 families. No default families chosen out of habit. Source (free font library) and Devanagari support checked if needed:
- **Type scale** (5-6 steps):
- **Body line length** (under about 80 characters):

**Spacing and shape**
- **Spacing scale:**
- **Radius logic** (tied to hierarchy, nested radius = outer minus padding):

---

## 10. Layout Plan

- **Layout concept in one or two sentences:**
- **Alignment** (left / centered / mixed) and why:
- **Wireframe (ASCII), mobile and desktop:**

- **Section list** (each section with the one job it does):
- **Real content ready?** Headline, supporting copy, button labels, and any data are specific and not invented. Placeholders marked as `[Placeholder: ...]`:

---

## 11. Slop Check

This is pass 2 of step 7 (plan review). Compare the plan against the Plan Review Checklist in `ai-slop-checklist.md` and against `priority-rules.md` (Rules 0-5).

- **Items from the banned list that appeared in my first plan:**
- **What I changed and why:**
- **Does any part read like a template I would produce for a different product?** yes / no. If yes, what was revised:

---

## 12. Quality Floor Plan (Rule 5)

Confirm the build will include:
- [ ] Responsive from 375px up, no horizontal scroll
- [ ] WCAG AA contrast (4.5:1 body text, 3:1 large text and UI parts), computed with the helper in `design-input-and-palettes.md`
- [ ] Visible keyboard focus on all interactive elements
- [ ] Touch targets at least 44x44px
- [ ] `prefers-reduced-motion` handled
- [ ] Semantic HTML (landmarks, one h1, ordered headings, labels, alt text)
- [ ] At most 2 font families, images with dimensions set
- [ ] Clean CSS selector specificity (no section and component rules cancelling each other)

---

## 13. Ready to Build?

- [ ] Sections 0-12 are filled
- [ ] User approved the palette (if Case B) or tokens are loaded (if Case A)
- [ ] No unresolved questions for the user

Only when every box is checked, start writing code.