# Evaluation protocol

## Purpose

Determine whether a skill change improves actual frontend outcomes, rather than merely making its instructions longer or more persuasive.

## Experimental controls

For each pair, use the same model version and reasoning setting, agent harness and tool capabilities, fresh isolated workspaces from the same starter state, user prompt, assets, data, package versions, constraints, time/token/tool-call budget, and immutable skill commit. Confirm skill retrieval/load before work begins. No cross-run code, screenshots, or critique may be shared.

If the skill is not loaded, the run is invalid. If one run receives more time or tools, do not treat the comparison as controlled.

## Review process

1. Capture final screenshots at matching mobile, tablet, and desktop viewport sizes.
2. Inspect first viewport and full page.
3. Run the same task scenarios against both implementations.
4. Review code and test output separately from visual screenshots.
5. Score blind using the rubric in prompts.md.
6. Repeat at least three times per skill and compare median and spread.
7. Record regressions as well as improvements.

## Interpretation

A single win is a useful signal, not proof. A skill should be considered improved only when it raises median quality across relevant task classes without unacceptable regressions in accessibility, functionality, responsiveness, or engineering reliability.

Do not optimise the rubric itself to favour the new skill after seeing results. Freeze the rubric before the next comparison.
