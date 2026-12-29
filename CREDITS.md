# Credits

This library stands on other people's work. Thank you to them.

## Anthropic

19 skills come from [anthropics/skills](https://github.com/anthropics/skills), released by Anthropic under the Apache License 2.0. Their licence files are kept inside each skill, and every file changed from the original carries a notice saying so. The upgrades were built on upstream commit `6e83444`; attribution here was checked file by file against upstream history up to `719bc4d`.

Anthropic moved the `docx`, `pdf`, `pptx` and `xlsx` skills from source-available terms to Apache 2.0 on 6 November 2026 (upstream commit `2c5958e`), which is why they can be redistributed here.

`brand-guidelines` applies Anthropic's brand. The Apache License does not grant rights to trademarks; use it only for work that is genuinely about Anthropic, or remove it.

Anthropic does not maintain, sponsor or endorse this repository.

## One skill without a stated licence

`doc-coauthoring` comes from anthropics/skills, which states no licence for it. It is kept as it was in the fork this repository grew from, but you should not assume Apache 2.0 applies. To ship only licensed content, remove it and rebuild: `git rm -r skills/doc-coauthoring && python scripts/build_registry.py` (then drop its row here).

## Other components

Fonts and third-party software bundled inside some skills are listed, with their licences, in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Rohit Badetia

[github.com/Rohitjjn](https://github.com/Rohitjjn): the original skills (`creative-product-studio`, `exact-direction-roadmap`, `skill-router`, `unicode-art-creator`), the upgrades to Anthropic's skills (see [UPGRADE_NOTES.md](UPGRADE_NOTES.md)), and the library layer: registry, skill router, MCP server, installer and plugin manifests.

## Every skill

| Skill | Origin | Original author | Licence |
|---|---|---|---|
| `academy-guide` | Anthropic (tests added) | Anthropic | Apache-2.0 |
| `algorithmic-art` | Upgraded from Anthropic | Anthropic | Apache-2.0 |
| `brand-guidelines` | Upgraded from Anthropic | Anthropic | Apache-2.0 |
| `canvas-design` | Upgraded from Anthropic | Anthropic | Apache-2.0 |
| `claude-api` | Upgraded from Anthropic | Anthropic | Apache-2.0 |
| `creative-product-studio` | **Original** · Rohit Badetia | Rohit Badetia | Apache-2.0 |
| `discernment-nudge` | Anthropic (tests added) | Anthropic | Apache-2.0 |
| `doc-coauthoring` | Upgraded from Anthropic | Anthropic | not stated upstream |
| `docx` | Upgraded from Anthropic | Anthropic | Apache-2.0 |
| `exact-direction-roadmap` | **Original** · Rohit Badetia | Rohit Badetia | Apache-2.0 |
| `frontend-design` | Upgraded from Anthropic | Anthropic | Apache-2.0 |
| `internal-comms` | Upgraded from Anthropic | Anthropic | Apache-2.0 |
| `mcp-builder` | Upgraded from Anthropic | Anthropic | Apache-2.0 |
| `pdf` | Upgraded from Anthropic | Anthropic | Apache-2.0 |
| `pptx` | Upgraded from Anthropic | Anthropic | Apache-2.0 |
| `skill-creator` | Upgraded from Anthropic | Anthropic | Apache-2.0 |
| `skill-router` | **Original** · Rohit Badetia | Rohit Badetia | Apache-2.0 |
| `slack-gif-creator` | Upgraded from Anthropic | Anthropic | Apache-2.0 |
| `theme-factory` | Upgraded from Anthropic | Anthropic | Apache-2.0 |
| `unicode-art-creator` | **Original** · Rohit Badetia | Rohit Badetia | Apache-2.0 |
| `web-artifacts-builder` | Upgraded from Anthropic | Anthropic | Apache-2.0 |
| `webapp-testing` | Upgraded from Anthropic | Anthropic | Apache-2.0 |
| `xlsx` | Upgraded from Anthropic | Anthropic | Apache-2.0 |
