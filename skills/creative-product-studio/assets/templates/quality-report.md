# Quality report: NAME

Date, depth, completion level claimed, tools available (browser, image generation, subagents), and who or what performed each review. A pass by the same agent is a labelled self-review, not independent evaluation.

## Hard gates
Result is **pass**, **fail**, **unverified** or **n/a**. Evidence is a command, a screenshot path, a test name or an observation, never an adjective. A failed gate is not offset by a good score elsewhere.

| Gate | Result | Evidence |
|---|---|---|
| Core user flows complete | | |
| Controls do what they say; navigation is real | | |
| No broken asset references | | |
| No unresolved runtime errors in the console | | |
| Data handled correctly; no obvious data loss | | |
| Responsive at the viewports that matter | | |
| Text readable; contrast adequate | | |
| Keyboard operable with visible focus | | |
| Semantic structure and accessible forms | | |
| Reduced-motion behaviour | | |
| Honest representation of what is implemented | | |
| Security and privacy basics (no secrets in client code, minimal data) | | |
| Existing functionality preserved | | |

## Creative review
Originality, concept strength, product relevance, art direction, typography, composition, hierarchy, artwork consistency, colour, signature elements, emotional relevance, restraint, craft, content, interaction personality, long-term usability. One line of evidence each; mark what was not seen.

## Technical review
Maintainability, performance, dependencies justified, data correctness, interaction reliability, loading and error behaviour, compatibility, tests.

## Human validation
Realistic usability test planned or done (task, participants, result), or "not done". Do not report results that were not observed.

## Rubric (internal, not an award standard)
Reweight categories that do not apply and show the arithmetic. Do not award points for a mascot, animation or decoration merely for existing.

| Category | Weight | Score | Evidence |
|---|---|---|---|
| Product value and usability | 15 | | |
| Originality and creative concept | 12 | | |
| Visual craftsmanship | 12 | | |
| Art direction and brand identity | 10 | | |
| Motion and interaction quality | 8 | | |
| Emotional relevance | 7 | | |
| Content and storytelling | 5 | | |
| Responsive experience | 6 | | |
| Accessibility | 7 | | |
| Functional correctness | 8 | | |
| Technical performance | 5 | | |
| Longevity and consistency | 5 | | |

## Defects
Fixed (with before and after evidence), open (severity: blocker, major, minor), and deliberately accepted.

## Not verified
Everything you could not check and why.
