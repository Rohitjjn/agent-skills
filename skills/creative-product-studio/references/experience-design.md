# Experience design

> **Read when:** designing flows, navigation, forms, dashboards, onboarding, settings or any state a screen can be in; or checking accessibility, keyboard behaviour and internationalisation. **Produces:** a screen and flow inventory with a state matrix (`assets/templates/screen-and-flow-inventory.md`). **Skip when:** a QUICK change touches no flow, state or structure.

## Contents
- [Principles](#principles)
- [Navigation and wayfinding](#navigation-and-wayfinding)
- [Onboarding](#onboarding)
- [Forms and data entry](#forms-and-data-entry)
- [Search, filter, sort](#search-filter-sort)
- [Dashboards](#dashboards)
- [Settings, authentication, checkout](#settings-authentication-checkout)
- [Mobile and responsive behaviour](#mobile-and-responsive-behaviour)
- [Keyboard, focus and semantics](#keyboard-focus-and-semantics)
- [Internationalisation and right-to-left](#internationalisation-and-right-to-left)
- [State coverage](#state-coverage)
- [Error prevention and recovery](#error-prevention-and-recovery)
- [Usability evidence](#usability-evidence)

## Principles

Reduce cognitive load: show what is needed now, recognise rather than recall, chunk related things, give sensible defaults, and reveal complexity progressively. Make the system's state visible, speak the user's language, keep consistency inside the product and with platform conventions, let people undo, and prevent errors before explaining them. Design for the first use and for the thousandth.

## Navigation and wayfinding

People should always know where they are, how they got there, and how to go back. Show the current location in the navigation (a selected state with more than colour). Keep names consistent with page titles. Use breadcrumbs only for deep hierarchies. Keep primary navigation stable across screens; changing it on every page forces relearning. On phones keep at most five bottom destinations, label icons, and keep the back path predictable (including the system back gesture or button). Deep links should land somewhere meaningful with the path back to the parent.

## Onboarding

Deliver value before you ask for effort. Prefer learning by doing over tours: a first task with a sensible default, hints at the moment they apply, and an easy skip. Ask for an account, a permission or a preference only when it is needed, and say why. Show onboarding once, never again after completion, and let people revisit it from help. Do not gate the product behind a long setup. Measure it by the time to first success.

## Forms and data entry

- One column, visible labels above fields, a clear grouping and a logical order. Placeholders are examples, not labels.
- Ask only for what you need, and say why for anything sensitive.
- Validate when it helps: after the person leaves a field or on submit, not on every keystroke for an unfinished entry. Keep what was typed when an error appears.
- Errors sit next to the field, say what to fix, and are announced to assistive technology (an error summary at the top that links to each field helps long forms).
- Use the right input types and `inputmode`, and the right `autocomplete` tokens, so phones show the right keyboard and browsers can fill. Use at least 16 px text in inputs on iOS.
- Show formats by example ("12 March 2026"), accept reasonable variants, and parse for the person instead of rejecting.
- Primary button states its outcome ("Create account"), shows progress when working, and prevents double submission.
- Save drafts of long entries; warn before discarding.

## Search, filter, sort

Search tolerates typos and shows what matched; an empty result says what to change and offers a way out. Filters show the active set, how many results remain, and a one-step reset. Sort offers the few orders people actually use, with a default that matches the main task. Persist these choices when people return to the same list, and put them in the URL when sharing makes sense.

## Dashboards

A dashboard answers questions; it is not a wall of cards. Start from the three or four questions a person asks, and order the page: what needs attention, how things are trending, then detail. Show units, time ranges and freshness. Choose charts by the question: comparison (bars), change over time (lines), part to whole (a few segments at most, or a table), distribution (histogram), relationship (scatter). Keep scales honest (bars start at zero). Provide a table or text equivalent for each chart. Handle zero, partial and very large values, and long labels. Density controls belong only where audiences split, such as analysts versus executives.

## Settings, authentication, checkout

Settings group by what people want to do, not by system structure, with safe defaults and instant, visible effect where possible. Use established authentication approaches and libraries (do not invent your own), make sign-in forgiving (clear errors, easy recovery, support for password managers), explain what a permission is for, and never require an account for something that does not need one. Checkout shows the full price early, keeps the form short, supports guest paths where the business allows, confirms what will happen, and recovers gracefully from failure with the cart intact.

## Mobile and responsive behaviour

Place frequent actions in reach of a thumb, keep targets at 44 by 44 pt (Apple) or 48 by 48 dp (Material) or more (the WCAG 2.2 AA minimum is 24 by 24 CSS px), and avoid gestures as the only route: every swipe needs a visible alternative. Respect safe areas, system text size and orientation. Design for interruption and for poor connectivity. Adapt to the pointer: hover is a bonus, never the only way to reveal something. Choose breakpoints where the content breaks, not at device names, and recompose rather than shrink (see `aesthetic-craft.md`).

## Keyboard, focus and semantics

- Everything operable by pointer is operable by keyboard, in a logical order that follows the visual order.
- Focus is always visible, with at least 3:1 contrast against its surroundings and a thickness of about 2 CSS px; focus is never hidden behind sticky headers or banners.
- Use native elements first (`button`, `a`, `input`, `dialog`, `details`). Add ARIA only to fill gaps, and match the documented patterns when you do.
- Modals trap focus, close on Escape, and return focus to what opened them. Menus and tab sets use arrow keys with a single tab stop.
- Landmarks (`header`, `nav`, `main`, `footer`), one `h1`, headings in order, a skip link on pages with repeated navigation.
- Names, roles and values for custom controls; status changes announced with live regions; icon-only buttons have accessible names.
- Respect `prefers-reduced-motion`, `prefers-color-scheme` and `prefers-contrast` where relevant, and offer in-app controls for people who cannot set them system-wide.
- Never remove zoom. Support 200 percent text size and user text-spacing overrides.

## Internationalisation and right-to-left

Design with text that grows (30 to 40 percent or more), wraps and changes script. Use logical properties (`margin-inline-start`, not `margin-left`) so right-to-left layouts mirror, mirror directional icons (arrows, back) but not logos, clocks or media controls, and isolate mixed-direction text. Format dates, numbers and currency with the platform's `Intl` APIs. Use plural rules, not `+ "s"`. Pick fonts that cover every script you support and test long words. Keep locale and language separate from region. For right-to-left products, test the whole flow in that direction, not just the layout.

## State coverage

Every data-bearing screen answers every state it can be in. Mark each cell done, not needed (with a reason) or todo in the inventory.

| State | What good looks like |
|---|---|
| Loading | A skeleton or progress that matches the final layout; show nothing for under about 300 ms, a skeleton or spinner after that, determinate progress when you know the total; explain long waits |
| Empty, first use | Says what belongs here, why it is empty, and how to start |
| Empty, no results | Says what was searched, offers to change filters, offers a way out |
| Empty, cleared | Confirms the clear, with undo where possible |
| Error | Plain explanation, what is safe, a retry, a route to help; keep entered data |
| Offline | Says so, keeps working where it can, queues changes, shows sync status |
| Permission denied | Explains the consequence and offers an alternative |
| Disabled | Shows why and how to enable it, not a silent grey control |
| Partial data | Shows what exists, marks what is missing |
| Long content | Wraps or truncates with a way to read all; tests with real long strings |
| First-time | Gentle guidance |
| Returning | Restores context; skips the introductions |
| Success | Confirms the outcome and the next step without drama |

## Error prevention and recovery

Prevent first: constrain inputs, give defaults, disable only with an explanation, and make dangerous actions hard to hit by accident. Then recover: prefer undo to confirmation for reversible actions (it is faster and does not train people to click through); reserve confirmation for irreversible, high-cost actions and name the consequence in it. Autosave drafts, warn before losing unsaved work, make actions idempotent so retries do not duplicate, and never lose a person's input to an error.

## Usability evidence

Heuristic review catches the obvious problems cheaply. Real people catch the rest: five task-based sessions with the target audience typically reveal most major issues in a design iteration. Without participants, state that the usability claims are heuristic and unverified, list the assumptions that need testing, and propose a short test plan (tasks, success measures, what would change your mind). Never report test results you did not observe.
