# Design direction and visual identity

> Adapted and expanded from Anthropic's frontend-design guidance under Apache-2.0. See NOTICE.md.

Use this reference to turn a product brief into a visual identity with a point of view. The target is not novelty for its own sake. It is an interface whose choices are specific, coherent, and useful.

## 1. Start with meaning, not a palette

Write a one-sentence design thesis:

**For [audience] doing [job], this experience should feel [qualities] because [product-specific truth].**

Then identify the evidence behind it:
- what users value or fear in this context;
- the product's material, technical, cultural, or operational world;
- the tone the brand has earned permission to use;
- the environment in which the interface will be seen and used;
- the assets, copy, and existing conventions that must be retained.

Do not derive an aesthetic from stereotypes. "Healthcare means blue", "finance means dark navy", and "luxury means black and gold" are not design strategies.

## 2. Build a visual grammar

Make a small number of related decisions across these dimensions:

| Dimension | Decision to make | Questions |
|---|---|---|
| Composition | Grid, alignment, asymmetry, density, rhythm | Is the experience calm, operational, editorial, exploratory, or immersive? |
| Typography | Typeface character, scale, weight, line length | Does type communicate authority, warmth, precision, speed, or intimacy? |
| Colour | Background, surface, text, border, action, status roles | Does colour clarify hierarchy and state, or merely decorate? |
| Shape and material | Corners, borders, shadows, texture, depth | What physical or conceptual material language is authentic here? |
| Imagery and iconography | Photography, illustration, diagrams, symbols | What must users see to understand, trust, or desire the product? |
| Motion | Timing, transition, feedback, spatial continuity | What change does motion explain? What should stay still? |

Consistency does not mean sameness. A system may use a quiet default surface and one striking editorial composition; it should still share a recognisable logic.

## 3. Make the first viewport earn attention

For a marketing or editorial page, show the most characteristic proof of the product: a product image, a live demonstration, a strong typographic statement, useful data, a compelling story, or a clear action.

For an application, the first viewport should prioritise the primary workspace and next task—not automatically imitate a marketing hero. Show enough context to orient the user, then expose the most useful action or information.

Avoid a reflexive formula of giant headline + three stats + gradient + three cards. It may be right for a specific brief, but it is not a starting template.

## 4. Typography is a system

- Choose typefaces for the product's character, audience, language, and rendering environment. Use one family well or two with clearly distinct roles.
- Establish roles: display, page title, section title, body, supporting text, data/metadata, and controls. Not every role needs a different size or family.
- Use a deliberate scale with visible hierarchy; avoid arbitrary one-off sizes.
- Control line length and line-height. Body text is usually easier to scan around 45–80 characters per line, adjusted for font and viewport.
- Use weight, case, tracking, and colour with restraint. Avoid the habitual isolated italic or bright-colour word in every headline, all-caps micro-labels, and decorative eyebrows.
- Check real glyph coverage, punctuation, numerals, and script shaping. For Indic text, use a font with correct Devanagari glyphs and conjuncts, suitable line-height, and no letter-spacing on the script.
- Load only the weights and subsets that are actually used. Provide sensible system fallbacks.

Typography must serve reading and information hierarchy. A fashionable display face does not excuse poor body readability.

## 5. Colour has roles

Define semantic roles rather than selecting unrelated swatches:
- canvas and elevated surfaces;
- primary and secondary text;
- subtle text and quiet borders;
- primary action and interactive states;
- success, warning, danger, and informational states;
- focus indicators and selected states.

Check contrast against actual rendered surfaces, including hover, disabled, selected, and chart states. Do not use colour as the only signal for status or data categories. Avoid low-contrast grey-on-grey and coloured text on gradients unless measured.

Use as many colours as the product needs, not a fixed token count. A restrained palette is not automatically sophisticated; a rich palette is not automatically noisy.

## 6. Composition and component rhythm

- Create hierarchy before creating boxes. Use position, alignment, spacing, scale, grouping, and contrast.
- Use cards only when content is a genuinely separate object or action. Do not make every section a card.
- Establish consistent spacing and alignment rules; then break them intentionally for emphasis.
- Use borders to separate meaningful regions, not to outline every element.
- Use elevation to communicate layering and overlay relationships, not to give every surface the same shadow.
- Let content determine layout. Dense information needs disciplined rows, columns, and scanning paths; editorial content needs measure and pace.
- Avoid decorative numbering, metadata strings, arrows on every link, and arbitrary monospace labels unless they encode real meaning.

## 7. Image, icon, and asset quality

- Prefer genuine product imagery, real subject-specific photography, authored diagrams, or illustration that explains the product.
- Do not use an unrelated stock image merely to fill an empty hero.
- Keep a consistent crop, lighting, scale, and treatment across related imagery.
- Use an icon set consistently. Do not mix emoji, random line icons, and different stroke weights as if they were one system.
- Ensure icons have accessible names when interactive and are hidden from assistive technology when purely decorative.
- Reserve image dimensions, define useful object-fit behaviour, and provide graceful fallbacks.
- Verify asset sources and licences. Never claim a licence is permissive because a search snippet says so.

## 8. Motion and atmosphere

Motion should explain state, hierarchy, or spatial continuity. A single deliberate entrance or transition is usually stronger than scattered fade-and-slide effects on every section.

Prefer direct response to user action, clear state transitions, short purposeful feedback, and progressive enhancement with a static fallback.

Avoid motion that delays the primary task, looping ambient animation with no informational value, parallax that causes discomfort or harms performance, scroll hijacking, and animated counters that imply fake live data.

Respect prefers-reduced-motion and ensure the interface remains understandable without animation.

## 9. Anti-template calibration

These familiar patterns are not banned. They are defaults to challenge when chosen without a reason:
- warm cream + high-contrast serif + clay accent regardless of subject;
- near-black + acid green or vermilion regardless of subject;
- broadsheet hairlines, zero-radius elements, and dense columns without editorial purpose;
- identical rounded SaaS cards, repeated soft shadows, and decorative gradient washes;
- ALL-CAPS eyebrow labels, middle-dot metadata, monospace labels without data meaning, and arrows appended to every link.

Challenge the default, not the user. If the brief asks for one of these treatments, honour it. The goal is not to avoid a style at all costs; it is to make the style an intentional fit.

## 10. The three differentiation checks

1. **Logo-hidden test:** without the logo, does the composition still communicate a recognisable point of view?
2. **Subject-swap test:** if the product name and copy changed to another industry, would the design still work unchanged? If yes, strengthen the product-specific logic.
3. **Five-second test:** can the intended user identify what this is, what matters, and what to do next within the first viewport?

Use these as diagnostic tools, not a demand to add more visual effects. One strong, relevant idea is enough.
