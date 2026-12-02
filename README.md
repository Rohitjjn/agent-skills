# Agent Skills

A small collection of reusable agent instructions. Each skill lives under `skills/<name>/` and is discovered through its `SKILL.md`.

## Repository layout

```text
.
├── package.json
├── scripts/
│   └── install.sh
└── skills/
    └── frontend-designer/
        ├── SKILL.md
        ├── references/
        │   ├── anti-generic.md
        │   └── creativity.md
        ├── scripts/
        │   └── screenshot.mjs
        └── tests/
            └── prompts.md
```

## Available skills

| Skill | Purpose |
|---|---|
| `frontend-designer` | Plans, designs, builds, and verifies distinctive websites, landing pages, dashboards, web-app interfaces, and components. |

### How the frontend-designer skill works

The skill grounds decisions in the product's subject and audience, then presents a two-pass design plan **before writing frontend code**. Pass one defines a compact palette, typography, layout wireframe, alignment, principles, and 2–3 creative ideas. Pass two challenges generic defaults, checks the brief and uniqueness tests, and records revisions. Only then does implementation begin.

Its creativity layer starts with the product's real-world materials, vocabulary, rituals, and visual language. It develops a small set of subject-specific ideas, chooses one signature moment plus supporting details, and prefers native techniques. External libraries and assets are optional, licence-checked, and noted at delivery. Creativity never outranks clarity, the main user task, accessibility, or performance.

## Install

```bash
git clone https://github.com/Rohitjjn/agent-skills.git
cd agent-skills
npm install
bash scripts/install.sh
```

The installer links every skill folder containing `SKILL.md` into Claude Code and OpenCode skill directories. Use `bash scripts/install.sh --target "$HOME/.cursor/skills"` for a custom discovery directory. Existing destinations are intentionally left untouched.

## Screenshot verification

Install Chromium once:

```bash
npx playwright install chromium
```

Run the verifier against a URL or local HTML file:

```bash
node skills/frontend-designer/scripts/screenshot.mjs ./index.html
node skills/frontend-designer/scripts/screenshot.mjs http://localhost:5173 --label review
```

It writes full-page and above-the-fold screenshots at 375px and 1280px under `screenshots/`, then prints JSON covering console errors, horizontal overflow, and images without alt attributes. Open the fold images and inspect them; the report does not assess visual quality or calculate contrast.

## Quick test prompts

See `skills/frontend-designer/tests/prompts.md` for landing-page, dashboard, and redesign smoke-test prompts.

## Adding a skill

Add `skills/<skill-name>/SKILL.md`. Optional `references/`, `scripts/`, `tests/`, and `assets/` directories can hold material used by that skill. The installer discovers skills from `SKILL.md`; it does not depend on a fixed folder layout.
