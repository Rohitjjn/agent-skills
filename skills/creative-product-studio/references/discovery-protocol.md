# Discovery protocol

> **Read when:** a request for a product, redesign or brand leaves decisions open, or the user has just answered your questions. **Produces:** one concise question batch, resolved answers, a discovery state, a recap of assumptions. **Skip when:** the brief is complete, the task is narrow, or the user said not to ask; then state assumptions and build. Question patterns by request type are in `question-bank.md`.

## Contents
- [Purpose](#purpose)
- [Seven kinds of unknown](#seven-kinds-of-unknown)
- [The ask-or-decide test](#the-ask-or-decide-test)
- [How many questions](#how-many-questions)
- [Writing the batch](#writing-the-batch)
- [Channel](#channel)
- [Reading replies](#reading-replies)
- [What delegation does not cover](#what-delegation-does-not-cover)
- [When the user changes their mind](#when-the-user-changes-their-mind)
- [Discovery state](#discovery-state)
- [Non-interactive runs](#non-interactive-runs)
- [Anti-patterns](#anti-patterns)

## Purpose

Discovery exists to get the few answers that change the product, at the lowest cost to the user, then get out of the way. A person with an idea should never feel they must become a product designer, art director or engineer to get help. If a question can be answered by looking, by reasoning, or by your craft, it is not the user's question.

## Seven kinds of unknown

Sort every open item before deciding whether to ask.

| Kind | Meaning | What to do |
|---|---|---|
| Provided | Said in the conversation or visible in an attachment | Use it. Do not ask again. Quote it back when it constrains the work. |
| Discoverable | Sits in the project, repository, brand assets, screenshots or an existing Product DNA | Inspect with your tools. If you have none, ask for the one specific file, not a description. |
| Inferable | Safe to infer from category, audience, platform, language | Infer, record it as an assumption with a confidence, and move on. |
| Preference | Depends on taste or business context only the user holds (feeling, brand attitude, how ambitious v1 should be) | Ask if high-impact, with options and a recommended choice. |
| Blocking | You cannot proceed responsibly, or a wrong guess is expensive (real integrations, regulated domain, who the users are, payments) | Ask first. In an interactive session, wait for the answer. |
| Deferrable | Can be settled later without rework (final copy, seasonal variants) | Defer with a default and list it as open. |
| Studio's call | Typography, grid, motion timing, illustration technique, component structure, tokens, state coverage | Decide. Never ask the user. |

## The ask-or-decide test

Ask only when all four hold. If any fails, decide, log the assumption, continue.

1. Would different answers lead to materially different products: a different flow, scope, tone, platform or data model?
2. Can you not find or infer the answer with reasonable confidence?
3. Is a wrong guess costly to undo: rework across many screens, a data-model change, legal or financial exposure, wasted days?
4. Is the user the right person to decide, because it concerns their business, audience or values, rather than a craft choice?

Examples. "Should the app work offline?" passes: it shapes architecture and only the user knows their audience's connectivity. "Which font?" fails test 4. "Should the primary button be rounded?" fails tests 1 and 4. "Do you want real bank connections or manual entry?" passes: it changes scope, compliance and cost.

## How many questions

| Situation | Questions |
|---|---|
| Complete brief, narrow task, small tweak | 0, state assumptions |
| User said "you decide", "no questions", "recommend everything" | 0, state assumptions and continue |
| Open-ended new product | 3 to 6 in one batch, ordered by impact |
| Redesign of an existing product | 2 to 4, after you have inspected it |
| Extension with a Product DNA present | 0 to 2 |
| Brand, character or artwork on its own | 3 to 5 about feeling, audience and where it will be used |
| Audit or critique | 0 to 2 (what matters most, any off-limits areas) |
| Second batch | at most 3, only for a high-impact unknown the answers exposed |
| Third batch | only if the user invites it |

## Writing the batch

Open with one sentence that shows you understood the idea and what you will do with the answers, plus the shortcut: reply with letters, write your own answer, or say "recommend everything". Then number the questions.

Each question has:
- One concrete question in plain words, in the user's language.
- Three to five options, each under about ten words, describing outcomes the person can picture rather than design jargon (`question-bank.md` has rewrites).
- A recommended option, marked, with a reason in a few words that is specific to this product.
- "Something else" when the list cannot be exhaustive, and "(pick all that apply)" when combinations make sense.
- No question already answered, and no question about something you can open and read.

Order by impact on the product. Put the scope and feeling questions first and the finishing details last or not at all. Make the options differ in substance: "calm and reassuring" versus "playful and expressive" is a real choice; "blue" versus "green" is not.

Never ask for the user's tech stack when they are not technical, for a list of files you can list yourself, for colours or fonts as a first question, or for permission to begin a phase.

## Channel

If the runtime offers a structured question tool, use it within its real limits (it may cap questions and options; keep extras for the second batch) and write your own framing line. Otherwise use a numbered list in plain chat. Do not draw buttons, checkboxes or "click here" that the interface cannot render.

## Reading replies

Run `python scripts/parse_replies.py --count N "reply"` for compact tokens such as `1B, 2C, 3 Recommended, 4 Not sure`, `2 A and C`, `Q3: surprise me` and Hinglish phrases such as `tum decide karo` or `pata nahi`. It returns a status per question plus whole-reply intents, and leaves anything it cannot read in `leftover_text` and in notes. You interpret that text yourself; the script is a lexicon, not understanding.

| The user says | Meaning | You do |
|---|---|---|
| A letter or option | Chose it | Use it. If a remark follows ("C but calmer"), honour the remark too. |
| Recommended | Wants your best choice | Pick a specific option that fits this product, name it and give a one-line reason. Do not ask again. |
| Not sure, don't know, pata nahi | Needs help deciding | Explain your recommendation in plain words (one or two sentences, a concrete picture of the outcome) and adopt it as a reversible assumption. Offer to change it later. Ask again only if it is genuinely blocking. |
| Surprise me | Wants more exploration | Widen the creative range, keep purpose, usability, accessibility and every explicit requirement fixed, and say what you tried. |
| You decide, use your judgment, choose everything | Delegates everything safe | Decide every safe, reversible choice, list the material assumptions in a few lines, continue with no further check-ins. |
| Some answers, some blanks | Partial | Use what was given, infer low-risk gaps, ask again only about unresolved high-impact items, in one short follow-up. |
| Contradicts an earlier answer | Changed their mind | Apply the change and patch what depends on it (next section). Do not restart. |
| Options first, only suggestions, don't build yet | Wants to choose | Present two or three materially different options with a recommendation and stop. Do not build. |
| Keep the current design, preserve my brand | Preservation constraint | Treat it as a hard requirement; mode is EXTEND or POLISH, not REDESIGN. |
| No questions | No interaction | Proceed on assumptions, listed at the end. |
| Two answers that cannot both be true | Conflict | Ask one targeted question naming both. |

After a complete round, give a recap of at most five lines: what you are going to make, the choices you made on their behalf, and the assumptions that matter. Invite changes and keep working; the recap is information, not a gate. Stop for approval only when the user asked for approval-based collaboration or a blocking item remains.

## What delegation does not cover

"Do everything" covers creative and technical choices that are safe and reversible. It never authorises payments or purchases, publishing or deploying, destructive changes to files or data, handling secrets or sensitive personal data, creating accounts, legal, medical or financial claims, or sending anything to third parties. Ask before each of these, once, briefly.

## When the user changes their mind

Update the affected decisions and keep the rest. Use this map to find what depends on what.

| Changed | Revisit | Usually keep |
|---|---|---|
| Platform (web to mobile, or the reverse) | navigation, layout, input methods, artwork crops, performance budget | purpose, thesis, voice, palette |
| Audience (age, expertise, language) | tone, density, motion, type size, onboarding, character suitability | core action, data model |
| Character yes or no | asset plan, empty-state and success copy, motion, onboarding | tokens, layout system |
| Scope (frontend to full-stack, or the reverse) | data model, auth, deployment notes, test plan | visual direction |
| Preserve to redesign (or back) | everything visual, plus the autonomy level | business logic |
| Feeling or personality | thesis, signature elements, art direction, motion, copy | information architecture |
| Tech stack | implementation plan, dependencies, asset formats | design decisions |

Record the change in the decision log with the old decision marked superseded.

## Discovery state

For substantial work keep a small state record (`assets/templates/discovery-state.yaml`, schema `assets/schemas/discovery-state.schema.json`, filled example `assets/examples/discovery-state.example.yaml`, checked by `scripts/validate_artifacts.py`): explicit requirements, known context with its source, user preferences, delegated decisions, inferred assumptions with confidence and reversibility, recommended choices made on the user's behalf, unresolved blockers, non-goals, constraints, requested deliverables, plus mode, depth, autonomy and your tool capabilities. Keep it free of personal or sensitive data. For small tasks, hold the same facts in your head and in the final summary. Separate what the user required from what you suggested; never let a suggestion harden into a requirement.

## Non-interactive runs

When no one can answer (a batch job, an automated session), do not stall and do not invent answers. Proceed on safe, reversible assumptions grounded in the context, write them down, name decisions you could not make because they needed the user (a real payment integration, a legal claim), and end with up to three questions you would have asked, so the user can redirect cheaply. Never present an assumption as something the user said.

## Anti-patterns

- A fifteen-question form for every product, regardless of what is already known.
- The same questions for a finance app and a children's story app.
- Asking what the project contains instead of reading it.
- Asking the user to choose between design terms they cannot picture.
- Asking again after "recommended" or "you decide".
- Asking permission before each phase of work.
- Asking only to look careful: a question whose answer would not change what you build.
- Turning "not sure" into homework. Offer the answer and move on.
