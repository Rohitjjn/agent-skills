# Interaction systems, states, and interface writing

> Original extension in this skill. See NOTICE.md for the skill's source and licence provenance.

A polished screen is not a product until its controls, state changes, and feedback form a coherent system.

## 1. Specify interactions as contracts

For each primary flow, write a compact contract:

**Trigger → user intent → system response → visible feedback → recovery / next step**

Example: a user applies a date filter → expects records from that range → results and summary update together → active range remains visible → a clear action resets the filter.

Use this to catch controls that only look interactive.

## 2. Define state coverage

For each important screen or component, consider the states that actually apply:

| State | Design requirement |
|---|---|
| Initial | What appears before user input or data arrives? |
| Loading | What is pending, and how much of the interface remains usable? |
| Populated | What is the normal working state? |
| Empty | Why is there no content, and what useful action is available? |
| No results | How can users adjust or clear current filters? |
| Error | What failed, what is retained, and how can the user recover? |
| Success | What changed, and where can the user continue? |
| Disabled | Why is an action unavailable, and how can it become available? |
| Permission | What can this user see or do, and what happens when access is missing? |
| Offline / stale | Is data current, cached, queued, or unavailable? |

Do not implement every state on every component. Select states based on real behaviour and risk.

## 3. Make feedback immediate and specific

Confirm the result of an action near the action or changed content. Keep action labels consistent through the flow. Distinguish an action in progress from one completed. Prevent accidental double submission where duplication would be harmful. Preserve user input when validation or network errors occur. Explain what failed and what the user can do next.

Use confirmation for destructive, costly, or hard-to-reverse actions; do not add friction to harmless actions. Provide undo when a safe reversible action is practical. Do not rely on transient toasts for critical information users may need later.

## 4. Forms and validation

- Label every input visibly and programmatically.
- State required fields and formatting expectations before submission when possible.
- Validate at an appropriate moment; avoid punishing users while they are still entering data.
- Put field errors near the field and provide a clear correction.
- Preserve valid entries when another field fails.
- Provide useful submission and completion states.
- Use the correct input type, autocomplete hints, and native controls where they improve usability.

## 5. Navigation and disclosure

Make current location and active selection clear. Keep labels stable and understandable. Menus, tabs, dialogs, accordions, filters, and popovers must support keyboard operation and clear focus movement.

Use disclosure for secondary detail, not to hide information essential to a decision. Keep modal focus contained while open, allow an obvious close path, and return focus sensibly when closed. Do not use hover as the only way to reveal important content or actions.

## 6. Motion as feedback

Motion can communicate hierarchy, cause and effect, and spatial continuity. It should not cover slow or unclear behaviour. Prefer short, purposeful transitions tied to user action. Keep motion consistent for the same kind of state change. Avoid excessive entrance animation, bouncing, looping backgrounds, scroll hijacking, or parallax without a strong reason.

Respect reduced-motion preferences and provide a non-animated equivalent. Never make task completion depend on watching an animation.

## 7. Write interface language as part of the interaction

Words tell users what an object is, what an action will do, and what happened afterward.

- Use the user's vocabulary, not internal implementation terms.
- Prefer precise nouns and active verbs.
- Name actions by their actual outcome: "Save changes" is clearer than "Submit".
- Keep the same action name throughout its lifecycle.
- Use sentence case and conversational clarity; avoid filler, vague slogans, and needless cleverness.
- An error explains what happened and the next useful step.
- An empty state explains why it is empty when known and offers an appropriate next action.
- Do not apologise in place of explaining a failure.
- Do not invent policies, product facts, metrics, testimonials, or guarantees.

Review labels, buttons, helper text, validation, empty states, errors, confirmations, tooltips, and destructive actions as one vocabulary system.

## 8. Functional honesty

Every visible control must be implemented and working, intentionally disabled with a reason, or clearly marked as a prototype / unavailable feature.

Never use a button that does nothing, a link that points nowhere, a fake chart, or a nonfunctional toggle to imply completeness.
