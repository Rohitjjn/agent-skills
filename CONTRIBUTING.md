# Contributing

Thanks for helping. A good skill changes what an agent does for a real task; a long one that restates what agents already know does not.

## Add a skill

1. Copy the template: `cp -r template skills/my-skill`, then edit `skills/my-skill/SKILL.md`.
   - `name` must equal the folder name (lowercase letters, digits, hyphens).
   - `description` says what it does and when to use it, 1024 characters at most.
   - Under `metadata`, set `version`, `author`, `tags` (comma separated) and `triggers` (semicolon separated phrases a user would actually type).
2. Add a `LICENSE.txt` you have the right to grant (Apache-2.0 is used here). If the skill adapts someone else's work, keep their notices, add `original_author` and `based_on` to `metadata`, and say what you changed.
3. Add at least two test cases under `skills/my-skill/evals/<case-name>/` (`prompt.md`, `case.yaml`, `graders/01-*.md`; copy an existing case).
4. Regenerate the registry and the plugin's skill list: `python scripts/build_registry.py`
5. Check everything: `pip install pyyaml` (tests only), then `python tests/run_all.py`.

## Rules

- No secrets, no proprietary content, no fonts or art you cannot redistribute.
- Scripts must run with the Python standard library where possible, say what they cannot do, and fail loudly.
- Do not weaken the linter or delete tests to make a change pass.
- Keep `SKILL.md` under about 500 lines; put detail in `references/`.

## Pull requests

Keep them focused. Say what the skill does, what you ran, and what you did not test.
