# Design Input and Palettes

This file runs at step 3 of the workflow. It decides where the visual foundation (colors, type, spacing, shape) comes from:

- **Case A:** the user provided a `design.md`, design tokens, or brand assets. Use them.
- **Case B:** the user provided nothing. Propose 5 named palettes, recommend one, and wait for approval.

Do not start the Design Brief's token section (section 9) or write any UI code until this step is resolved.

---

## Detect What the User Gave

Look in the user's message, attached files, and the project folder for any of these:

- `design.md`, `DESIGN.md`, `brand.md`, or a style guide in prose
- Design tokens: JSON (including W3C-format or design-tool-exported token files), YAML, or a tokens table
- CSS variables or a stylesheet with a `:root` block
- A Tailwind config (`tailwind.config.*`) or a theme file
- Brand assets: logo files, brand color lists, font names, a PDF brand guide
- A reference screenshot or link the user says to match

Decision:
- Anything above found: **Case A**.
- Only a vague hint ("make it modern", "I like blue"): treat it as a mood hint and go to **Case B**, using the hint to guide the palettes.
- Nothing: **Case B**.
- Unsure whether something counts: ask one short question.

---

## Case A: The User Provided Design Input

### A1. Read everything first
Read the full file before designing. A `design.md` often contains more than tokens: usage rules ("never place the accent on the dark surface"), voice and tone, spacing logic, do and don't lists. All of it is part of the brief and carries Rule 0 authority.

### A2. Map to CSS variables
Convert every provided value into CSS variables on `:root`. Keep the user's names where they exist. Add the standard names from the Design Brief as aliases if needed.

| Provided as | Map to |
|---|---|
| Color tokens | `--color-bg`, `--color-text`, `--color-primary`, `--color-accent`, `--color-surface`, `--color-muted` (plus any extra the user defined) |
| Font families and weights | `--font-display`, `--font-body`, and weight variables |
| Type scale | `--text-xs` through `--text-3xl` (or the user's own steps) |
| Spacing scale | `--space-1`, `--space-2`, and so on |
| Radius | `--radius-sm`, `--radius-md`, `--radius-lg` |
| Shadows, borders, motion durations or easings | `--shadow-*`, `--border-*`, `--duration-*`, `--ease-*` |

Rules:
- Use the exact hex values, font names, and numbers given. Do not round, "improve", or substitute.
- Never hardcode a token value in component CSS. Always reference the variable.
- If the user gave semantic names (`--brand-ink`), keep those names.

### A3. Fill gaps without overriding
If the input is partial (for example, colors but no fonts), fill only the missing parts:
- Choose the missing parts in the same spirit as what was given, following the font rules in `ai-slop-checklist.md`.
- List what you filled in the Design Brief (section 0) and in your delivery note, so the user can accept or change it.
- Do not invent a dark theme if only a light theme was given. Offer it as a follow-up instead.

### A4. Check, flag, suggest. Never silently change.
Run these checks on the user's tokens:
- Body text on background: at least 4.5:1
- Large text and UI components: at least 3:1
- Button label on primary color: at least 4.5:1
- Primary and accent distinguishable for common color-vision differences, and meaning never carried by color alone
- Fonts: do they include the needed script (for example Devanagari)? Are they legally loadable?

If something fails:
1. Build with the user's values as given.
2. Flag it in one or two sentences: what fails, the measured ratio, and why it matters.
3. Offer a specific fix, such as "Darken `--color-muted` from `#9A9A9A` to `#6B6B6B` to reach 4.5:1 on white. Approve?"
4. Apply the fix only after approval, unless the failure makes core content unreadable. In that case, apply the minimal fix in a clearly named override variable and say so.

### A5. Tokens set the palette. They do not set the whole design.
Provided tokens fix colors, type, spacing, and shape. The priority rules still apply to everything else:
- 5-second clarity, reason to visit, delight, and quality floor all apply as normal.
- Uniqueness (Rule 3) comes from layout, hierarchy, type treatment, interaction, imagery, and copy voice. A common palette is not an excuse for a generic design.
- Principles from `craft-principles.md` apply inside the token system.

---

## Case B: The User Provided Nothing

### B1. Ask only what you need (at most 3 short questions)
Skip any question already answered in the brief.
1. What is the product, and who is it for?
2. What should it feel like in a few words (for example trustworthy, playful, calm, premium, energetic, serious)?
3. Any colors, brands, or looks to avoid or include?

If the user cannot answer, state your assumptions in one line and proceed. Fill Design Brief section 1 (including "subject's real world") first, because the palettes come from it.

### B2. Build the palettes from the subject's real world
Never start from "what palettes look good". Start from the product's world.

1. List 5-8 concrete things from the Design Brief's "subject's real world" (materials, objects, places, packaging, signage, light, seasons, tools).
2. Pull colors from those things. Each palette is anchored in a different source or a different reading of the world.
3. Make sure the set covers real variety, not five shades of one idea.

### B3. The 5 palettes must be clearly different
The five palettes must differ from each other in at least two of these:
- Hue family (not five variations of blue)
- Temperature (warm, cool, neutral)
- Lightness strategy (light-led, dark-led, mid-tone-led)
- Contrast character (soft and tonal, or sharp and punchy)
- Mood

Each palette has a different story. Avoid unexamined defaults: cream with terracotta, near-black with one neon accent, purple-to-blue gradients, and a "safe corporate blue" used without a reason. A default may appear only if you can state why it truly fits this subject.

### B4. Palette format
Present each palette exactly like this:

```
### N. Palette Name
Story: one line on where it comes from in the subject's world.
Mood: two or three words.
Why it fits: one line about this product and audience.

| Role | Hex | Name |
|---|---|---|
| --color-bg | #xxxxxx | ... |
| --color-surface | #xxxxxx | ... |
| --color-text | #xxxxxx | ... |
| --color-muted | #xxxxxx | ... |
| --color-primary | #xxxxxx | ... |
| --color-accent | #xxxxxx | ... |

Contrast: text on bg X:1 (AA pass/fail). Button label on primary X:1 (AA pass/fail).
```

Naming rules:
- Palette names are evocative and specific to the subject, not generic ("Ocean Breeze", "Modern Blue", "Dark Mode" are banned).
- Color names describe the thing they come from ("Turmeric", "Slate Roof", "Chalk Dust").

### B5. Palette rules
- 4-6 named hex values per palette. At most 1-2 accents.
- Every palette must pass WCAG AA for text on background and for button label on primary. Compute the ratios (do not guess). A palette that fails is fixed before presenting.
- Never rely on color alone to communicate state. Plan icons, text, or shape alongside color.
- Include a restrained treatment: one dominant color, one supporting color, one sharp accent. Do not distribute colors evenly.
- Do not use gradients as the default way to add interest. If a palette depends on a gradient, the story must justify it.
- Check that the primary and accent are distinguishable for common color-vision differences.
- If the product serves Hindi or other Indic readers, consider how colors read under bright mobile-outdoor conditions (low-end screens, sunlight). Prefer solid contrast over subtle tonal differences.

### B6. Recommend one
After the five palettes, add:

```
Recommendation: Palette N, "Name".
Reason: two or three sentences tied to the audience, the 5-second clarity goal, and the reason to visit.
Runner-up: Palette M, and when you would choose it instead.
```

The recommendation must be a real opinion, specific to the product. Do not hedge or say "all are good".

### B7. Ask for approval, then stop
End the message with a short, direct question:

> "Which palette should I use? Reply with the number, or tell me what to change (for example, 'Palette 2 but warmer')."

Then **wait**. Do not continue to the Design Brief tokens, concept directions, or code until the user answers.

Handling replies:
- **A number or name:** lock it in. Record it in the Design Brief (section 0) and continue.
- **A change request:** revise only that palette, re-check contrast, show the updated version, and ask for confirmation.
- **"You choose" or "any":** use the recommended palette, say so in one line, and continue.
- **"None of these":** ask one question about what felt wrong, then produce a fresh set of 5 (not edits of the old five).
- **No answer after an unclear reply:** do not guess silently. Ask once more, briefly.

### B8. After approval
- Map the approved palette to CSS variables on `:root`, same as Case A.
- Add semantic colors (success, warning, error) only if the interface needs them, and make them harmonize with the palette and pass contrast.
- Add a dark variant only if requested or clearly needed. Record the decision in the brief.

---

## Contrast Helper

Use this to compute ratios. Do not estimate by eye.

```js
function luminance(hex) {
  const n = hex.replace('#', '');
  const [r, g, b] = [0, 2, 4].map(i => parseInt(n.slice(i, i + 2), 16) / 255)
    .map(c => (c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4)));
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}
function contrast(a, b) {
  const [l1, l2] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return ((l1 + 0.05) / (l2 + 0.05)).toFixed(2);
}
// contrast('#1B1B1B', '#F7F3E8') -> ratio; need >= 4.5 for body text
```

Thresholds: 4.5:1 for body text, 3:1 for large text (about 24px, or 19px bold) and UI components. `scripts/screenshot.mjs` does NOT check contrast, so this helper is the only contrast check; run it on every text and background pair, and on the button label and its background.

---

## Worked Example (format reference only)

**Brief:** A Hindi-first exam preparation app for students preparing for government job exams, used mostly on budget phones.

Subject's real world: OMR sheets, exam hall benches, chalkboards, highlighter pens, pencil shavings, admit-card paper, tea stalls outside coaching centers.

| # | Palette | Story | Mood |
|---|---|---|---|
| 1 | **OMR Sheet** | Faded printed pink-red bubbles on pale paper, with a graphite pencil | Focused, exam-serious |
| 2 | **Pencil Shavings** | Raw-wood tan, graphite grey, and one eraser-pink accent | Hands-on, practice-driven |
| 3 | **Chalk and Slate** | Green-black chalkboard with chalk white and a single chalk-dust blue | Classroom, steady |
| 4 | **Chai Tapri** | Steel tumblers, tea brown, and the green of a roadside shop sign | Warm, friendly, everyday |
| 5 | **Admit Card** | Government form blue-black ink on pale grey-green paper with a rubber-stamp red | Official, trustworthy |

Recommendation (example): Palette 5, "Admit Card", because students already trust this color language, it holds contrast on low-quality screens, and the stamp-red accent gives the primary action instant visibility. Runner-up: Palette 4 if the product wants to feel like a friendly study partner.

(Hex values, roles, and measured contrast ratios are required in the real output, in the format from B4.)

---

## Quick Checklist

- [ ] Detected Case A or Case B correctly
- [ ] Case A: all tokens mapped exactly to CSS variables, nothing silently changed, gaps and flags listed
- [ ] Case B: asked at most 3 short questions, built 5 clearly different palettes from the subject's real world
- [ ] Every palette has a specific name, hex roles, mood, fit reason, and measured contrast
- [ ] One recommendation with a real reason, then waited for approval
- [ ] Approved palette recorded in the Design Brief and mapped to `:root`