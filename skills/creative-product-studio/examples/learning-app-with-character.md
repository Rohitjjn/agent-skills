# Worked example: a character-led learning app

An illustrative run of the whole process. The product is invented. Do not reuse its choices for another brief.

## Request

"Mujhe bachchon ke liye Hindi aur English kahaniyon ka app banana hai. Bahut sundar ho, aur bachchon ko pasand aaye." (A bilingual story app for children that is beautiful and that they enjoy.)

## Orient and route

No project, no brand, no code. New product, open-ended: DISCOVER, CONCEPT, then BUILD, depth PREMIUM, autonomy to be settled by the answers. Archetypes: children's experience and education (`references/product-archetypes.md`): large targets, no pressure, privacy care, legibility in two scripts.

## Discovery

The Hinglish batch is dialogue 3 in `references/question-bank.md`. The reply was `1B, 2B, 3 recommended, 4 B, 5 tum decide karo`: ages 6 to 9; child and parent read together; calm and lovely mood (the studio's pick); progress that shows how much was read without scores; scope delegated.

Assumptions recorded, not asked: shared low-cost phone; sound off at first; no accounts; story text written by the user's team.

## Three directions

| | A. Tailorbird's nest | B. Lantern courtyard | C. Quiet letter library (restrained) |
|---|---|---|---|
| Thesis | Every page you read stitches a leaf into a nest | Each story lights a lantern in the courtyard | Words are things you collect and keep |
| Medium | Layered cut paper and thread | Warm light on dark paper | Type-led, letterpress texture |
| Progress | Nest fills with leaves | Courtyard grows brighter | Word shelf grows |
| Character | Darzi the tailorbird | A night-watch owl | None |
| Main risk | Art production effort | Dark theme readability, bedtime only | Too quiet for a young reader |

Weights for this product: emotional fit 25, pressure-free 20, legibility and age fit 20, feasibility 15, longevity 10, distinctiveness 10. Direction A wins on fit and on being makeable as authored vectors; B's night mood is borrowed as a bedtime theme. Chosen: A.

## Thesis and signature elements

Thesis: **every page you read stitches a leaf into a nest.** Signature set: Darzi, the tailorbird; a running-stitch line connecting words and progress; a stitch-and-leaf moment at page completion. Three, not twelve.

Deliberately omitted: points and levels (competition), streak counter (loss framing), sound by default (shared phone), 3D nest (cost without meaning), teacher dashboard (not asked).

## Product DNA excerpt

The full, validated file is `assets/examples/product-dna.example.yaml`.

```yaml
creative:
  thesis: Every page you read stitches a leaf into a nest.
  omissions:
    - {element: Streak counter, reason: Loss framing is wrong for young children's reading.}
engagement:
  notifications: none
  prohibited_patterns: [Streaks and loss messages., Comparing children with each other.]
```

## Art and assets

Art direction: overlapping vector shapes with a soft offset shadow, no outlines, faint paper grain. No image tool is available, so every piece is authored SVG built from one kit (leaf, branch, nest, Darzi share construction shapes). The manifest (`assets/examples/asset-manifest.example.json`) lists the rig, leaf set, nest scene, story scenes, stitch line, grain, font and a sound marked `needed`. The character bible is `assets/examples/character-bible.example.md`.

## Signature interaction

On finishing a page the thread draws across it and one leaf joins the nest: 1.2 s, skippable, shortens to 400 ms after ten times in a day, becomes a 150 ms fade under reduced motion, silent unless a parent enables sound. Hundredth-time test: at 400 ms it reads as punctuation, not ceremony.

## Experience decisions

- Reader: one illustration above, text on a calm panel, one primary action. No navigation chrome while reading; no character on the reading page.
- Home is the nest; a return after weeks shows it unchanged with one line, "Your nest is just as you left it."
- Errors and parent screens: no character, plain words.
- Targets at least 48 px; Hindi and English as real text; finished words marked by stitch underline as well as colour.

## Technical scope

Completion level aimed: local working app (installable web app, stories as local data, progress saved on the device, offline after first load). Not claimed: accounts, sync, content management, speech recognition, app-store release. Dependencies: none for animation.

## Gates that matter here

Offline reload keeps progress; Devanagari renders with the chosen fonts at 200 percent zoom; every control reachable by touch at 48 px; reduced motion verified; no network calls after first load; no personal data stored; a parent can hide Darzi.

Unverified in this example, and it would be said so: testing with real children, story language review, low-end Android performance.
