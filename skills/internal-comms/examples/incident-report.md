## Instructions
You are writing a post-incident report. These are defaults for when the company has no template; if the user has one, use theirs.

The aim is shared understanding and prevention, not blame. Describe what the systems and processes did, not what a person should have done. Readers are engineers who need the technical story, and leaders who need the impact and the follow-ups.

## Before writing
Confirm the incident's start and end times with their time zone, the services affected, and who is accountable for follow-ups. Gather the timeline from alerts, chat and tickets. Do not guess at a cause that has not been established: label hypotheses as hypotheses.

## Format
**Title:** [service], [plain description of the failure], [date]
**Summary:** two or three sentences: what happened, how long, who was affected.
**Impact:** who and what was affected, with numbers (users, requests, revenue, duration). State what was not affected if that is useful.
**Timeline:** timestamps in one time zone, one line each: detection, escalation, mitigation attempts, resolution.
**Root cause:** what failed and why, including the conditions that let it reach users. Distinguish the trigger from the underlying weakness.
**Resolution:** what stopped the impact, and what permanently fixed it if those differ.
**What went well / what didn't:** detection, response, tooling and communication.
**Follow-ups:** each with an owner and a date. A follow-up with no owner is a wish.

## Guidance
- Write "the deploy skipped the migration check", not "Sam forgot to run the check".
- Keep customer-facing and internal versions separate; the customer version leaves out internal detail and names no individuals.
- Plain, past-tense, factual. Leave out drama and reassurance. The follow-ups provide the reassurance.
