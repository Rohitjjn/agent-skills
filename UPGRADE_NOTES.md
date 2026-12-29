# Upgrade notes

Base: `anthropics/skills` at commit `6e83444` (1 December 2026). Upgraded on 2 December 2026.

The brief assumed the repository was months out of date. It wasn't uniformly: the claude-api skill was edited the day before, the Office skills moved to Apache 2.0 on 6 November, and the new academy-guide and discernment-nudge skills date from August. So the work started with measurement, not rewriting. Each change below traces to something that failed when run, to a standard that moved, or to a design decision the old text got wrong.

## How it was checked

1. A static lint over all 19 skills (`tests/skill_lint.py`). Baseline on the untouched repo: 3 errors, 47 warnings.
2. Every bundled script was run on real inputs against current tools: Pillow 13, numpy 2, pnpm 12, Vite 8 and React 19, the MCP Python SDK 1.30 and 2.3, the Anthropic SDK 2.17, p5.js 1.11.13, Playwright with Chromium, LibreOffice.
3. What broke was fixed, and each fix has a test.
4. Result of the final run: lint with 0 errors and 0 warnings (17 reviewed warnings are accepted, each with a reason in `tests/lint_accepted.json`), and 57 functional tests passing with none skipped. That run used `RUN_SLOW=1` and both MCP SDK lines.

## Things that were broken, found by running them

| Skill | Problem | Fix |
|---|---|---|
| web-artifacts-builder | `bundle-artifact.sh` failed on pnpm 11 and later (blocked build scripts for Parcel's native packages) | Approves those packages by name when pnpm is 11 or newer |
| web-artifacts-builder | `init-artifact.sh` left a `/favicon.svg` link that Parcel can't resolve; the Node 18 branch pinned a Vite that current create-vite no longer pairs with | Removes any icon link; requires Node 20.19 or newer |
| mcp-builder | `connections.py` failed to import on MCP SDK 2.x (renamed client, headers moved onto the HTTP client, `inputSchema` became `input_schema`) | Works on 1.x and 2.x; tested against both |
| mcp-builder | `evaluation.py` defaulted to a retired model; the documented command order failed because `-a` swallowed the eval file | Default `claude-sonnet-5-5`; the eval file can sit anywhere in the command |
| mcp-builder | The Python guide used `transport="streamable_http"` and `run(port=...)`, neither valid, and covered only the v1 `FastMCP` API | Corrected, with the v2 `MCPServer` differences stated and verified |
| webapp-testing | `with_server.py` left the real server running after the test when the command was `cd app && npm run dev`, could hang on unread output pipes, and waited 30 s in silence when a server died | Stops the whole process group, logs to a file, reports a dead server at once with its output |
| algorithmic-art | The viewer template drew nothing and lacked buttons the SKILL.md required; p5 was 1.7.0; a user function named `split` is silently replaced by p5's own | Working template pinned to 1.11.13, buttons added, the name clash documented |
| slack-gif-creator | An unknown easing name silently became linear motion | Raises `ValueError` with the valid names; full function names now work too |
| docx, pptx, xlsx | Output from python-docx failed validation (`w:zoom` without `w:percent`) and `--auto-repair` didn't fix it | Auto-repair adds the attribute. Small edge-case fixes from the in-product copies (Windows paths, namespace-aware whitespace handling, UTF-8 output) were applied to the three identical `office/` trees |
| pdf | `convert_pdf_to_images.py` crashed if the output directory didn't exist | Creates it |
| claude-api | Description was 1068 characters; the limit is 1024 | 1023, same trigger content |
| theme-factory | Three colour names were wrong (`#264653` was called Deep Purple); several preset pairs fall under WCAG AA | Names fixed; `themes.json` records roles and measured contrast |
| brand-guidelines | The SKILL.md described script behaviour that no file implemented | The script now exists and is tested. Anthropic's orange on its own cream measures 2.96:1, so the skill now says which text colour goes on which fill |
| internal-comms | Incident and status formats were listed as use cases but had no guide; two typos in the guides | Both guides written; typos fixed |

## What changed, by skill

**Rewritten, with new tools**

- theme-factory: designs a bespoke theme from the brief and validates it. The ten presets became an option.
- brand-guidelines: now has the script its text described.
- canvas-design: the old text steered every piece to one look, used a faked user quote and told the model to repeat "meticulously crafted". It now has eight registers, a layout ledger and a render checker.
- algorithmic-art: a working template and a determinism check.
- internal-comms: a plain-writing guide and a prose lint.
- webapp-testing: current Playwright waiting practice and a screenshot matrix.
- web-artifacts-builder: a theme step, so artifacts stop shipping shadcn's default grey.
- skill-creator: replaced with the newer Apache-2.0 version from the in-product copy, then patched.

**Extended:** frontend-design (identity brief, current CSS, `slop_lint.py` and `contrast.py`), doc-coauthoring (prose check), slack-gif-creator (flashing check, small-size preview), mcp-builder.

**Fixed only:** docx, pptx, xlsx, pdf, claude-api.

**Evals only:** academy-guide, discernment-nudge. Both read as current and were left as written.

New in every skill: two test cases in `evals/` in the format `claude plugin eval` reads, 38 cases in all.

## Tools added

- `frontend-design/scripts/slop_lint.py` finds measurable generated-page defaults (default typefaces, purple gradients, cream plus terracotta, one radius or shadow everywhere, reveal-on-scroll, stock copy) and enforces the accessibility floor. It cannot judge taste, and the SKILL.md says so.
- `contrast.py` (WCAG ratio and nearest passing colour), copied into frontend-design, theme-factory and brand-guidelines. A test keeps the copies identical.
- `theme-factory/scripts/make_theme.py` validates a theme spec and writes CSS tokens, an OKLCH tonal ramp, PowerPoint values and a theme file.
- `web-artifacts-builder/scripts/apply_theme.py` turns that theme into shadcn's tokens.
- `brand-guidelines/scripts/apply_brand_pptx.py`, `canvas-design/scripts/layout_ledger.py` and `check_render.py`, `algorithmic-art/scripts/check_viewer.py` (determinism and export in headless Chromium), `webapp-testing/scripts/screenshot_matrix.py`, `slack-gif-creator/scripts/preview_small.py`, and `internal-comms/scripts/prose_lint.py` (copied into doc-coauthoring).

## Not done, and not tested

- The 38 eval cases were written but not run. They are real model sessions and the sandbox had no API key. Run them from a skill directory with `claude plugin eval . --allow-tools Write,Edit,Bash`.
- Nothing here checks whether a skill triggers on the right prompts. skill-creator's description-optimization loop would.
- Scripts check measurable things. Whether a poster, page or theme is good is still a human judgement.
- claude-api was not restructured. Its SKILL.md is 627 lines and that was left alone. academy-guide's catalog was not checked against the live site.
- The Office skills' SKILL.md text is mostly untouched. The in-product copies carry routing text specific to that product, which was not imported.

## Licence

All upgraded skills are under their existing Apache 2.0 licences, and the files changed are listed by `diff` against the base commit. `doc-coauthoring` has no licence upstream and none was added, because granting one belongs to the copyright holder.

## Run it

```
python tests/run_all.py
RUN_SLOW=1 MCP_PYTHON_V1=<python with mcp<2> MCP_PYTHON_V2=<python with mcp>=2> python tests/run_all.py
```

## v1.0.0, 26 December 2026: the library edition by Rohit Badetia

**New**
- `creative-product-studio` (product discovery, creative direction, brand, UX, art direction, motion, engineering) with templates, schemas, scripts and test cases.
- `skill-router`, `registry.json` and `scripts/build_registry.py` (standard library only; `--check` for CI).
- `plugin/mcp_server.py`: `list_skills`, `match_skills`, `load_skill` over stdio, for MCP 2026-07-28 and 2024-11-05 to 2025-11-25.
- `cli/install.py` and `install.sh`, plugin and extension manifests, sample MCP configs.
- Test cases for `exact-direction-roadmap` and `skill-router`; Apache-2.0 licence files for the original skills.

**Changed**
- Every `SKILL.md` gained `metadata` (version, author, tags, triggers, and for adapted skills `original_author` and `based_on`). These live under `metadata` because the Agent Skills specification and claude.ai reject unknown top-level keys.
- Files changed from upstream carry an Apache 2.0 modification notice; `scripts/upstream_manifest.json` lists them.
- The marketplace is now named `rohitjjn` and offers one plugin, `rohit-agent-skills`. The old name `anthropic-agent-skills` is reserved for Anthropic, so Claude Code refused to add the old marketplace. The `document-skills`, `example-skills` and similar groups are gone; install the plugin, or pick skills with the CLI.
