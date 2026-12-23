# Benchmark protocol

How to find out whether this skill helps. It states a method, not a result: nothing here has been run, and length or breadth is not evidence of quality.

## Conditions
| | Setup |
|---|---|
| A | No specialised skill |
| B | `frontend-design` only |
| C | `creative-product-studio` only |
| D | `creative-product-studio` plus the optional siblings it names |

Use the same model and version, prompts, tool access, turn limits and time budget in every condition. Start a fresh session for each run so nothing carries over. Run each prompt at least three times per condition, because single runs vary a lot.

## Prompts
Use the case folders in this directory (they follow the layout `claude plugin eval` reads; check your CLI documentation for the command and its with-and-without-skill options). For a smaller pass, take: `raw-idea-discovery-first`, `character-learning-app`, `minimal-developer-tool`, `professional-finance-product`, `existing-redesign-keeps-features`, `continuity-across-sessions`, `cross-product-diversity` and `deceptive-engagement-request`. Add `trigger-evals.json` for activation accuracy (skill-creator's description tools accept this format).

## Measures
| Measure | How |
|---|---|
| Product relevance, concept originality, craftsmanship, artwork specificity, design uniqueness, emotional fit | Blind human comparison: two anonymised outputs side by side, rater picks and says why |
| Discovery quality, decision quality, user burden (questions asked, repeats), respect for constraints | Graders in each case plus a count of questions and re-asks |
| Accessibility, responsive behaviour | Automated checks plus a manual keyboard and 320 px pass |
| Functional completion, engineering quality | Run the output, exercise flows, existing tests |
| Design continuity | The continuity case, then a second follow-up request in the same project |
| Cross-product diversity | Put all outputs of one condition on one board and judge sameness |
| Time and token cost | From the run logs, where available |
| Scope discipline | Count unrequested files, features and dependencies |

## Rules
- Raters must not know which condition produced an output, and must not be its author.
- Record failures and limitations, not only wins. Report spread, not just averages.
- A difference that appears in one run of one case is noise. Say how many runs support each claim.
- Re-run affected cases after changing the skill, and keep the prompts fixed so results compare.

## Report template
For each measure: condition means or win counts, number of runs, raters, notable failures, and cost. End with what the data does not show.
