# Brand and voice

> **Read when:** defining or preserving an identity, naming a product, setting tone of voice, writing interface copy, or preparing content for translation. **Produces:** brand and voice entries for the DNA, a vocabulary list, copy for the screens. **Skip when:** an existing brand and voice guide already answers it; apply it instead of reinventing.

## Contents
- [Positioning and personality](#positioning-and-personality)
- [Values as behaviours](#values-as-behaviours)
- [Naming](#naming)
- [Logo direction](#logo-direction)
- [Voice and tone](#voice-and-tone)
- [Content strategy](#content-strategy)
- [Writing the interface](#writing-the-interface)
- [Honest content](#honest-content)
- [Localisation readiness](#localisation-readiness)
- [Governance and evolution](#governance-and-evolution)

## Positioning and personality

Positioning says where the product stands relative to alternatives (see `product-intelligence.md`). Personality says how it behaves. Choose positions on a few spectrums instead of collecting flattering adjectives: formal to casual, serious to playful, restrained to expressive, authoritative to peer, traditional to contemporary, plain to literary. Three to five traits is enough.

Make each trait operational with a "this, not that" pair, because an adjective nobody can test decides nothing. "Warm: 'You read that on your own', not 'Great job!'" "Exact: 'Payment failed: card declined by your bank', not 'Oops, something went wrong'." If you cannot write the pair, the trait is decoration.

## Values as behaviours

A value is real when it constrains a decision. "Respect" becomes: no dark patterns, no unsolicited notifications, easy export and deletion. "Clarity" becomes: plain words, one primary action per screen, errors that say what to do. "Craft" becomes: no placeholder art, no inconsistent states. List three to five values and the behaviour each rules in and out.

## Naming

Only when asked, or when the product has no name. A name must be short enough to say and remember, pronounceable and spellable by the audience in the languages they use, distinct from the category's habitual names, and free of unfortunate meanings in the languages that matter. Work in families, for example descriptive, evocative, coined, compound, and offer three to five candidates with a line of reasoning each.

You usually cannot verify trademark, domain or handle availability, and a name is not cleared because it feels fresh. Say that, avoid names close to established brands or that claim something the product cannot deliver, and recommend a trademark search and legal advice before commitment. Never present a candidate as available or cleared.

## Logo direction

Decide the form: wordmark, symbol, monogram or a combination. Derive it from the name and the thesis, not from a stock shape. Construct it from a few geometric decisions on a grid so it can be redrawn, and test it before you like it: one colour, 16 px, reversed on dark, on a photograph, inside a circle (avatar crop). Distinctive letterforms and a clear idea beat generic swooshes, gradient orbs and letters in boxes. Deliver as SVG with the construction noted. Do not imitate an existing mark, and do not claim legal clearance.

## Voice and tone

**Voice** is the constant personality; **tone** changes with the moment. People forgive playfulness in a success message and resent it in a failed payment. Write a tone map for the moments the product has:

| Moment | Calm wellbeing app | Finance app | Developer tool |
|---|---|---|---|
| Success | "Saved. Take a breath." | "Payment sent. It arrives by Tuesday." | "Saved." |
| Error | "That didn't save, but what you wrote is safe. Try again?" | "We couldn't send the payment. No money left your account. Try again, or call us." | "Connection refused at 127.0.0.1:5432. Is the database running?" |
| Empty | "Nothing here yet. Start with one line." | "No transactions yet. They appear here once you link an account." | "No items. Create one with `new`." |
| Destructive confirm | "Delete this entry? You can restore it for 30 days." | "Cancel this transfer? It has not left your account yet." | "Delete 3 files? This cannot be undone." |
| Welcome back | "Welcome back. Pick up where you left off." | "Welcome back. Nothing needs your attention." | (nothing) |

## Content strategy

Before designing screens around content, decide what content the product needs, who writes and maintains it, how it stays current, and what happens when it is missing or late. Order it by what the reader needs first: the answer or action, then the support, then the detail. Design with realistic lengths and real examples, because a layout that only fits tidy filler breaks on the first real entry. Give recurring content (tips, stories, listings) a structure with named fields, so it can grow without redesign.

## Writing the interface

- **Buttons and links** begin with a verb and name the outcome: "Save changes", "Delete 3 files", "Read the pricing details". Never "OK" for a consequential choice, never "Click here".
- **Navigation labels** are the user's words, short, and consistent: one concept, one name, everywhere.
- **Sentences** carry one idea, put the important part first, and use sentence case unless the brand has a reason not to.
- **Errors** say what happened, why when known, and what to do next, without blame: not "You entered an invalid email" but "That email address looks incomplete". No jokes where money, data or time was lost.
- **Empty states** say what belongs here, why it is empty, and the first step, with the primary action beside it.
- **Success** confirms the result and, if useful, the next step. Do not celebrate the trivial.
- **Loading** states what is happening when it takes more than a couple of seconds.
- **Permission requests** are made in context with the benefit stated, and the product still works, with a clear alternative, when the answer is no.
- **Destructive confirmations** name the thing and the consequence. Prefer undo to confirmation dialogs when the action can be reversed.
- **Placeholders** are examples, never labels.
- **Numbers, dates, currencies** are formatted for the person's locale.

Treat microcopy as product design: it is often the most-read text in the product.

## Honest content

Do not fabricate testimonials, customer logos, press mentions, awards, security badges, user counts or statistics, and do not write promises the product cannot keep ("AI-powered", "secure", "instant" are claims and must be true and specific). Realistic sample content is fine when it is plausible and fictional and is marked as sample or placeholder. A landing page with no real proof should say less and show the product instead.

## Localisation readiness

Even a single-language product benefits from being ready:

- Keep strings out of the layout code and out of images.
- Never build sentences by concatenating fragments; use whole strings with named placeholders.
- Allow 30 to 40 percent text expansion (some languages need more) and test long words.
- Use proper plural rules (for example `Intl.PluralRules`) instead of adding "s".
- Format dates, numbers and currency with the platform's internationalisation APIs.
- Avoid idioms, puns and culture-bound references in core flows, and avoid gendered wording where a neutral phrase exists.
- Use logical CSS properties so right-to-left layouts mirror correctly, and mirror only directional icons.
- Check that name fields accept the scripts, lengths and single-name patterns of your audience.

## Governance and evolution

Give future work a short checklist before a new feature ships: Does it follow the thesis? Does it use the vocabulary? Is the tone right for this moment? Is the artwork consistent? Does motion stay inside the budget? Separate the stable identity (thesis, silhouette, colour roles, voice) from expression that may evolve (illustration subjects, seasonal accents, campaigns). Mark temporary variants with an expiry in the DNA so they do not harden into the identity.
