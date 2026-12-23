# Character bible: NAME

A character is optional. Complete this only after the decision test in references/character-system.md says a character earns its place. A product without one is a complete answer.

## Identity
Name (pronounceable in the product's languages), purpose in the product, relationship to the user (companion, guide, coach, narrator), personality in three traits, emotional role, communication style, and behavioural boundaries (what it never does: scold, guilt, pressure, speak for money, health or safety decisions).

## Visual identity
- Silhouette: describe it so it is recognisable filled solid black at 32 pixels.
- Proportions: head to body, eye size and spacing, limb length.
- Face: eyes, brows, beak or mouth, signature marks.
- Colour: exact values with roles, and the allowed tint range.
- Line and materials: outline or none, stroke weight, texture, lighting.
- **Invariants** (never change): 
- **Allowed variations** (accessories, seasonal items, tints within range): 
- **Forbidden variations**: 

## Expressions
Neutral, happy, curious, thinking, encouraging, proud, celebrating, confused, reassuring, resting, plus any this product needs. For each, the parameter changes from neutral (brow angle, eye openness, mouth curve, body tilt), not a loose description.

## Poses
Idle, waving, pointing, guiding, sitting, celebrating, and task-specific poses. Which are combined with which expressions.

## Animation
Motion personality, idle behaviour and timing, anticipation and follow-through, reactions, transitions, the reduced-motion version (stills with expression swaps), and how repeated appearances are shortened or removed.

## Usage map
| Moment | Appears? | Expression and pose | Notes |
|---|---|---|---|
| Onboarding | | | |
| Home | | | |
| Progress and achievements | | | |
| Empty states | | | |
| Loading | | | |
| Errors (usually hidden or neutral) | | | |
| Notifications | | | |
| Return after a break | | | |
| Seasonal | | | |

## Voice
Sentence length, vocabulary, language handling, and three example lines for success, a mistake, and returning after a long absence.

## Asset strategy and consistency method
The canonical source (a layered or rigged SVG, a vector kit, a rig file), how expressions and poses are produced from it, the reference sheet, and what is done when a tool cannot hold the design steady. Repeated independent image prompts do not guarantee the same character.

## User control and accessibility
How a person turns the character down or off, alt text for informative appearances, and what information is never carried by the character alone.

## Checklist before shipping a new appearance
Silhouette test, invariants intact, size ladder (works at the smallest use), palette within range, not used in a serious or error context without a neutral variant, reduced-motion version exists.
