# Worked examples: extending an identity, and redesigning without breaking logic

Both projects are invented. The point is the order of operations.

## A. Add a pricing page to an existing product

**Request:** "Add a pricing page to our app. Keep it consistent."

**Orient before asking.** The repository has server-rendered templates, a stylesheet with custom properties for colour and spacing, a header and footer partial, buttons with two variants, an existing marketing page, and no Product DNA.

**Route:** EXTEND, autonomy STRICT, depth STANDARD.

**What it asks (one question, because it cannot be found):** "What are the plans, prices and limits? I'll build the layout with clearly marked placeholders if they are not final." No question about style: the existing system answers it.

**Decisions, all from evidence**
- Reuse the header, footer, button variants, type scale and spacing tokens; add no new colours. If a highlighted plan needs emphasis, use the existing accent and a label, not a new gradient.
- Plans as a comparison that collapses into stacked cards on phones, with the same feature order in each.
- Copy follows the existing voice (short, plain). No invented testimonials, customer logos or "most popular" badges unless true.
- The call to action links to the existing sign-up route.

**Checks:** run the project's tests before and after; `token_drift.py` shows no new off-system colours; keyboard and contrast pass; 320 px layout; existing pages unchanged.

**Saved:** a short DNA is offered, not forced, describing the tokens found (`provenance: project`) so the next session starts from facts.

**Not done:** no rebrand, no redesign of the marketing page, no payment integration (separate request with its own approvals).

## B. Redesign a generic admin interface without changing what it does

**Request:** "Our internal admin looks like every template. Make it much better, but don't touch how it works."

**Audit first** (`references/anti-generic.md`): twelve equal metric cards answer no question; three greys and four radii differ by accident; the primary action on the orders screen is the same weight as export; loading and empty states are missing; the sidebar labels are database names.

**Route:** REDESIGN, autonomy CREATIVE with a hard constraint: business logic, routes, data and permissions unchanged. Depth PREMIUM. Archetypes: enterprise software, dashboards.

**Plan**
1. Record the baseline: test results, routes, screenshots of the five busiest screens, the actions each performs.
2. Tokens first (the existing colours, made into roles; one radius; one spacing scale). No component library swap.
3. Hierarchy: the dashboard answers "what needs attention", then "trend", then detail. Tables replace card walls; the primary action is visibly primary; export is secondary.
4. States: loading, empty, error for each data view. Labels renamed to users' words, with the old routes and identifiers kept.
5. Pilot the orders screen, review, then apply.

**Signature, quietly:** a single status rail that uses the same shape and word for "waiting", "blocked" and "done" on every screen, so status is read at a glance. No mascot, no illustration, no animation beyond state feedback.

**Proof that logic did not change:** the same tests pass, the same requests are sent for each action (checked in the network log), permissions unchanged, and a diff that touches templates and styles only. Anything that needed a logic change is listed for the owner instead of done.

**Before and after, in words:** a user used to scan twelve cards to find one problem; now the first block lists the three orders that need action, with the reason.
