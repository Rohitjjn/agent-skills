# Character bible: Darzi (illustrative example)

Filled example for the Kahani Nest reading app used across the examples in this skill. It shows the level of detail that makes a character reproducible. Another product's character needs its own decisions, and many products need no character at all.

## Identity
- **Name:** Darzi, from the Hindi word for tailor, which is also the common name of the tailorbird. Easy to say in Hindi and English.
- **Purpose:** gives the progress metaphor (a nest filled with stitched leaves) a maker, and gives a child a calm reading companion.
- **Relationship to the child:** a companion who sews while the child reads. Not a teacher, not a judge.
- **Personality:** patient, curious, quietly proud of small things.
- **Communication:** silent by default. When it speaks, one short line in the child's chosen language, for example "You read that on your own."
- **Boundaries:** never reacts to a mistake, never counts or compares, never appears on parent screens or in Quiet mode, never asks the child to come back.

## Visual identity
- **Silhouette:** a round body tilted forward about 10 degrees, a short upturned tail, a thin curved beak. Filled solid black at 32 px it still reads as a small bird holding something.
- **Proportions:** head is 40% of body width. Eye diameter is 18% of head width, spaced one eye-width apart. Legs are two thin strokes, always shorter than the body.
- **Face:** round dark eyes with one small highlight each, no eyelashes, a single cheek dot. Beak is closed in neutral.
- **Colour:** body Leaf `#2f6b4f`, belly Paper `#f6efe2`, cheek and thread Thread red `#b3412f`. Tints may shift lightness by 10% for the night theme, nothing more.
- **Line and materials:** no outlines. Shapes are layered cut paper with a 2 px soft offset shadow, faint paper grain.
- **Invariants:** the tilted round body, the upturned tail, the single cheek dot, the thread always trailing from the beak, no outlines.
- **Allowed variations:** a seasonal accessory (a small lantern leaf), the thread colour within the palette, slight body squash during a motion.
- **Forbidden variations:** outlines, gradients on the body, a second cheek dot, human clothing, a different silhouette per screen, text on the character.

## Expressions
Built from one rig with named layers. Values are changes from neutral.

| Expression | Brows | Eyes | Beak | Body |
|---|---|---|---|---|
| Neutral | level | open | closed | upright tilt 10° |
| Happy | raised 2 px | open, highlight larger | slightly open | tilt 6° |
| Curious | one raised 4 px | open, looking at page | closed | head turned 15° |
| Proud | raised 1 px | half-closed, soft | closed, lifted | chest out, tilt 4° |
| Resting | level | closed arcs | closed | tucked, tilt 14° |

Excluded on purpose: sad, worried, disappointed, and anything that could read as a reaction to a mistake.

## Poses
Idle on a branch, sewing (thread through a leaf), holding a leaf up, tucked in the nest. Each pose pairs with any expression above.

## Animation
- Idle: a slow breath (scale 1.0 to 1.02 over 4.5 s) and a blink every 4 to 7 seconds, randomised so two copies never sync.
- Page completion: Darzi pulls the thread across the page and places a leaf, 1.2 s total, skippable by tap.
- Reactions are small: a head turn toward a finished word, never a bounce.
- Reduced motion and Quiet mode: still poses with expression swaps, or hidden entirely in Quiet mode.
- Repeated use: after a child has seen the page-completion sequence ten times in a day it shortens to 400 ms.

## Usage map
| Moment | Appears? | Expression and pose |
|---|---|---|
| Home (the nest) | yes | resting or idle |
| Reading a page | no | the page is the point |
| Page completion | yes | proud, sewing |
| Story end | yes | resting in the nest |
| Empty state (no stories yet) | yes | curious, holding a leaf |
| Loading | no | a plain progress line |
| Errors | no | neutral text only |
| Parent screens, settings | no | never |
| Return after a break | yes | happy, nest unchanged |

## Voice
Short, concrete, warm. Success: "You read 'ghonsla' on your own." After a hard word: "That one is tricky. Want to hear it?" Returning after weeks: "Your nest is just as you left it."

## Asset strategy and consistency method
One layered SVG rig is the canonical source. Expressions and poses are parameter sets (eyebrow angle, eye openness, beak curve, body tilt) applied to named layers, so every appearance is the same drawing moved, not a new drawing. A reference sheet shows neutral at three sizes and all expressions on one board. No raster character art, because independently generated images would not hold the invariants.

## User control and accessibility
A Quiet mode in settings hides Darzi everywhere. Informative appearances have alt text ("Darzi, a small tailorbird, holding a thread and a leaf"); decorative repeats are marked decorative. Nothing essential is communicated by Darzi alone.

## Checklist before shipping a new appearance
Silhouette test at 32 px, invariants intact, palette within the lightness range, an expression from the allowed list, reduced-motion version, not shown in an error or parent context.
