# Design decisions: NAME

An append-only log. When a decision changes, add a new row that supersedes the old one, so the reasoning survives. Provenance matters: a user requirement and a studio suggestion are not the same kind of decision.

Provenance values: **user** (explicit), **project** (found in code, brand or docs), **inferred** (reasoned from evidence), **studio** (your craft call), **delegated** (the user handed it to you).

| ID | Date | Area | Decision | Why | Provenance | Reversible | Status | Supersedes |
|---|---|---|---|---|---|---|---|---|
| d1 | | | | | | yes or no | active | |

## Open questions
| Question | Impact if wrong | How it will be settled |
|---|---|---|
| | | |
