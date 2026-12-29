#!/usr/bin/env python3
"""Regenerate registry.json (and the plugin's skill list) from every skills/<name>/SKILL.md. Standard library only.

    python scripts/build_registry.py            # write registry.json
    python scripts/build_registry.py --check    # exit 1 if registry.json is out of date (for CI)

Tags and triggers are read from each SKILL.md frontmatter, under `metadata:`, as strings:
    metadata:
      tags: "design, ui"                    # comma separated
      triggers: "build a page; restyle it"  # semicolon separated
Exit codes: 0 ok, 1 a skill is invalid or the registry is stale, 2 usage error.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_VERSION = "1.0"
ROUTER = "skill-router"
DESCRIPTION_LIMIT = 400  # keeps the registry small; SKILL.md holds the full text


class FrontmatterError(ValueError):
    pass


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] == '"':
        try:
            return json.loads(value)
        except ValueError:
            return value[1:-1].replace('\\"', '"').replace("\\\\", "\\")
    if len(value) >= 2 and value[0] == value[-1] == "'":
        return value[1:-1].replace("''", "'")
    return value


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _block(lines: list[str], start: int, parent_indent: int, style: str) -> tuple[str, int]:
    """Read a `>` or `|` block scalar that starts at lines[start]."""
    body: list[str] = []
    i = start
    while i < len(lines) and (not lines[i].strip() or _indent(lines[i]) > parent_indent):
        body.append(lines[i])
        i += 1
    while body and not body[-1].strip():
        body.pop()
    width = min((_indent(x) for x in body if x.strip()), default=0)
    text = [x[width:] for x in body]
    if style.startswith("|"):
        value = "\n".join(text)
    else:
        parts: list[str] = []
        for line in text:
            if not line.strip():
                parts.append("\n")
            elif parts and not parts[-1].endswith("\n"):
                parts.append(" " + line.strip())
            else:
                parts.append(line.strip())
        value = "".join(parts)
    if not style.endswith("-") and value:
        value += "\n"
    return value, i


def parse_frontmatter(text: str) -> dict:
    """Parse the subset of YAML that SKILL.md frontmatter uses: scalars, block scalars and one level of mapping."""
    match = re.match(r"\A---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not match:
        raise FrontmatterError("no frontmatter block at the top of the file")
    lines = match.group(1).replace("\r\n", "\n").split("\n")
    data: dict = {}
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        key_match = re.match(r"^([A-Za-z_][\w-]*):(?:\s+(.*))?$", line)
        if not key_match:
            raise FrontmatterError(f"cannot read frontmatter line: {line!r}")
        key, raw = key_match.group(1), (key_match.group(2) or "").strip()
        i += 1
        if raw in {">", ">-", "|", "|-"}:
            data[key], i = _block(lines, i, 0, raw)
            continue
        if not raw:
            child: dict = {}
            items: list[str] = []
            while i < len(lines) and (not lines[i].strip() or _indent(lines[i]) > 0):
                sub = lines[i].strip()
                if not sub or sub.startswith("#"):
                    i += 1
                elif sub.startswith("- "):
                    items.append(_unquote(sub[2:]))
                    i += 1
                else:
                    sub_match = re.match(r"^([\w.-]+):(?:\s+(.*))?$", sub)
                    if not sub_match:
                        raise FrontmatterError(f"cannot read frontmatter line: {lines[i]!r}")
                    value = (sub_match.group(2) or "").strip()
                    depth = _indent(lines[i])
                    i += 1
                    if value in {">", ">-", "|", "|-"}:
                        child[sub_match.group(1)], i = _block(lines, i, depth, value)
                    else:
                        child[sub_match.group(1)] = _unquote(value)
            data[key] = items if items else child
            continue
        continuation: list[str] = []
        while i < len(lines) and lines[i].startswith(" ") and lines[i].strip():
            continuation.append(lines[i].strip())
            i += 1
        data[key] = _unquote(" ".join([raw, *continuation]))
    return data


def _split(value: object, separator: str) -> list[str]:
    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]
    return [part.strip() for part in str(value or "").split(separator) if part.strip()]


def trim(description: str, limit: int = DESCRIPTION_LIMIT) -> str:
    if len(description) <= limit:
        return description
    cut = description.rfind(". ", 0, limit)
    return description[: cut + 1] if cut > limit // 3 else description[: limit - 3].rstrip() + "..."


def skill_entry(skill_dir: Path) -> dict:
    text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    fm = parse_frontmatter(text)
    meta = fm.get("metadata") if isinstance(fm.get("metadata"), dict) else {}
    name = str(fm.get("name", "")).strip()
    description = " ".join(str(fm.get("description", "")).split())
    problems = []
    if name != skill_dir.name:
        problems.append(f"name '{name}' does not match folder '{skill_dir.name}'")
    if not description:
        problems.append("description is missing")
    tags = _split(meta.get("tags"), ",")
    triggers = _split(meta.get("triggers"), ";")
    if not tags or not triggers:
        problems.append("metadata.tags and metadata.triggers are required")
    for field in ("version", "author"):
        if not meta.get(field):
            problems.append(f"metadata.{field} is required")
    if problems:
        raise FrontmatterError(f"{skill_dir.name}: " + "; ".join(problems))
    entry = {
        "name": name,
        "path": f"skills/{skill_dir.name}",
        "description": trim(description),
        "tags": tags,
        "triggers": triggers,
        "version": str(meta["version"]),
        "author": str(meta["author"]),
        "origin": "original" if not meta.get("original_author") else (
            "upstream" if meta["author"] == meta["original_author"] else "upgraded"),
        "license": str(meta.get("license_note") or ("Apache-2.0" if (skill_dir / "LICENSE.txt").is_file() else "see CREDITS.md")),
    }
    if meta.get("based_on"):
        entry["based_on"] = str(meta["based_on"])
    return entry


def build(root: Path = ROOT) -> dict:
    skills = sorted(p for p in (root / "skills").iterdir() if (p / "SKILL.md").is_file())
    entries = [skill_entry(p) for p in skills]
    return {"schema_version": SCHEMA_VERSION, "library": "Rohit Badetia's Agent Skills", "count": len(entries), "skills": entries}


def render(registry: dict) -> str:
    return json.dumps(registry, indent=2, ensure_ascii=False) + "\n"


def marketplace_text(root: Path, registry: dict) -> str | None:
    """The marketplace file with its single plugin listing every skill, or None if there is no such file."""
    path = root / ".claude-plugin" / "marketplace.json"
    if not path.is_file():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    data["plugins"][0]["skills"] = [f"./{s['path']}" for s in registry["skills"]]
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="do not write; fail if registry.json is stale")
    parser.add_argument("--root", default=str(ROOT), help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    root = Path(args.root)
    try:
        registry = build(root)
        outputs = {root / "registry.json": render(registry)}
        market = marketplace_text(root, registry)
        if market is not None:
            outputs[root / ".claude-plugin" / "marketplace.json"] = market
    except (FrontmatterError, OSError, UnicodeDecodeError, ValueError, KeyError, IndexError) as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 1
    if args.check:
        stale = [p for p, text in outputs.items() if not p.is_file() or p.read_text(encoding="utf-8") != text]
        for path in stale:
            print(f"ERROR {path.relative_to(root)} is out of date; run: python scripts/build_registry.py", file=sys.stderr)
        if not stale:
            print("registry.json is up to date")
        return 1 if stale else 0
    for path, text in outputs.items():
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    print(f"wrote registry.json with {registry['count']} skills" + (" and updated the marketplace skill list" if market else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
