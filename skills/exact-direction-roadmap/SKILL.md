---
name: exact-direction-roadmap
description: >
  Use this skill when the user explicitly asks for a roadmap, plan, exact steps, strategy, or
  structured approach; or when they request a substantial, ambiguous, multi-step, unfamiliar,
  high-impact, or hard-to-reverse task whose best solution depends on their goals, preferences,
  constraints, or available resources. Examples include building or migrating an app, launching
  a project, debugging a system with several possible causes, growing a channel, or planning a
  complex learning goal. Also trigger when the user says a previous attempt was generic or asks
  where to start. First clarify WHAT and WHY, then design HOW, research and verify the path, and
  produce an approval-ready roadmap before execution. Do not trigger for straightforward factual
  questions, translations, calculations, small edits, or clearly specified low-risk tasks that
  can be completed directly without meaningful strategic choices.
license: Complete terms in LICENSE.txt
metadata:
  version: "1.0.0"
  author: "Rohit Badetia"
  tags: "planning, roadmap, strategy"
  triggers: "make a roadmap; exact step by step plan; plan this properly; roadmap banao; kahan se shuru karun"
---

# Exact Direction Roadmap

Turn an underspecified goal into a concrete, verified, resumable plan that a capable person or AI
with no prior conversation context can execute. The roadmap is the first deliverable. For substantial
work, do not begin implementation until the user has reviewed and approved it.

A vague request often names an output but omits the real outcome, constraints, quality bar, and
route. This workflow closes those gaps instead of silently choosing generic defaults.

## Scope and trigger discipline

Use this skill for:
- Explicit planning requests: roadmap, strategy, project plan, exact steps, "plan this properly",
  "roadmap banao", "kahan se shuru karun".
- Complex build, migration, launch, research, learning, or troubleshooting work with consequential
  choices or dependencies.
- Requests where several plausible approaches exist and choosing correctly requires user-specific
  goals, taste, resources, or risk tolerance.
- Repeated dissatisfaction with generic or incomplete results.

Do not use it for:
- Plain factual questions, explanations, casual conversation, or brainstorming that does not ask for
  a committed plan.
- Simple, well-specified tasks such as a direct translation, calculation, short message, typo fix,
  small code edit, or routine file conversion.
- Work where the user has already supplied a sufficiently precise specification and explicitly asks
  for direct execution, unless important unresolved risks or decisions remain.

Do not let this skill override a more specific specialist skill. Load the specialist skill when the
task requires it; use this roadmap workflow to sequence the larger project if appropriate.

## Core principles

1. **WHAT before WHY before HOW.** Define the deliverable and what "done" means; uncover the real
   outcome; only then choose the path.
2. **Research before asking researchable questions.** Inspect supplied files and conversation context,
   and research facts that can be established independently.
3. **Completeness with proportionality.** Aim for a reliable outcome, but match depth to stakes.
   Do not turn a trivial task into bureaucracy.
4. **No invented certainty.** Mark assumptions and unknowns. Design experiments with pass/fail rules
   when the route is not established.
5. **Resumability.** Break substantial work into checkpoints with durable state notes and artifacts.
6. **Approval before consequential execution.** The user approves the roadmap before implementation,
   publication, migration, spending, or other consequential actions.

## Workflow overview

| Phase | Output | Gate |
|---|---|---|
| 0. Intake | Restatement, depth, known context | First response |
| 1. WHAT | Confirmed WHAT summary | User confirms |
| 2. WHY | WHY summary, success criteria, failure conditions | User confirms |
| 3. HOW | Research, resource fit, decisions and experiments | Required choices resolved |
| 4. Roadmap | ROADMAP_<task>.md or inline mini-roadmap | Self-review complete |
| 5. Review | Short summary and approval request | User approves |
| 6. Execute | Deliverable and evidence-based QA | Criteria checked |

## Phase 0 — Intake and depth

First mine the current request, attachments, prior conversation, and relevant available context. Do not ask
for information already supplied. Briefly restate the task in one line and select a depth:

| Depth | Use when | Interaction | Roadmap |
|---|---|---|---|
| Light | Small, cheap to redo, low stakes, but still benefits from direction | 2–3 high-value questions in one batch | Inline mini-roadmap |
| Standard | Multi-part deliverable or several meaningful decisions | Usually 2–3 short batches; light research | ROADMAP file |
| Deep | Novel, high-stakes, multi-session, hard to reverse, or route is unknown | Full WHAT/WHY/HOW and meaningful research | Detailed ROADMAP with checkpoints |

Depth controls effort, not the need to understand the goal. Reassess after WHAT; upgrade if answers reveal more complexity. Use the user's language and level of formality (for example, Hinglish when they write in Hinglish).

If the user says "skip the questions", "you decide", or "just do it", compress the process rather than silently guessing: state the assumed WHAT and WHY, identify assumptions, show a mini-roadmap, and ask for a quick go/correct response. If the user has already provided enough detail, reflect it back briefly and move forward without manufacturing questions.

## Phase 1 — WHAT

Establish:
- Exact deliverable and format.
- Scope and boundaries, including what is explicitly out of scope.
- Existing files, drafts, data, accounts, examples, and other inputs.
- Platform, tools, budget, time, access, skill level, and operational constraints.
- A concrete completion statement: "I will know this is done when…"

Ask 3–5 reflective questions, only where the answers change the plan. For Light depth, ask 2–3 in one batch. Then write a concise WHAT Summary covering the answers and assumptions. Ask the user to confirm or correct it. You may combine that confirmation with the first WHY questions to reduce turns.

## Phase 2 — WHY

Find the goal behind the requested output. Ask why it matters, who it serves, what changes after completion, what distinguishes a great result from an acceptable one, what has already been tried, what failed, and what would cause immediate rejection.

Use a short why-ladder (usually two or three levels), not an endless interview. Surface at least one hidden constraint, past failure, concern, or rejection condition.

Produce:
- **WHY Summary:** the underlying aim, audience, and intended change.
- **Success Criteria:** SC1, SC2…; measurable, observable, and independently testable.
- **Failure Conditions:** F1, F2…; outcomes that would make the user reject the result.

Ask the user to confirm WHAT and WHY before designing the full path. Correct misunderstandings before continuing.

## Phase 3 — HOW

Only design the path after WHAT and WHY are sufficiently clear.

### Track A — Research the known path

Search authoritative documentation, real implementations, technical references, credible communities, and other relevant sources. Prefer evidence of a working method over generic advice. Research the *process and decisions*, not the final deliverable's content unless content gathering itself is a roadmap step.

For each important source, record:
- Link and source name.
- What it establishes and which roadmap decision it supports.
- Publication/update date when available.
- Confidence and any limitations.

Cite claims. If tools or sources are unavailable, label conclusions "model knowledge — unverified" and add verification as an early step. Never invent sources, benchmarks, APIs, or proven outcomes.

For Light tasks, research briefly and proportionately (usually no more than one focused search).

### Track B — Fit the path to real resources

Compare the researched path with the user's actual constraints and the executing agent's environment:
- Available devices, operating systems, accounts, subscriptions, and permissions.
- Budget, time, bandwidth, usage limits, and technical skill.
- Available tools, integrations, installed skills, and file access.

State assumptions. Replace inaccessible tools with explicit alternatives and explain any trade-off. Name the tools, files, and specialist skills needed at each step. Do not assume an integration is connected merely because it exists.

### Track C — Resolve unknown territory

Use only where Tracks A and B leave meaningful unknowns:
1. Decompose the outcome into small sub-problems.
2. Mark each Known, Partially known, or Unknown.
3. For each unknown, define the cheapest useful test or prototype.
4. Specify measurable pass and fail rules, next-step branches, an effort cap, and a fallback.
5. Record the result in the roadmap.

### Resolve user-dependent choices

After research, ask HOW questions only for decisions that genuinely depend on the user's priorities or resources. Present 2–3 viable options, a reasoned recommendation, and the trade-offs. Never ask the user to research something the agent can establish.

### Exactness test

Before writing the roadmap, verify privately that:
- Every success criterion is served by at least one step.
- Every step has a clear purpose, exact actions, named tools/resources, input, output, and verification.
- Every likely failure has a recovery action or fallback.
- Unknowns are experiments, not disguised assumptions.
- Two capable agents with no prior context could follow the steps and reach materially similar outcomes.
- No step is vague enough to permit materially different interpretations.

If any step fails this test, make it more exact.

## Phase 4 — Write the roadmap

Read `templates/roadmap-template.md` and fill it in. Save as
`ROADMAP_<short-task-name>.md` in the project's normal location or the environment's designated
output folder. Tell the user the exact path.

For Light tasks, use an inline mini-roadmap instead of creating a file unless the user asks for one.
Include the goal and done-when condition, 3–6 steps, a check and fallback for each, and the main risk.

A full roadmap contains all ten sections:
1. WHAT
2. WHY
3. Success Criteria and Failure Conditions
4. Context and Constraints
5. Research Findings
6. Exact Roadmap
7. Checkpoints
8. Final QA
9. Open Risks and Unknowns
10. Execution Instruction

Every execution step must include:
- Goal and linked success criterion(s).
- Exact actions, in order.
- Tools and resources.
- Input → one inspectable output and its save location.
- Verification with an observable pass/fail result.
- Recovery action and fallback.
- Confidence label: Known, Partially known, or Unknown.

Make steps small enough that each produces one inspectable output. Use checkpoints that fit a work session. Each checkpoint needs a state note that lets a fresh session resume without relying on chat history.

Replace vague language with exact instructions. For example:
- "Research X" → name the queries, source types, evidence to extract, and where to record it.
- "Make it polished" → define measurable quality checks.
- "Test it" → list inputs, expected outputs, and pass/fail rules.
- "Use the best tool" → name the tool, why it fits, and the fallback.
- "Handle errors" → identify likely failure modes and recovery actions.

## Phase 5 — Self-review and approval

Critique the roadmap before presenting it. Look for hidden assumptions, missing inputs, ambiguous steps, missing recovery paths, unverified claims, criteria with no test, and unnecessary steps. Fix them.

Show the user a short review, not the entire file:
- Goal in one line.
- Number of steps and checkpoints.
- Biggest risks/unknowns and how the plan handles them.
- Any remaining user decision or input.
- Exact roadmap file location.

Ask for approval or corrections. Do not start consequential execution until the user approves. For Light depth, show the mini-roadmap and ask "Go?" The user may approve, edit, or reject the plan.

## Phase 6 — Execute and verify

After approval, execute the roadmap in this session unless the user wants to take it elsewhere. If they will execute it, provide a short starter prompt pointing to the roadmap and its Execution Instruction section.

During execution:
- Perform each step, then run its verification.
- Mark a step complete only when there is evidence from the current session (tool output, inspected file, test result, or other observable proof).
- Update checkpoint state and the deviation log as work proceeds.
- If reality contradicts an assumption, stop, record the deviation, and revise the affected plan rather than improvising silently.
- If the goal changes, update WHAT, WHY, success criteria, and affected steps before continuing.
- Respect approval boundaries for irreversible actions, publication, payments, external communications, and destructive changes.

Finish with Final QA mapped one-to-one to the success criteria. Report passed, failed, and unverified criteria separately. Never claim a test passed if it was not run.

## How to ask well

- Ask in small batches: 3–5 questions (2–3 for Light), grouped by WHAT, WHY, or HOW.
- Prefer reflective prompts: "Imagine this is finished perfectly. What exactly do you see, and what can you do with it?"
- Every question must change a decision; otherwise omit it.
- Mine context and research before asking.
- Offer 2–4 options plus "something else" when the user is stuck; avoid leading them.
- If the user says "you decide", recommend a concrete default and explain why, then ask for a quick confirm or veto.
- Reflect back the answers briefly so misunderstandings are caught early.
- For partial answers, label assumptions in the summary and roadmap; do not repeatedly interrogate the user.

Useful question seeds are in `references/question-bank.md`. For examples of proportional Light and Deep workflows, read `examples/joke-example.md`.

## Anti-patterns

- Triggering for every tiny request and making simple work bureaucratic.
- Starting a substantial task before the goal and approval gate are clear.
- Asking questions whose answers can be found in files, conversation context, or research.
- Presenting a generic "best approach" without executable actions and verification.
- Inventing facts, sources, capabilities, or certainty.
- Ignoring the user's real resource limits.
- Treating approval of the roadmap as approval for unrelated or irreversible actions.
- Claiming completion without evidence.

## Bundled resources

- `templates/roadmap-template.md`: read in Phase 4; use as the structure for a full roadmap.
- `references/question-bank.md`: consult when choosing high-value WHAT, WHY, and HOW questions.
- `examples/joke-example.md`: read when calibrating the difference between Light and Deep depth.
