# Quality gates

> **Read when:** verifying work before delivery, scoring or comparing quality, or writing the quality report. **Produces:** `assets/templates/quality-report.md` with pass, fail or unverified per gate, a creative and technical review, and an evidence trail. **Skip when:** nothing was made or changed.

## Contents
- [Four layers](#four-layers)
- [A. Hard gates](#a-hard-gates)
- [B. Creative review](#b-creative-review)
- [C. Technical review](#c-technical-review)
- [D. Human validation](#d-human-validation)
- [Internal rubric](#internal-rubric)
- [Evidence and honesty](#evidence-and-honesty)

## Four layers

Keep them separate. A: hard gates, pass or fail. B: creative quality, judged. C: technical quality, measured and reviewed. D: what real people did. A strong B never offsets a failed A: an attractive screen of a broken flow is a broken product.

## A. Hard gates

Apply the gates that fit the deliverable (a design-only spec has no runtime gates). Each result is pass, fail, unverified or not applicable, with evidence.

| Gate | How to verify |
|---|---|
| Core user flows complete | Run each flow end to end, including one error path |
| Controls work; navigation is real | Click every button and link; no dead ends or placeholders |
| No broken assets | `python scripts/check_assets.py scan .` and load the page |
| No unresolved critical runtime errors | Read the console and server logs during the flows |
| Data handled correctly; no obvious data loss | Reload, go back, submit twice, lose connection |
| No unintended destructive behaviour | Review destructive paths; confirm or undo exists |
| Responsive | Inspect the viewports that matter and at 320 CSS px |
| Text readable | Look at it at real sizes and 200 percent zoom |
| Contrast adequate | `python scripts/contrast_check.py tokens FILE` or `pair`, plus text over images by eye |
| Keyboard operable, focus visible | Tab through everything, use Escape and Enter |
| Semantic structure and accessible forms | Landmarks, headings, labels, errors announced |
| Screen-reader basics | Names, roles, values for custom controls; automated check as a supplement |
| Reduced motion | Emulate the preference and re-run the flows |
| Honest representation | Mocks labelled; completion level matches evidence; no invented data or proof |
| Security and privacy basics | No secrets in client code, minimal data, safe inputs |
| Existing functionality preserved | Run existing tests and core behaviours before and after |
| Accessible error recovery | Errors say what to do, keep input, and are reachable by keyboard |
| No unauthorised external actions | Nothing published, paid, sent or deployed without permission |

## B. Creative review

Judge each with one line of evidence.

| Criterion | Weak | Strong |
|---|---|---|
| Originality and concept | Category cliché | A product-specific idea visible in behaviour |
| Product relevance | Decoration unrelated to the task | Every choice serves audience and task |
| Art direction and identity | Mixed styles, stock art | One coherent kit that survives every screen |
| Typography | Default face, weak scale | A chosen voice with clear hierarchy |
| Composition, spacing, hierarchy | Even weight everywhere | A focal point and a readable order |
| Artwork and colour | Unrelated or muddy | Consistent, meaningful, restrained |
| Signature elements | None, or ten | A few that recur and earn their place |
| Emotional relevance | Tone fights the moment | Register fits each moment |
| Restraint and craft | Noise, loose details | Nothing to remove, details finished |
| Content and interaction | Filler copy, generic feedback | Specific words, distinct behaviour |
| Long-term usability | Delight decays into friction | Still good on the hundredth visit |

## C. Technical review

Maintainability (structure, naming, no dead code), responsive and rendering quality, performance against the budget, dependency justification, data correctness, interaction reliability, accessibility implementation, loading and error behaviour, asset loading, compatibility with the stated browsers or platforms, and tests that exercise the change.

## D. Human validation

State what happened. "A five-person task test: three of five completed the first action without help" or "Not done." If not done, propose the test: who, three tasks, how success is measured, what result would change the design. Never invent participants, quotes or results.

## Internal rubric

A custom internal rubric to compare versions and find weak spots. It is not an award system, and a high self-score proves nothing on its own.

| Category | Weight |
|---|---|
| Product value and usability | 15 |
| Originality and creative concept | 12 |
| Visual craftsmanship | 12 |
| Art direction and brand identity | 10 |
| Motion and interaction quality | 8 |
| Functional correctness | 8 |
| Emotional relevance | 7 |
| Accessibility | 7 |
| Responsive experience | 6 |
| Content and storytelling | 5 |
| Technical performance | 5 |
| Longevity and consistency | 5 |
| **Total** | **100** |

Rules: score each category from 0 to its weight, with evidence. If a category does not apply (a utility with no story content; a static poster with no motion), remove it and renormalise: total earned divided by the applicable weight, times 100. Example: content not applicable leaves 95; 79 earned of 95 is 83. Do not award points for having a mascot, animation or decoration; a restrained, character-free product can score at the top. Unverified items score nothing and are listed. A failed hard gate is reported first and is not hidden by the total. Where possible, have a person who did not build it review, or compare blind against an alternative.

## Evidence and honesty

For each claim, record: claim, method, result, artefact (command output, screenshot path, test name, or an observation you made). Words like "polished", "accessible" and "fast" without evidence are opinions; label them as such. If a check could not run (no browser, no network, no credentials), say which and why, and what would verify it. Distinguish a problem you introduced from one that existed, and do not hide either. When you review your own work, say that it is a self-review.
