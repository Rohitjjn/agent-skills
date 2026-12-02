# Agent Skills

Reusable, modular instructions for coding agents. Each skill lives under skills/<name>/ and is discovered through its SKILL.md.

## Available skills

| Skill | Purpose |
|---|---|
| frontend-designer | Design, architect, implement, and verify distinctive marketing sites and product interfaces. |

## Frontend Designer v3

This is an extensive, Apache-2.0-attributed derivative of Anthropic's frontend-design skill, expanded with:
- visual direction and subject-specific design method;
- product interface architecture for dashboards and multi-screen apps;
- interaction contracts, state coverage, and interface writing;
- frontend engineering and maintainability guidance;
- role-based design review council (real subagents when available, clearly labelled reasoning passes otherwise);
- responsive, accessibility, visual, and functional QA;
- screenshot tooling and controlled evaluation prompts.

The skill deliberately avoids a rigid design formula. It does not require arbitrary numbers of colours, cards, effects, or creative elements. The user's brief, user job, coherence, and quality floor govern decisions.

## Repository layout

skills/frontend-designer/
- SKILL.md
- NOTICE.md
- LICENSE.txt
- references/
  - anti-generic.md
  - creativity.md
  - design-direction.md
  - frontend-engineering.md
  - interaction-systems.md
  - product-interfaces.md
  - quality-review.md
  - review-council.md
- scripts/screenshot.mjs
- tests/evaluation.md
- tests/prompts.md

## Install

    git clone https://github.com/Rohitjjn/agent-skills.git
    cd agent-skills
    npm install
    bash scripts/install.sh

To install into one custom agent discovery directory:

    bash scripts/install.sh --target "$HOME/.cursor/skills"

The installer links skill directories containing SKILL.md into Claude Code and OpenCode by default. Existing destinations are left untouched.

## Screenshot verification

Install Chromium once:

    npx playwright install chromium

Capture fold and full-page screenshots at mobile, tablet, and desktop sizes:

    node skills/frontend-designer/scripts/screenshot.mjs http://localhost:5173 --label review

The script writes screenshots and a JSON heuristic report. Use --strict to fail on JavaScript errors or horizontal overflow. The report does not calculate colour contrast, certify WCAG conformance, or replace manual visual and interaction review.

## Controlled skill evaluation

See skills/frontend-designer/tests/prompts.md and evaluation.md. Compare skills in fresh workspaces with the same model, tools, budget, and prompt. Record immutable skill commits, confirm skill loading, score blind where practical, and run at least three trials before claiming a consistent winner.

## Attribution

The frontend-design foundation is derived from Anthropic's Apache-2.0-licensed skill. See skills/frontend-designer/NOTICE.md and LICENSE.txt. This project is an independent derivative, not an official Anthropic product or endorsement.
