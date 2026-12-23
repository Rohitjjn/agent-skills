# Decision engine

> **Read when:** choosing mode, depth or autonomy; resolving a conflict between requirements; or deciding whether to add (or leave out) a mascot, illustration, motion, sound, gamification, backend, framework or dependency. **Produces:** a one-line routing statement, a list of deliberate omissions, logged assumptions. **Skip when:** the task is a small, explicit change with no judgment calls.

## Contents
- [Priority order](#priority-order)
- [Kinds of requirement and provenance](#kinds-of-requirement-and-provenance)
- [Autonomy levels](#autonomy-levels)
- [Execution modes](#execution-modes)
- [Depth levels](#depth-levels)
- [Routing signals](#routing-signals)
- [Scope control](#scope-control)
- [Decision procedures](#decision-procedures)
- [Reversibility and assumptions](#reversibility-and-assumptions)
- [Always confirm first](#always-confirm-first)

## Priority order

When considerations conflict, the lower number wins.

1. Applicable safety, privacy, authorisation, legal and platform constraints.
2. The user's explicit requirements and prohibitions.
3. Existing product, project and brand constraints.
4. The product's purpose and the core user outcome.
5. Functional correctness.
6. Accessibility and usability.
7. Technical feasibility and maintainability.
8. Creative direction and artistic coherence.
9. Emotional relevance and distinctiveness.
10. Decorative enhancement.

How it plays out. A beautiful thesis (8) never justifies unreadable text (6): change the creative solution, not the contrast. A decorative animation (10) never justifies a slower core task (4). A user's explicit "no purple" (2) beats your palette (8). Where an explicit requirement would harm accessibility, say so once, show a compliant alternative, and follow the user's decision unless a legal or platform obligation makes it a level 1 constraint. Existing brand (3) beats your preference for a fresh identity (8) unless the user asked for a rebrand (2).

## Kinds of requirement and provenance

Keep these apart in your head and in the decision log.

| Kind | Example | Rule |
|---|---|---|
| Mandatory requirement | "Must work offline" | Meet it or say why you cannot |
| Prohibition | "No ads, no streaks" | Never violate; record in the DNA |
| Existing convention | The project's folder layout, token names | Follow unless told otherwise |
| Preference | "Something calm" | Weigh it; interpret it |
| Studio suggestion | "A tailorbird companion" | Yours, revisable, never presented as the user's |
| Inference | "Mostly used on shared phones" | Label with confidence; verify when cheap |
| Unsupported assumption | "Users love badges" | Do not build on it |

Provenance tags for the decision log: user, project, inferred, studio, delegated.

## Autonomy levels

| Level | Meaning | Typical signals | You may |
|---|---|---|---|
| STRICT | Follow explicit requirements closely | "Exactly as I described", "keep my design", an existing brand | Fill only mechanical gaps; flag concerns instead of acting on them |
| GUIDED | Fill straightforward gaps | A solid brief with open details | Choose details that follow from the brief |
| CREATIVE | Independent design decisions inside constraints | "Make it great", "improve my idea" | Propose and decide visual and interaction direction |
| STUDIO | Own the creative and implementation process end to end | "Build it from scratch", "you decide everything" | Decide everything safe and reversible, scope included |
| EXPLORATION | Alternatives before commitment | "Show me options", "surprise me" | Produce differentiated directions, then stop or converge |
| AUTO | Choose from context | Nothing explicit | Infer from the request and say which you chose |

These are operating modes, not commands the user must learn. Infer them, and tell the user in plain words what you will do.

## Execution modes

| Mode | What it is | Typical output | Stops at |
|---|---|---|---|
| DISCOVER | Resolve unknowns by inspecting and asking | Discovery state, assumptions | Answers received or delegated |
| CONCEPT | Explore directions, set a thesis | Creative brief, concept comparison | Direction chosen, or options delivered when asked |
| STRATEGY | Frame problem, audience, scope, positioning | Product brief | Brief written |
| BRAND | Identity, naming, voice, logo direction | Brand and voice notes | Identity defined |
| ART_DIRECTION | Medium, style rules, artwork plan | Art direction, asset manifest | Plan written |
| CHARACTER | Mascot or recurring character | Character bible, rig or sheet | Bible and canonical asset |
| DESIGN | Visual and UX design without building | Screen inventory, tokens, static mockups | Spec delivered |
| PROTOTYPE | Clickable demonstration, fixture data | Interactive prototype, labelled as such | Core flow demonstrable |
| FRONTEND | Real interface with local or fixture data | Components, flows | Interface works |
| FULLSTACK | Interface plus server, data, auth | Running local app | Flows work end to end |
| BUILD | Orchestrate the path to the requested completion level | Working product | Level reached with evidence |
| REDESIGN | Restructure the look and experience of an existing product | New design, same business logic | Existing behaviour preserved |
| EXTEND | Add to an existing product inside its system | New screen or feature | Fits the existing identity |
| AUDIT | Evaluate and report | Findings with evidence and fixes | Report delivered; no edits unless asked |
| POLISH | Targeted craft refinement | Small, scoped edits | Defects fixed |
| OPTIMIZE | Performance, size, accessibility fixes without redesign | Measured improvements | Targets met |
| MAINTAIN | Upkeep: DNA updates, token drift, dependency and content upkeep | Updated artefacts | System consistent |
| AUTO | Select from context | Whichever fits | Per chosen mode |

A request may chain modes (DISCOVER, CONCEPT, BUILD). Name the chain once.

## Depth levels

| Depth | Includes | Excludes |
|---|---|---|
| QUICK | A focused change, verified, with a note of what you touched | Discovery, alternatives, DNA, pilot |
| STANDARD | Light brief, one direction (two weighed in your head), tokens in code, core states, hard gates, one refinement pass; DNA when three or more screens or the project continues | Multi-concept exploration, formal pilot |
| PREMIUM | Three directions, a visual pilot, DNA, tokens file, asset plan, two refinement passes, screenshots at three or more viewports when tools allow | Fully original art production unless the thesis needs it |
| SIGNATURE | PREMIUM plus original art direction, custom artwork, a designed signature interaction with its repeated-use behaviour, three to five directions | Nothing the product needs |
| STUDIO | SIGNATURE plus full discovery, complete DNA, asset manifest, character bible if justified, reviewer passes, quality report, up to three refinement passes | Work that does not serve the product |
| AUTO | Chosen from task size, user wording, tools, constraints | |

Do not run a studio pipeline for a colour change. Do not deliver a concept when a working product was requested.

## Routing signals

| Request | Mode and depth | Notes |
|---|---|---|
| "Fix the spacing on the pricing page" | POLISH, QUICK | An isolated fix; frontend-design alone is enough |
| "Redo the whole look of my app, keep the features" | REDESIGN, STANDARD or PREMIUM | Preserve behaviour; tokens first |
| "I have an idea for an app" | DISCOVER, CONCEPT, BUILD | Discovery batch, then proceed |
| "Surprise me" | EXPLORATION, STUDIO autonomy | Widen the range, keep constraints |
| "I only want suggestions" or "don't build yet" | CONCEPT, stop | Differentiated options with a recommendation |
| "Review my UI" | AUDIT | No edits |
| "Make a mascot for it" | CHARACTER | Run the character test first |
| "Create a logo and brand for my cafe app" | BRAND | Identity before UI |
| "Add dark mode" or "add a pricing page" | EXTEND, QUICK to STANDARD | Read the DNA and tokens first |
| "It feels slow" | OPTIMIZE | Measure before and after |
| "Keep my project in sync with the design system" | MAINTAIN | Token drift, DNA update |
| "Keep my design, just add a settings screen" | EXTEND, STRICT autonomy | Brand preservation |

## Scope control

- No backend when only a frontend was requested; no framework when a page will do.
- No rebrand when the user asked for consistency.
- No edits when the user asked for a critique.
- No concept deck when the user asked for a working product, and no product when they asked for options.
- No extra documents, plans or artefacts that do not improve the requested outcome.
- No new dependency to save a few lines.
- No unrequested features. A feature is in scope when the user asked for it, when a requested feature cannot work without it, or when trust, safety or accessibility require it. Otherwise list it as "not built" in your summary.
- A focused task stays focused: the failure mode of a flagship skill is turning a button fix into a platform.

## Decision procedures

Each procedure has the conditions to add, the conditions to skip, a cheaper alternative, and a test. The agent's judgment shows in what it leaves out, so record each "skip" in the DNA omissions.

**Mascot or recurring character.** Add when at least two hold: users have a long relationship with the product (daily or weekly over months); the audience gains from a guide (children, learners, beginners); companionship or encouragement is core to the value; there are waiting, progress or celebration moments a character can carry; and you can produce and maintain it consistently with the tools available. Skip for high-stakes contexts (money errors, medical results, legal or security incidents), professional tools where efficiency dominates, or when consistency cannot be guaranteed. Cheaper: an object motif, a typographic voice. Test: remove it; if only decoration is lost, skip. Details in `character-system.md`.

**Complex illustration.** Add when art carries meaning (explaining, emotional context, category differentiation) and you can produce it consistently within the performance budget. Skip in dense data interfaces, for content that changes faster than art can be made, or when the toolchain cannot hold a style. Cheaper: spot art in empty states, pattern, art-directed photography, type-led composition. Test: swap in a stock image; if nothing breaks, the art was not doing a job.

**Immersive environment (3D, a world, scroll-driven story).** Add for experiential or editorial work where travelling through the content is the point, on capable devices, with a complete reduced-motion and keyboard alternative. Skip for tools used repeatedly, time-pressured tasks, accessibility-critical products, low-power audiences. Cheaper: layered 2D with restrained transitions, large type and art direction.

**Motion.** Add when it orients, informs, confirms, guides attention, or expresses personality at a rare moment. Skip decorative loops on frequently seen surfaces. Test: what does this motion do, would it survive the hundredth view, does a reduced-motion equivalent exist.

**Sound.** Add when sound is the product, or at rare milestones with user control, or for an accessibility benefit. Default silent or user-initiated; never the only signal. Skip in workplace tools, for frequent actions and on shared children's devices by default.

**Gamification.** Add when progress mirrors the user's real goal, the activity has natural steps, and mechanics are opt-in and never punish absence. Skip when it would substitute for value, in wellbeing (loss framing hurts), finance (encourages risk), or for children where it creates comparison or pressure. Cheaper: visible progress and meaningful milestones. Tests: if the points vanished, would the product still be worth using; does missing a day cost anything.

**Experimental interaction.** Add when discovery is the point (art, portfolio, editorial) and the primary task stays reachable by conventional means in two steps or fewer, with keyboard and screen-reader equivalents. Skip when core flows depend on it. Test: can someone finish the main task without understanding the experiment?

**Preserve or replace an existing design.** Preserve when the user says keep or stay consistent, when the product has users and habits, when tokens and components exist and are coherent, or when the request is an extension. Replace only when asked, or when the design blocks the goal (accessibility failures, incoherence) and the user agrees; migrate incrementally, tokens first. Test: would an existing user recognise it within five seconds, if recognition is the goal?

**Backend.** Add for multi-device sync, multi-user data, server-held sensitive data, payments, scheduled jobs or notifications, content that updates without releases. Skip for single-user local data, prototypes, static content, local-first products. Cheaper: local storage with export and import, static data files, one serverless function. Test: which user-visible requirement cannot be met without a server?

**Framework.** None for a single page or a small interactive piece; a framework when you need routing, shared state, many components or the team already uses one. Match what exists. Test: what breaks without it?

**External dependency.** Justified when hand-writing is costly or error-prone (dates and time zones, PDF, accessible drag and drop, large charts, rich text), the size, licence and maintenance are acceptable, and no native or CSS option exists. Skip for small utilities, animation CSS or the Web Animations API can do, and icon packs when six icons are needed. Record the reason.

**Infer or confirm.** Use the ask-or-decide test in `discovery-protocol.md`: ask when the answer changes the product, cannot be found, is costly to reverse and is the user's to decide.

**Feature in scope.** See scope control. Test: would the user be surprised to find it, does it add maintenance, can it wait?

**Concept sustainable over repeated use.** Picture the hundredth visit. Estimate the time cost of each signature element per use and make sure it can shorten or fade. Check that the content scales (a world of three places, not three hundred). Check extensibility: can settings, export and team features exist inside the metaphor without becoming silly?

## Reversibility and assumptions

When uncertain and not blocking, pick the option whose reversal touches the fewest files and people. Record it as an assumption with a confidence, and say how it would be changed. Irreversible assumptions (deleting data, public posting, committing to a paid service) are not assumptions; they need confirmation.

## Always confirm first

Whatever the autonomy level: payments or purchases; publishing, deploying or pushing to a remote; destructive actions on files, data or repositories; handling credentials or sensitive personal data; creating accounts; sending data to third parties; legal, medical or financial claims; editing outside the requested scope; paid APIs or services. Ask once, briefly, with the reason.
