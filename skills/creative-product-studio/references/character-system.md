# Character system

> **Read when:** a mascot or recurring character is being considered, an existing character must be preserved or extended, or characters must stay consistent across screens. **Produces:** a decision (character or not) and, if yes, `assets/templates/character-bible.md` plus a canonical asset. **Skip when:** the decision test fails; then record the omission and use the character-free options below.

## Contents
- [Does it earn its place?](#does-it-earn-its-place)
- [Designing the character](#designing-the-character)
- [Expressions and poses as parameters](#expressions-and-poses-as-parameters)
- [Animation](#animation)
- [Where it appears](#where-it-appears)
- [What a character never does](#what-a-character-never-does)
- [Keeping it consistent](#keeping-it-consistent)
- [When tools cannot hold consistency](#when-tools-cannot-hold-consistency)
- [Accessibility, children, localisation](#accessibility-children-localisation)
- [Warmth without a character](#warmth-without-a-character)
- [Checks before shipping](#checks-before-shipping)

## Does it earn its place?

A character is optional and context-dependent. It is a strong lever for long relationships, learners and children, encouragement, and moments of waiting, progress and celebration. It is a liability in serious or hurried contexts. Score honestly:

Add one when at least two of these hold, and you can maintain it:
1. People use the product for months, daily or weekly, so a relationship can form.
2. The audience benefits from a guide: children, beginners, learners.
3. Encouragement or companionship is part of the product's value.
4. The product has waiting, progress or celebration moments a character can carry.
5. You can produce and keep it consistent with the tools you have.

Skip one when the context is high-stakes (money errors, medical results, legal or security notices), when users are in a professional flow where speed matters, when the brand already has an identity that would clash, or when you cannot keep it consistent. A character-free product is a complete answer and can score as well as any. The deciding test: remove the character; if the product loses only decoration, it was not earning its place.

## Designing the character

Fill `assets/templates/character-bible.md`; a filled one is `assets/examples/character-bible.example.md`. The parts that matter most:

- **Role and relationship.** Companion, guide, narrator or coach; what it is for. Give it a reason to exist in the product's world (a tailorbird who sews the progress nest), not just a face.
- **Personality in three traits and a voice** (sentence length, vocabulary, how it handles language), with three example lines: success, a mistake, return after a long absence.
- **Silhouette.** The most important design decision. It must be recognisable filled solid black at 32 px.
- **Proportions and construction.** Express them as measurements (head is 40 percent of body width; eye diameter 18 percent of head width) so any artist or script can reproduce them.
- **Colour, line and material** with exact values and the allowed range of variation.
- **Invariants, allowed variations, forbidden variations.** Invariants are what makes it itself (silhouette, a signature mark, proportions). Allowed variations are accessories, seasonal items, small tints. Forbidden variations are the drift you have seen in other projects: different eye styles per screen, outlines appearing and disappearing.
- **Name.** Easy to pronounce in the product's languages, no unfortunate meanings.

## Expressions and poses as parameters

Treat expressions as parameter changes on one rig, not as separate drawings. List the parameters (brow angle, eye openness, pupil direction, beak or mouth curve, body tilt, accessory state) and give each expression a value set.

| Expression | Typical changes from neutral |
|---|---|
| Neutral | Reference values |
| Happy | Brows up slightly, mouth lifted, highlight larger |
| Curious | One brow raised, head turned toward the subject |
| Thinking | Eyes to one side, slight head tilt |
| Excited | Eyes wide, body up and forward |
| Encouraging | Soft eyes, small forward lean |
| Proud | Chest out, eyes half-closed and soft |
| Celebrating | Arms or wings up, big mouth, motion lines allowed |
| Confused | Brows asymmetric, mouth flat |
| Reassuring | Level brows, slow blink, slight smile |
| Resting | Eyes closed, tucked pose |

Decide which are excluded on purpose: a children's learning character should not show sadness or disappointment in reaction to a mistake. Poses (idle, waving, pointing, guiding, walking, sitting, celebrating, task-specific) combine with expressions through the same rig.

## Animation

Define a motion personality (calm, bouncy, deliberate) from the thesis. Specify idle behaviour (a slow breath, a blink every four to seven seconds with randomised timing so copies never sync), anticipation and follow-through for actions, small reactions instead of large ones, and transitions between poses. Make a reduced-motion version: still poses with expression swaps. Make repeated appearances shorter than the first, and let people skip. Implement with CSS transforms and the Web Animations API on a layered SVG for simple characters, or with a state-machine animation tool such as Rive when the authoring tool is available and the character needs interactive states. Check the file size and frame cost on a low-end device.

## Where it appears

Write a usage map: onboarding, home, progress, empty states, loading, errors, achievements, notifications, return visits, seasonal changes. Appear where the character adds meaning or comfort; stay away where it would interrupt (mid-task data entry, a reading page) or trivialise (a failed payment). Where the character must appear in a serious message, use a neutral variant or none.

Cap exposure: a limit per session, and decay so frequent sequences shorten. Provide a setting that reduces or hides the character everywhere.

## What a character never does

- Scold, shame, express disappointment, or react negatively to absence or mistakes.
- Guilt-trip or plead ("I'll be sad if you go").
- Pressure the user to come back, to buy, or to share.
- Pose as a human, a therapist, a doctor or a financial adviser, or give advice in those domains.
- Ask children for personal information or keep secrets.
- Carry essential information alone.

The character serves the person; it does not retain them.

## Keeping it consistent

Prefer a reliable canonical source over repeated generation:

- **One layered, named vector rig** (SVG with groups such as body, head, eyes, brows, beak, wings, tail, thread) from which every expression and pose is produced by parameters. Every appearance is the same drawing, moved.
- **A reference sheet**: neutral at several sizes, all expressions, all poses, the colour specification, the construction diagram.
- **A parts kit** if scenes need many variants, with named components.
- **Asset naming** that reflects the rig (`character-expression-pose-size`), recorded in the manifest with the rig as `canonical_reference`.
- **A review ritual** for each new appearance (see the checks below).

## When tools cannot hold consistency

Do not claim that repeated independent image prompts, even with similar wording, keep a character identical. A tool that supports reference images or fixed seeds can improve the odds, but you must still verify. If consistency cannot be verified:

- Choose a stylisation that tolerates variance: flat geometric forms, silhouettes, simple faces.
- Restrict the character to a small fixed set of approved poses, produced once and reused.
- Author the character as vector shapes yourself.
- Or drop the character and use the options below, and say why.

## Accessibility, children, localisation

Give informative appearances alt text and mark repeats decorative. Provide a way to turn the character down or off. Never let the character be the only carrier of instructions or feedback. For children: age-appropriate behaviour, no manipulative rewards, no personal data requests, and review by a person who knows the audience. Check gestures, colours and names across the cultures of your audience, and make sure the name is easy to say in each language.

## Warmth without a character

Plenty of excellent products have none. Warmth can come from a clear voice, a recurring object or motif (a stitch, a stamp, a leaf), humane microcopy, illustration without a protagonist, tactile textures and colour, and well-timed small moments. Choose these when the character test fails, when the audience is professional, or when you cannot maintain a character well.

## Checks before shipping

- **Silhouette test** at 32 px.
- **Size ladder:** does it work at every size it will appear?
- **Contact sheet:** place every appearance in the product side by side and check proportions, colours and construction against the reference sheet.
- **Overlay test:** overlay neutral poses from different screens; heads and eyes should align.
- **Invariants intact** and nothing from the forbidden list.
- **Context test:** is it ever shown in an error, a payment or a parent or admin area?
- **Reduced-motion and Quiet-mode versions** exist.
- **Remove-the-character test:** still sure it belongs?
