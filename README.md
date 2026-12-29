# Rohit Badetia's Agent Skills

**A universal agent skill library that is also an installable MCP plugin.** 23 skills written as `SKILL.md` folders, with discovery that loads only the one you need. Python standard library only; no packages to install.

![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776ab)
![MCP](https://img.shields.io/badge/MCP-2026--07--28%20%7C%202025--11--25-6f42c1)
![Claude Code](https://img.shields.io/badge/Claude%20Code-plugin-d97757)
![Gemini CLI](https://img.shields.io/badge/Gemini%20CLI-extension-1a73e8)

Built by [Rohit Badetia](https://github.com/Rohitjjn). Includes upgraded skills originally by Anthropic ([credits](CREDITS.md)). Not affiliated with Anthropic.

## Option 1: Install as an MCP plugin

**Claude Code** (skills plus the MCP server):

```
/plugin marketplace add Rohitjjn/agent-skills
/plugin install rohit-agent-skills@rohitjjn
```

On Claude Code 2.1.275 or later, one line does both: `/plugin install rohit-agent-skills --marketplace Rohitjjn/agent-skills`. All skill descriptions then load into context at start (about 3.6k tokens, measured with `claude plugin details`).

**Gemini CLI** (extension with skills and MCP server):

```
gemini extensions install https://github.com/Rohitjjn/agent-skills
```

**MCP server only** (lightest: nothing loads until a task needs it). Clone the repository, then either print the config for your agent or merge it into your project:

```bash
git clone https://github.com/Rohitjjn/agent-skills.git
cd agent-skills
python3 cli/install.py --setup-mcp                                    # show config for Claude Code, Gemini CLI, OpenCode, Cursor
python3 cli/install.py --setup-mcp --write --project /path/to/project  # merge it in (other servers are kept, old file saved as .bak)
```

Sample files are in [`plugin/examples/`](plugin/examples). The server offers three tools:

| Tool | What it does |
|---|---|
| `list_skills(tag)` | Skills with short descriptions, tags and triggers |
| `match_skills(task_description)` | The best-fitting skill or none, with a confidence level (English and Hinglish keywords) |
| `load_skill(skill_name, file)` | The full `SKILL.md` and its bundled files |

## Option 2: Install with the CLI

```bash
git clone https://github.com/Rohitjjn/agent-skills.git && cd agent-skills
python3 cli/install.py --list
python3 cli/install.py --agent claude                 # ./.claude/skills
python3 cli/install.py --agent gemini --skill pdf     # one skill plus the router
python3 cli/install.py --agent all --global           # Claude Code, Gemini CLI, OpenCode, Cursor, in your home folder
python3 cli/install.py --target ~/path/to/skills      # any other agent's skills folder
```

`sh install.sh ...` does the same. Existing skill folders are kept unless you add `--force`; `--dry-run` shows the plan. Cursor gets native skills in `.cursor/skills` plus a small router rule in `.cursor/rules` (`--legacy-rules` writes one rule per skill for setups without skills support).

- **Android (Termux):** `pkg install python git`, then the commands above.
- **Windows:** use `python cli\install.py ...`. The plugin starts the server with `python3`; if that name is missing, set the `PYTHON` environment variable for Claude Code, or use `--setup-mcp`, which writes your interpreter's full path.
- **claude.ai upload:** `python3 cli/install.py --export-zip pdf` makes a zip without test files (claude.ai rejects skill zips over 200 files).

## How discovery works

[`registry.json`](registry.json) holds each skill's name, path, short description, tags and triggers (about 5k tokens). The [`skill-router`](skills/skill-router/SKILL.md) skill tells an agent to match the request against it, load exactly one `SKILL.md`, and use none when nothing fits. Agents with native skill support already do this for installed skills; the router and `match_skills` matter most through MCP or for agents without it.

`match_skills` is keyword matching, not a language model. On 16 requests it had not been tuned on, it picked the intended skill first 13 times, and it correctly matched nothing for 5 unrelated requests. Treat its answer as a suggestion.

## Skill catalog

| Skill | What it does | Origin |
|---|---|---|
| [`creative-product-studio`](skills/creative-product-studio/SKILL.md) | Turns an idea or existing product into a designed, working product | **Original** · Rohit Badetia |
| [`exact-direction-roadmap`](skills/exact-direction-roadmap/SKILL.md) | Asks the right questions, then writes an exact roadmap before any work | **Original** · Rohit Badetia |
| [`skill-router`](skills/skill-router/SKILL.md) | Picks the one skill that fits a request | **Original** · Rohit Badetia |
| [`unicode-art-creator`](skills/unicode-art-creator/SKILL.md) | Stylish Unicode text and ASCII art | **Original** · Rohit Badetia |
| [`algorithmic-art`](skills/algorithmic-art/SKILL.md) | Seeded generative art with p5.js | Upgraded from Anthropic |
| [`brand-guidelines`](skills/brand-guidelines/SKILL.md) | Applies Anthropic's own brand colours and type | Upgraded from Anthropic |
| [`canvas-design`](skills/canvas-design/SKILL.md) | Posters and static art as PNG or PDF | Upgraded from Anthropic |
| [`claude-api`](skills/claude-api/SKILL.md) | Reference for building with the Claude API and SDKs | Upgraded from Anthropic |
| [`doc-coauthoring`](skills/doc-coauthoring/SKILL.md) | Structured co-writing of documents and specs | Upgraded from Anthropic |
| [`docx`](skills/docx/SKILL.md) | Create, read and edit Word documents | Upgraded from Anthropic |
| [`frontend-design`](skills/frontend-design/SKILL.md) | Distinctive web UI design, with slop and contrast checks | Upgraded from Anthropic |
| [`internal-comms`](skills/internal-comms/SKILL.md) | Status reports, newsletters and incident reports | Upgraded from Anthropic |
| [`mcp-builder`](skills/mcp-builder/SKILL.md) | Build and evaluate MCP servers | Upgraded from Anthropic |
| [`pdf`](skills/pdf/SKILL.md) | Read, create, merge, split and fill PDFs | Upgraded from Anthropic |
| [`pptx`](skills/pptx/SKILL.md) | Create and edit PowerPoint decks | Upgraded from Anthropic |
| [`skill-creator`](skills/skill-creator/SKILL.md) | Create, evaluate and improve agent skills | Upgraded from Anthropic |
| [`slack-gif-creator`](skills/slack-gif-creator/SKILL.md) | Animated GIFs sized for Slack | Upgraded from Anthropic |
| [`theme-factory`](skills/theme-factory/SKILL.md) | Validated colour and font themes for documents and pages | Upgraded from Anthropic |
| [`web-artifacts-builder`](skills/web-artifacts-builder/SKILL.md) | Multi-component claude.ai artifacts with React and shadcn | Upgraded from Anthropic |
| [`webapp-testing`](skills/webapp-testing/SKILL.md) | Browser testing and screenshots with Playwright | Upgraded from Anthropic |
| [`xlsx`](skills/xlsx/SKILL.md) | Create, edit and clean spreadsheets | Upgraded from Anthropic |
| [`academy-guide`](skills/academy-guide/SKILL.md) | Points Claude-product questions to matching Claude Academy courses | Anthropic (tests added) |
| [`discernment-nudge`](skills/discernment-nudge/SKILL.md) | Suggests follow-up checks before you act on advice or drafts | Anthropic (tests added) |

## Tested with

Claude Code 2.1.357 (marketplace, plugin install, MCP connection), Gemini CLI 0.74.1 (extension, skill discovery, MCP), OpenCode 1.19.6 (skill discovery, MCP), and the official MCP Python SDK 2.4.1 and 1.30.0 as clients. Cursor, Windsurf and Antigravity were not run here; Cursor's skill folder and config format follow its documentation. Skills have not been evaluated by running them with a model in this release.

## Add a skill

```bash
cp -r template skills/my-skill     # edit SKILL.md: name, description, metadata.tags, metadata.triggers
python3 scripts/build_registry.py  # updates registry.json and the plugin's skill list
python3 tests/run_all.py           # needs PyYAML
```

Details in [CONTRIBUTING.md](CONTRIBUTING.md). Format reference: [agentskills.io](https://agentskills.io/specification).

## Licence

Apache 2.0 for this repository's original work and the upgrades ([LICENSE](LICENSE), [NOTICE](NOTICE)). Upstream skills keep their own licence files. `doc-coauthoring` has no licence stated by its source; see [CREDITS.md](CREDITS.md).
