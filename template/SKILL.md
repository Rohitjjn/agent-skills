---
name: template-skill
description: Replace with what the skill does and when an agent should use it. Name the situations and the phrases a user might type ("use when the user asks for X or mentions Y"), because the description decides whether the skill loads. Keep it under 1024 characters.
license: Complete terms in LICENSE.txt
metadata:
  version: "1.0.0"
  author: "Your Name"
  tags: "replace, with, comma-separated, tags"
  triggers: "a phrase a user would type; another phrase; a Hinglish phrase if useful"
---

# Skill Name

Say in a sentence what this skill produces and why that matters. Give the reasons behind each instruction: reasons carry over to cases you didn't foresee, and bare rules in capitals don't.

## Process

1. The first step.
2. The next step.

## Notes

- Keep this file under about 500 lines. Put long reference material in `references/` and say when to read each file.
- Run bundled scripts through their interpreter (`python scripts/tool.py`) and say what each one is for.
- Add at least two test prompts under `evals/<case-name>/` (the skill-creator skill describes the format) so a change can be checked.
- Copy an Apache-2.0 `LICENSE.txt` into the folder, or change the `license:` line to match the licence you use.
