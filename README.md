# Agent Skills

A small, extensible directory of reusable agent instructions and supporting files. Each skill lives in its own folder under `skills/` and is described by a `SKILL.md`; link or copy a skill into the discovery directory used by your agent.

## Repository architecture

```text
.
├── package.json                  # Optional npm dependencies and helper commands
├── scripts/
│   └── install.sh                # Symlink skills into agent discovery directories
└── skills/
    └── frontend-designer/
        ├── SKILL.md              # Skill identity, rules, and workflow
        ├── references/           # Design and review guidance loaded per workflow step
        ├── assets/               # Design brief template and Pretext starter
        └── scripts/
            └── screenshot.mjs    # Chromium screenshot and automated-check utility
```

## Available skills

| Skill | Purpose and workflow | Supporting files |
|---|---|---|
| `frontend-designer` | Guides an agent through designing, building, or redesigning websites, web apps, dashboards, and UI components. It prioritizes the user's brief, five-second clarity, a distinct reason to visit, uniqueness, thoughtful delight, and a responsive/accessibility quality floor. The workflow gathers design input and palette approval when needed, fills a design brief, chooses a few craft principles, plans and reviews the layout, builds with CSS tokens, then critiques screenshots and iterates before delivery. | `assets/design-brief-template.md`; `assets/pretext-starter.ts` for optional advanced text wrapping, streaming chat, kinetic type, or multilingual layouts; references for the priority rules, design input/palettes, craft principles, AI-slop checklist, Pretext layouts, and final critique; `scripts/screenshot.mjs` for browser verification. |

### Frontend screenshot verification

`screenshot.mjs` accepts a URL or local HTML path and captures 375px mobile and 1280px desktop views, including fold, reduced-motion, and desktop keyboard-focus screenshots, plus a JSON checks report. `--tablet` adds 768px captures. Other options include `--out <dir>`, `--label <name>`, `--wait <ms>`, `--scale <n>`, `--root <dir>`, `--no-server`, `--strict`, and `--help`. It checks layout overflow, network/console errors, tap targets, fonts, images, semantics, motion, and keyboard focus; checks are heuristics and do not calculate color contrast.

The script's documented setup is `npm install -D playwright` followed by `npx playwright install chromium`. It can load `playwright` or `playwright-core`. The optional Pretext starter is documented and API-checked against `@chenglou/pretext` 1.0.0. Use the script's `--help` for its current CLI reference.

## Installation and usage

### 1. Clone and install npm dependencies

```bash
git clone https://github.com/Rohitjjn/agent-skills.git
cd agent-skills
npm install
npx playwright install chromium
```

Playwright's Chromium install is required only when running the screenshot verifier. The Pretext package is used only if you adopt `assets/pretext-starter.ts` in a project.

### 2. Install skill links

The installer links every directory under `skills/` containing `SKILL.md` into both the default Claude Code and OpenCode user skill directories:

```bash
bash scripts/install.sh
```

To link skills into one custom discovery directory instead:

```bash
bash scripts/install.sh --target "$HOME/.cursor/skills"
```

Existing destinations are skipped and left unchanged. To install elsewhere, choose the directory recognized by your agent; for example, use `~/.claude/skills/` for Claude Code, `~/.config/opencode/skills/` for OpenCode, `.cursor/skills/` for Cursor, or `.github/skills/` for GitHub Copilot. The installer does not overwrite existing files or directories.

### 3. Link a skill manually

From the repository root, create a link in the desired agent directory. Example for Claude Code:

```bash
mkdir -p "$HOME/.claude/skills"
ln -s "$PWD/skills/frontend-designer" "$HOME/.claude/skills/frontend-designer"
```

For a project-local Cursor skill, use `.cursor/skills/` instead. For OpenCode, use `~/.config/opencode/skills/` or a project-local `.opencode/skills/` directory. For GitHub Copilot, use `.github/skills/`. Ensure the link points to a folder containing `SKILL.md`.

### 4. Run screenshot verification

```bash
npm run screenshot:frontend -- ./path/to/index.html --strict
# Or check a running site:
npm run screenshot:frontend -- http://localhost:5173 --tablet
```

By default, screenshots and `report.json` are written to `screenshots/` in the current working directory. Review every screenshot; the automated report does not replace visual inspection or a separate contrast check.

## Contributing / adding skills

Add a directory under `skills/` with a descriptive, stable name and a `SKILL.md` containing the agent-facing instructions and the skill's purpose. Keep supporting material close to the skill and reference it from `SKILL.md`:

```text
skills/<skill-name>/
├── SKILL.md       # Required: instructions and workflow
├── references/    # Optional: detailed guidance loaded when relevant
├── assets/        # Optional: templates, starter code, and other source assets
└── scripts/       # Optional: executable helpers used by the skill
```

Use `references/` for longer material that should be loaded on demand, `assets/` for reusable templates and starter files, and `scripts/` for task-specific tools. Avoid generated output and environment-specific data in committed skill folders. The installer discovers skill directories by the presence of `SKILL.md`; no central registry update is needed.
