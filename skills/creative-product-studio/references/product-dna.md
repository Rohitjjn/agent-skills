# Product DNA

> **Read when:** creating a Product DNA, starting any follow-up request on a product that has one (or should), updating it after a change, or resolving a conflict between it, the code and the user's words. **Produces:** `product-dna.yaml` in the user's project, plus tokens and asset manifest when in play. **Skip when:** the work is QUICK or a one-off with no future sessions.

## Contents
- [What it is for](#what-it-is-for)
- [When to create one](#when-to-create-one)
- [Where it lives](#where-it-lives)
- [Writing the fields well](#writing-the-fields-well)
- [Stable identity and temporary variants](#stable-identity-and-temporary-variants)
- [Lifecycle: create, read, update](#lifecycle-create-read-update)
- [Conflicts and staleness](#conflicts-and-staleness)
- [Continuity for common follow-up requests](#continuity-for-common-follow-up-requests)
- [Privacy and leakage](#privacy-and-leakage)
- [Validation](#validation)

## What it is for

The Product DNA is a compact, structured memory of what makes this product itself: its purpose, audience, creative thesis, visual and motion language, character and artwork systems, voice, engagement rules, constraints, and the decisions behind them with where each came from. It lets a later session add a screen, a feature, a dark theme or a mobile version that feels like the same product, without the user re-explaining and without you inventing a fresh identity. It is a working document, not a brand manual.

## When to create one

Create it for STANDARD work or deeper on a product with three or more screens, whenever the project will continue across sessions, for any SIGNATURE or STUDIO work, or when the user asks. Skip it for QUICK changes and one-off pages; hold those decisions in the conversation. For a small project keep it small: the schema requires only product name, purpose, audience and primary action. Create it after the direction is chosen and before scaling the design across screens, so the pilot's decisions are captured while they are fresh.

Do not write into a repository the user only asked you to review. In AUDIT mode, offer to write the DNA.

## Where it lives

In the user's project, never in the installed skill. The default is `docs/product-studio/`:

| File | Content |
|---|---|
| `product-dna.yaml` | Identity and decisions (schema: `assets/schemas/product-dna.schema.json`) |
| `design-tokens.json` | Tokens and contrast pairs |
| `asset-manifest.json` | Artwork, icons, fonts, audio and their status and licences |
| `character-bible.md` | Only if a character exists |
| `discovery-state.yaml` | Optional, for long projects |
| `design-decisions.md` | Optional human-readable log (`assets/templates/design-decisions.md`) when the team prefers Markdown |

If the project already has a documentation or design folder convention, use it and record the paths in the DNA (`visual.tokens_file`, `illustration.manifest_path`, `character.bible_path`). Use YAML for the DNA (readable, comments allowed) and JSON where tools consume the file. YAML needs PyYAML to validate; without it, keep the DNA as JSON.

## Writing the fields well

Keep it to the decisions a future designer needs, in short statements. Prefer one precise sentence over a paragraph.

| Field | Weak | Strong |
|---|---|---|
| `creative.thesis` | "Beautiful, modern, intuitive." | "Every page you read stitches a leaf into a nest." |
| `brand.voice` | "Friendly." | A summary plus do and avoid lines with examples: "Praise a specific word, never 'Great job'" |
| `creative.omissions` | (empty) | "No streaks: loss framing is wrong for young readers" |
| `visual.colors` | "Green and cream" | Named roles with values: "Leaf, primary action, #2f6b4f" |
| `decisions` | "Use rounded corners" | "area: geometry; decision: 20px corners on cards, pill buttons; provenance: studio; reversible: true; rationale: soft shapes suit young readers" |
| `constraints.prohibitions` | "Be ethical" | "No accounts for children; no third-party analytics" |
| `limitations` | (empty) | "Prototype with three story fixtures; offline not tested on low-end Android" |

Every decision carries a provenance (user, project, inferred, studio, delegated) and a status (active, provisional, superseded). That separates what the user required from what you chose, so a suggestion never hardens into a requirement. Record explicit prohibitions and delegated decisions. Record material assumptions with their confidence and how they will be checked, and record unresolved issues with their impact.

## Stable identity and temporary variants

Separate the parts that must not drift (thesis, silhouette, colour roles, voice, motion personality) from variants that come and go (seasonal themes, campaigns, experiments). List the first under `lifecycle.stable` and the second under `lifecycle.temporary` with a kind and an expiry. The validator warns about expired variants. When a variant ends, remove it and note it in `revisions`.

## Lifecycle: create, read, update

**Create.** Write the first revision from the discovery state, the product brief, the chosen direction and the pilot. Fill only fields you have real answers for.

**Read.** At the start of any follow-up request: read the DNA, then read the code and assets it describes (tokens, components, existing screens), then proceed. The DNA is a guide to what to look at, not a substitute for looking.

**Update.** Patch, do not rewrite. Change the fields the work affected, add or supersede decisions (never delete history), bump `revision` and `updated`, and add a one-line entry to `revisions`. Keep edits small so version-control merges stay easy. Update the manifest and tokens in the same change.

## Conflicts and staleness

Precedence: the user's current instruction, then the actual state of the project (code, assets, running product), then the DNA, then the skill's defaults.

- **The user contradicts the DNA.** Follow the user, record a new decision that supersedes the old one. If the contradiction touches a prohibition the user set earlier, confirm once in a line: it may be a slip.
- **Code diverges from the DNA.** Work out whether it is a deliberate change (recent commits, comments, tests) or drift. Deliberate: update the DNA with provenance project. Drift: tell the user, align the code only if that is in scope, and never silently change either.
- **Staleness.** Compare `updated` with the last change to the interface code (for example `git log -1 --format=%cs -- src`, if Git is available). If the code changed after the DNA, verify the fields you rely on before you use them.
- **Contradictions inside the DNA.** The later active decision wins; flag the older one as superseded.

## Continuity for common follow-up requests

| Request | Inspect first | Update afterwards |
|---|---|---|
| Add a new screen | Thesis, voice, constraints, tokens, the two nearest existing screens, state matrix | Decisions for any new pattern, screen inventory, manifest |
| Redesign one feature | DNA, the feature's code and tests, what users do there | Decisions, limitations |
| Create the mobile version | Platforms, tokens, navigation model, art crops | Platform decisions, asset variants |
| Add a pricing page | Voice and honest-content rules, existing marketing pages | Decisions, content notes; no invented proof |
| Expand a character's expressions | Character bible, rig, manifest | Bible, manifest, revisions |
| New dashboard module | Existing dashboard patterns, data tokens, state matrix | Decisions, tokens if new |
| Add dark mode | Tokens, contrast pairs, colour-dependent assets | Themes in tokens, decisions |
| Extend the design system | Tokens, component docs, `token_drift.py` output | Tokens, stable and temporary lists |

## Privacy and leakage

The DNA belongs to one product. Do not copy identity (names, colours, characters, voice) from another project or an earlier conversation unless the user says it is the same product. Keep personal data, secrets, private URLs and credentials out of it, because it is committed with the project and may be shared. Do not record sensitive facts about individual users.

## Validation

```
python scripts/validate_artifacts.py product-dna docs/product-studio/product-dna.yaml --root .
python scripts/validate_artifacts.py design-tokens docs/product-studio/design-tokens.json
python scripts/validate_artifacts.py asset-manifest docs/product-studio/asset-manifest.json --root .
```

The validator checks shape, unique decision ids, supersedes links, revision history, colour formats, expired temporary variants and, with `--root`, that referenced files exist. It cannot judge whether the content is good. A complete example is `assets/examples/product-dna.example.yaml`, and a blank template is `assets/templates/product-dna.yaml`.
