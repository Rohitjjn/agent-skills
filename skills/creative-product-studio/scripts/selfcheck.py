#!/usr/bin/env python3
"""Check that an installed copy of this skill is intact and portable.

    python scripts/selfcheck.py [SKILL_DIR]

Verifies: SKILL.md frontmatter (name matches the folder, description length, no angle brackets); that every path SKILL.md points
at exists; that no reference, example, template, schema or agent brief is orphaned; that reference files open with a
"Read when" line and carry a contents list once they pass 100 lines; that JSON and YAML parse; that each bundled example
validates against its schema and each blank template validates in template mode; that the scripts compile and answer --help;
and that nothing hard-codes a machine path or depends on a sibling skill being installed.

Exit codes: 0 intact, 1 problems found, 2 not a skill directory. YAML checks are skipped, and reported as skipped, without PyYAML.
"""
from __future__ import annotations

import json
import py_compile
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import validate_artifacts  # noqa: E402

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
PATH_TOKEN_RE = re.compile(r"(?<![\w/.\-])((?:references|assets|scripts|agents|examples|evals)/[\w./\-]+\.\w+)")
LINK_RE = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")
MACHINE_PATH_RE = re.compile(r"(?:/home/\w+|/Users/\w+|[A-Z]:\\Users\\|/mnt/(?:skills|user-data)|/tmp/\w)")
SIBLING_RE = re.compile(r"(?:\.\./[\w-]+/SKILL\.md|skills/(?!creative-product-studio)[\w-]+/(?:SKILL\.md|scripts|references))")
TEMPLATE_KINDS = {
    "discovery-state.yaml": "discovery-state",
    "product-dna.yaml": "product-dna",
    "design-tokens.json": "design-tokens",
    "asset-manifest.json": "asset-manifest",
}
EXAMPLE_KINDS = {
    "discovery-state.example.yaml": "discovery-state",
    "product-dna.example.yaml": "product-dna",
    "design-tokens.example.json": "design-tokens",
    "asset-manifest.example.json": "asset-manifest",
}


def frontmatter(text: str) -> dict | None:
    match = re.match(r"\A---\n(.*?)\n---\n", text, re.S)
    if not match:
        return None
    try:
        import yaml

        data = yaml.safe_load(match.group(1))
        return data if isinstance(data, dict) else None
    except ImportError:
        data = {}
        for line in match.group(1).splitlines():
            if re.match(r"^[A-Za-z][\w-]*:", line):
                key, _, value = line.partition(":")
                data[key.strip()] = value.strip()
        return data


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    root = Path(args[0]).resolve() if args else HERE.parent
    skill_md = root / "SKILL.md"
    if not skill_md.is_file():
        print(f"ERROR no SKILL.md in {root}", file=sys.stderr)
        return 2
    problems: list[str] = []
    notes: list[str] = []

    def fail(message: str) -> None:
        problems.append(message)
        print(f"FAIL  {message}")

    def ok(message: str) -> None:
        print(f"ok    {message}")

    text = skill_md.read_text(encoding="utf-8")
    fm = frontmatter(text)
    if fm is None:
        fail("SKILL.md has no readable frontmatter")
        fm = {}
    name = str(fm.get("name", ""))
    description = str(fm.get("description", ""))
    if not NAME_RE.match(name) or len(name) > 64:
        fail(f"name '{name}' is not lowercase letters, digits and single hyphens (64 characters at most)")
    elif name != root.name:
        fail(f"name '{name}' does not match the folder name '{root.name}'")
    else:
        ok(f"name '{name}' matches its folder")
    if not description or len(description) > 1024 or "<" in description or ">" in description:
        fail("description is missing, over 1024 characters, or contains angle brackets")
    else:
        ok(f"description is {len(description)} characters")
    body_lines = len(text.splitlines())
    (ok if body_lines < 500 else fail)(f"SKILL.md is {body_lines} lines")

    corpus = {p: p.read_text(encoding="utf-8") for p in sorted(root.rglob("*")) if p.suffix in {".md", ".py", ".yaml", ".json", ".txt"} and p.is_file() and "evals" not in p.relative_to(root).parts[:1]}
    corpus[skill_md] = text

    # every path SKILL.md names exists
    named = set(PATH_TOKEN_RE.findall(text)) | {m for m in LINK_RE.findall(text) if not m.startswith(("http", "mailto"))}
    missing = sorted(p for p in named if not (root / p).exists())
    for item in missing:
        fail(f"SKILL.md points at '{item}', which does not exist")
    if not missing:
        ok(f"all {len(named)} paths named in SKILL.md exist")

    # nothing orphaned: every shipped file is mentioned somewhere by relative path or bare name
    mentions = "\n".join(t for p, t in corpus.items() if p.relative_to(root).parts[0] in {"SKILL.md", "references", "examples", "agents", "scripts"})
    shipped = [p for d in ("references", "examples", "agents", "scripts", "assets/templates", "assets/schemas", "assets/examples") for p in sorted((root / d).glob("*")) if p.is_file() and not p.name.startswith("_") and p.suffix != ".pyc"]
    orphans = [p for p in shipped if p.name not in mentions.replace("\\", "/")]
    for p in orphans:
        fail(f"{p.relative_to(root)} is not mentioned by SKILL.md, a reference, an example, an agent brief or a script")
    if not orphans:
        ok(f"none of the {len(shipped)} shipped files is orphaned")

    # reference hygiene
    for ref in sorted((root / "references").glob("*.md")):
        lines = ref.read_text(encoding="utf-8").splitlines()
        head = "\n".join(lines[:8]).lower()
        if "read when" not in head:
            fail(f"{ref.relative_to(root)} does not open with a 'Read when' line")
        if len(lines) > 100 and not any(re.match(r"^#{1,3}\s*(contents|table of contents)\b", line, re.I) for line in lines[:30]):
            fail(f"{ref.relative_to(root)} is over 100 lines and has no contents list near the top")

    # portability
    for path, content in corpus.items():
        rel = path.relative_to(root)
        if rel.parts[0] == "scripts" and path.name == "selfcheck.py":
            continue  # this file defines the patterns it searches for
        if MACHINE_PATH_RE.search(content):
            fail(f"{rel} contains a machine-specific path")
        if SIBLING_RE.search(content):
            fail(f"{rel} reaches into a sibling skill's files; siblings must stay optional")
    ok("no machine-specific paths or sibling-file dependencies") if not any("machine-specific" in p or "sibling" in p for p in problems) else None

    # structured files
    try:
        import yaml  # noqa: F401

        have_yaml = True
    except ImportError:
        have_yaml = False
        notes.append("PyYAML is not installed: YAML files were not parsed or validated")
    for path in sorted(root.rglob("*.json")):
        if "evals" in path.relative_to(root).parts[:1]:
            continue
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except ValueError as exc:
            fail(f"{path.relative_to(root)} is not valid JSON: {exc}")
    for folder, kinds, template in (("assets/examples", EXAMPLE_KINDS, False), ("assets/templates", TEMPLATE_KINDS, True)):
        for filename, kind in kinds.items():
            path = root / folder / filename
            if not path.is_file():
                fail(f"{folder}/{filename} is missing")
                continue
            if path.suffix in {".yaml", ".yml"} and not have_yaml:
                continue
            try:
                result = validate_artifacts.validate_file(kind, path, template=template)
            except Exception as exc:  # noqa: BLE001 - report any failure as a problem
                fail(f"{folder}/{filename}: {exc}")
                continue
            if result["errors"]:
                fail(f"{folder}/{filename} does not satisfy its schema: {result['errors'][0]}")
            else:
                ok(f"{folder}/{filename} satisfies the {kind} schema" + (" (template mode)" if template else ""))

    # scripts compile and answer --help
    for script in sorted((root / "scripts").glob("*.py")):
        try:
            with tempfile.TemporaryDirectory() as tmp:
                py_compile.compile(str(script), cfile=str(Path(tmp) / "x.pyc"), doraise=True)
        except py_compile.PyCompileError as exc:
            fail(f"{script.name} does not compile: {exc.msg.strip()}")
            continue
        if script.name.startswith("_"):
            continue
        run = subprocess.run([sys.executable, str(script), "--help"], capture_output=True, text=True, timeout=30) if script.name != "selfcheck.py" else None
        if run is not None and run.returncode != 0:
            fail(f"{script.name} --help exited {run.returncode}: {run.stderr.strip()[:120]}")
    ok("scripts compile and answer --help") if not any(".py" in p for p in problems) else None

    for note in notes:
        print(f"note  {note}")
    print(f"selfcheck: {len(problems)} problem(s) in {root}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
