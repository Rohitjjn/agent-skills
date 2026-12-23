# Product intelligence

> **Read when:** turning an idea or brief into a defined product: problem, audience, scope, information architecture, journeys, success criteria. **Produces:** a product brief sized to the job (`assets/templates/product-brief.md`). **Skip when:** the task is a contained UI change inside a product whose purpose and scope are already settled.

## Contents
- [Label evidence honestly](#label-evidence-honestly)
- [Frame the problem](#frame-the-problem)
- [Understand the audience](#understand-the-audience)
- [Position and differentiate](#position-and-differentiate)
- [Choose features and draw the cut line](#choose-features-and-draw-the-cut-line)
- [Information architecture](#information-architecture)
- [Roles, journeys and edge cases](#roles-journeys-and-edge-cases)
- [Success criteria](#success-criteria)
- [Weak and strong framing](#weak-and-strong-framing)

## Label evidence honestly

Every claim in a brief is one of four things, and the brief says which: **reported** (the user said it), **observed** (seen in the project, a document or a source you can name), **inferred** (reasoned from those), **assumed** (a working guess). You have not done user research unless you did it. Do not write "users want" or "studies show" without a source, do not invent personas with names and quotes, and do not invent market sizes, conversion rates or testimonials. A candid "assumed, validate by watching three people try the first task" is more useful than a confident invention.

## Frame the problem

Start from the person's situation, not the feature list. Write three lines:

- **Situation and struggle.** Who, when, what they do today, what goes wrong.
- **Outcome.** What is different in their life when it goes well, in their words if you have them.
- **Core action.** The one thing they come to do, which the product must make fast and pleasant.

Jobs-to-be-done phrasing helps: "When I ___, I want to ___, so I can ___." Keep the outcome free of the solution: "keep a habit through a bad week" frames a better product than "a habit tracker with streaks".

## Understand the audience

Describe situations before demographics. What matters for design:

- Experience with this kind of product, with technology, and with the subject.
- Device, connection, language and script, reading level, accessibility needs.
- Context of use: seated or moving, alone or with someone (a parent, a colleague, a customer), interrupted or focused, in a calm or stressful moment.
- Motivation and what they fear (looking foolish, losing money, wasting time).
- Frequency: once, occasionally, daily, all day.

Mixed audiences are common: the child and the parent, the buyer and the user, the admin and the member. Design the primary person's experience first and say who the secondary person is.

## Position and differentiate

Positioning in one sentence: *For [who] who need [outcome], [name] is a [category] that [how]. Unlike [alternative], it [difference].* If the alternative is "a spreadsheet" or "doing nothing", say so; that is often the real competitor.

Differentiate at the level of the experience, not by adding features. Ask: what would be the one thing a user remembers and tells someone? What do competitors all do the same way that this product could do differently? Good differentiation is a position (calm instead of competitive, plain instead of clever, fast instead of comprehensive) that you then keep.

The "only we" test: remove the name and logo, then ask whether the value proposition would still be true of a dozen other products. If yes, it is a category description, not a position.

## Choose features and draw the cut line

1. Write the **core loop**: trigger, action, outcome, and what brings the person back.
2. Version 1 is the smallest set that does four things: completes the loop once, makes the result trustworthy (accuracy, privacy, recoverability), delivers one distinctive moment, and lets a new person start without help.
3. Apply the cut rule to everything else: if removing it does not break the loop or the trust, it is later.
4. Rank what remains: must, should, later. Write the cut line down.

Feature hierarchy per screen: one primary action, a few secondary actions that are visibly quieter, tertiary actions tucked into menus, and destructive actions set apart and reversible. Two competing primary actions mean the screen has two purposes; split it.

Be careful with basics, performance and delighters. Missing basics (saving, search where there is a lot of content, undo) make a product feel broken. Delighters (a satisfying interaction, a clever default) make it memorable only when the basics are in place.

## Information architecture

List the **nouns** (the things people manage: accounts, stories, recipes, projects), the **verbs** (what they do to them: add, find, compare, share), and the relationships. The structure of the interface should mirror the nouns and verbs people think in, not the database.

Pick a navigation model that fits the usage:

| Model | Fits | Watch for |
|---|---|---|
| Bottom tab bar (up to five peer destinations) | Frequent switching on phones | Hiding depth; unlabelled icons |
| Sidebar | Many peer sections, expert desktop use | Width on small screens |
| Top navigation | Content sites with a few sections | Overflow as sections grow |
| Hub and spoke | Task-led apps with one home | Getting stuck in a spoke without a way back |
| Linear steps | Rare, ordered, high-stakes tasks (setup, checkout) | Hiding progress; no way back |
| Workspace or canvas | Creative and spatial tools | Discoverability of actions |
| Search and command palette | Supplement for expert tools with many actions | Using it instead of visible structure |

Name things with the words users use. Keep labels short, specific and consistent; one concept, one name, everywhere.

## Roles, journeys and edge cases

Name each **role** and what it may see and do. For each key journey, write: trigger, steps, decision points, where it can fail, how the person recovers, end state. Add moments of truth: the first success, the first error, the first return.

Walk each journey three ways: the happy path, a path with an error or an interruption, and a path with unusual data. Then sweep for edge cases that products in this domain tend to meet:

| Area | Examples |
|---|---|
| Money | Negative or zero amounts, rounding, currencies, refunds, uneven splits |
| Time | Time zones, daylight saving, past and far-future dates, long gaps between visits |
| Names and text | Non-Latin scripts, very long names, single names, emoji, right-to-left text |
| Content volume | Empty, one item, thousands of items, very long titles, missing images |
| Network | Offline, slow, partial responses, retries |
| Collaboration | Simultaneous edits, removed members, permission changes |
| Data lifecycle | Import errors, duplicates, deletion and retention, export |
| Accessibility | Screen reader, keyboard only, 200 percent zoom, larger system text |

## Success criteria

Write observable checks you can actually run, not slogans. "A new person completes the core action in under two minutes without help." "Every data screen has loading, empty and error states." "The core flow works with keyboard only." Without analytics, say how you will check: a five-person task test, a recorded walkthrough, an automated flow test. With analytics, prefer behaviour (task completion, return after a week) over vanity counts (page views). Success criteria for engagement should reflect benefit to the person, not time spent.

## Weak and strong framing

| Weak | Strong |
|---|---|
| "Build a habit tracker with streaks." | "People who start a good habit often quit within three weeks because one missed day feels like failure. Outcome: keep a habit through a bad week. Core action: mark today's effort, however small." |
| "A sales dashboard." | "Regional managers decide every Monday which accounts need attention. The job is 'tell me what changed and what to do' in under two minutes." |
| "An app for students to save money." | "Students split rent and meals, and the friction is knowing who owes what. Outcome: settle up without awkward conversations. Core action: add a shared expense in five seconds." |
| "A beautiful portfolio." | "A photographer's visitors are art buyers deciding in seconds whether to enquire. The site's job is to show three series at full quality and make enquiring one step." |
