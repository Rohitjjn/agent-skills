#!/usr/bin/env python3
"""Static lint for every skill in this repository.

Needs no network and no API key. Run it from the repo root:

    python tests/skill_lint.py                 # readable report
    python tests/skill_lint.py --json out.json # machine-readable report
    python tests/skill_lint.py --strict        # warnings fail the run too

ERROR findings mean a skill is invalid or broken (bad frontmatter, dead links,
scripts that do not parse). WARN findings are craft issues worth a look:
oversized SKILL.md, shouting, stale model ids, thin descriptions, and so on.
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass
from pathlib import Path

import yaml

ALLOWED_KEYS = {"name", "description", "license", "allowed-tools", "metadata", "compatibility"}
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FM_RE = re.compile(r"\A---\n(.*?)\n---\n?", re.S)
SKIP_DIRS = {"node_modules", "__pycache__", ".git", "dist", "build"}
SHOUT_RE = re.compile(r"\b(ALWAYS|NEVER|MUST|CRITICAL|IMPORTANT|REQUIRED|MANDATORY|DO NOT|NON-NEGOTIABLE)\b")
TRIGGER_RE = re.compile(
    r"(?i)\b(use (this|when|whenever|for|it|proactively)|when(ever)? (the )?(user|you)|trigger|if the user|"
    r"any time|any task|whenever)\b"
)
# Model ids that predate the 5.x generation. claude-api documents them on purpose
# (migration tables), so that skill is exempt, as is any line that says it is legacy.
STALE_MODEL_RE = re.compile(
    r"claude-(?:3|2|instant)[\w.\-]*|claude-(?:opus|sonnet|haiku)-(?:3|4)[\w.\-]*|"
    r"\bClaude (?:3|3\.5|3\.7|4|4\.1|4\.5) (?:Opus|Sonnet|Haiku)\b"
)
LEGACY_WORDS = re.compile(r"(?i)deprecat|legacy|retired|migrat|previous|older|prior")
MODEL_EXEMPT_SKILLS = {"claude-api"}


@dataclass
class Finding:
    skill: str
    code: str
    severity: str  # ERROR | WARN
    path: str
    message: str


def parse_frontmatter(text: str):
    m = FM_RE.match(text)
    if not m:
        return None, text, "no YAML frontmatter block at the top of SKILL.md"
    try:
        data = yaml.safe_load(m.group(1))
    except yaml.YAMLError as exc:  # pragma: no cover - message only
        return None, text[m.end():], f"invalid YAML in frontmatter: {exc}"
    if not isinstance(data, dict):
        return None, text[m.end():], "frontmatter is not a YAML mapping"
    return data, text[m.end():], None


def iter_files(root: Path):
    for p in sorted(root.rglob("*")):
        if p.is_file() and not (set(p.relative_to(root).parts) & SKIP_DIRS):
            yield p


def strip_fences(text: str) -> str:
    return re.sub(r"```.*?```", "", text, flags=re.S)


def check_frontmatter(skill: Path, out: list[Finding]):
    name = skill.name
    md = skill / "SKILL.md"
    if not md.exists():
        out.append(Finding(name, "E001", "ERROR", "SKILL.md", "SKILL.md is missing"))
        return None, ""
    fm, body, err = parse_frontmatter(md.read_text(encoding="utf-8"))
    if err:
        out.append(Finding(name, "E002", "ERROR", "SKILL.md", err))
        return None, body
    unknown = set(fm) - ALLOWED_KEYS
    if unknown:
        out.append(Finding(name, "E005", "ERROR", "SKILL.md",
                           f"unexpected frontmatter key(s): {', '.join(sorted(unknown))}"))
    sname = fm.get("name")
    if not isinstance(sname, str) or not NAME_RE.match(sname) or len(sname) > 64:
        out.append(Finding(name, "E003", "ERROR", "SKILL.md", f"invalid name {sname!r} (kebab-case, <= 64 chars)"))
    elif sname != name:
        out.append(Finding(name, "E003", "ERROR", "SKILL.md", f"name {sname!r} does not match directory {name!r}"))
    desc = fm.get("description")
    if not isinstance(desc, str) or not desc.strip():
        out.append(Finding(name, "E004", "ERROR", "SKILL.md", "description is missing or empty"))
    else:
        d = desc.strip()
        if len(d) > 1024:
            out.append(Finding(name, "E004", "ERROR", "SKILL.md", f"description is {len(d)} chars (max 1024)"))
        if "<" in d or ">" in d:
            out.append(Finding(name, "E004", "ERROR", "SKILL.md", "description contains angle brackets"))
        if len(d) < 100:
            out.append(Finding(name, "W003", "WARN", "SKILL.md", f"description is thin ({len(d)} chars); say what it does and when to use it"))
        if not TRIGGER_RE.search(d):
            out.append(Finding(name, "W002", "WARN", "SKILL.md", "description has no trigger language (\"use when...\", \"whenever the user...\")"))
    comp = fm.get("compatibility")
    if comp is not None and (not isinstance(comp, str) or len(comp) > 500):
        out.append(Finding(name, "E004", "ERROR", "SKILL.md", "compatibility must be a string of <= 500 chars"))
    has_lic_file = any(p.name.lower().startswith("licen") for p in skill.iterdir() if p.is_file())
    if "license" in fm and not has_lic_file and "LICENSE" in str(fm["license"]):
        out.append(Finding(name, "E006", "ERROR", "SKILL.md", "license field points at a LICENSE file that does not exist"))
    if has_lic_file and "license" not in fm:
        out.append(Finding(name, "W012", "WARN", "SKILL.md", "LICENSE file present but no `license:` frontmatter field"))
    if not has_lic_file and "license" not in fm:
        out.append(Finding(name, "W012", "WARN", "SKILL.md", "no license declared (no LICENSE file, no `license:` field)"))
    return fm, body


def check_craft(skill: Path, body: str, out: list[Finding]):
    name = skill.name
    lines = body.splitlines()
    if len(lines) > 500:
        out.append(Finding(name, "W001", "WARN", "SKILL.md", f"SKILL.md body is {len(lines)} lines (aim for < 500; move detail to references/)"))
    if not re.search(r"(?m)^# \S", body):
        out.append(Finding(name, "W011", "WARN", "SKILL.md", "no H1 heading in the body"))
    shout = len(SHOUT_RE.findall(strip_fences(body)))
    per100 = shout / max(len(lines), 1) * 100
    if shout >= 8 and per100 >= 4:
        out.append(Finding(name, "W004", "WARN", "SKILL.md",
                           f"{shout} all-caps directives ({per100:.1f} per 100 lines); explain the why instead of shouting"))
    if name not in MODEL_EXEMPT_SKILLS:
        for p in iter_files(skill):
            if p.suffix.lower() in {".md", ".py", ".js", ".mjs", ".sh", ".txt", ".json", ".html"}:
                for i, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                    if STALE_MODEL_RE.search(line) and not LEGACY_WORDS.search(line):
                        out.append(Finding(name, "W005", "WARN", f"{p.relative_to(skill)}:{i}",
                                           f"stale model reference: {STALE_MODEL_RE.search(line).group(0)}"))
    if not (skill / "evals").exists():
        out.append(Finding(name, "W007", "WARN", "evals/", "no evals/ directory (test prompts + expectations)"))
    in_fence = False
    for i, line in enumerate(body.splitlines(), 1):
        if line.strip().startswith("```"):
            in_fence = not in_fence
        elif in_fence and re.match(r"^\s*(?:\$ )?(?:\./)?scripts/[\w.\-]+\.(?:py|sh|js|mjs)\b", line):
            out.append(Finding(name, "W006", "WARN", f"SKILL.md:{i}", "script run by bare path; call it through its interpreter (python/bash/node)"))


def check_links(skill: Path, out: list[Finding]):
    name = skill.name
    prefixes = {p.name for p in skill.iterdir() if p.is_dir() and p.name not in SKIP_DIRS}
    prefixes |= {"scripts", "references", "reference", "assets", "templates", "examples", "themes", "core", "agents"}
    tok_re = re.compile(r"(?<![\w/.\-])((?:" + "|".join(sorted(map(re.escape, prefixes))) + r")/[\w@./+\-]+\.[A-Za-z0-9]+)")
    link_re = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
    for md in iter_files(skill):
        if md.suffix.lower() != ".md":
            continue
        text = md.read_text(encoding="utf-8", errors="replace")
        rel = md.relative_to(skill)
        for target in link_re.findall(strip_fences(text)):
            if re.match(r"^(?:[a-z]+:|#|//)", target) or "<" in target or "{" in target:
                continue
            if "/" not in target and "." not in target:  # placeholders such as (URL) or (2000), not file paths
                continue
            t = target.split("#")[0].split("?")[0]
            if t and not (md.parent / t).exists() and not (skill / t).exists():
                out.append(Finding(name, "E010", "ERROR", str(rel), f"broken link: {target}"))
        seen = set()
        for tok in tok_re.findall(text):
            if tok in seen or re.search(r"[<>*{}$]", tok):
                continue
            seen.add(tok)
            if not (skill / tok).exists() and not (md.parent / tok).exists():
                out.append(Finding(name, "W010", "WARN", str(rel), f"referenced path not found: {tok}"))


def run(cmd, timeout=30):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stderr or r.stdout).strip().splitlines()[:3]
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 0, [f"skipped: {exc}"]


def check_files(skill: Path, out: list[Finding]):
    name = skill.name
    have_node = shutil.which("node")
    have_bash = shutil.which("bash")
    for p in iter_files(skill):
        rel = str(p.relative_to(skill))
        ext = p.suffix.lower()
        if ext == ".py":
            src = p.read_text(encoding="utf-8", errors="replace")
            try:
                ast.parse(src, filename=rel)
            except SyntaxError as exc:
                out.append(Finding(name, "E020", "ERROR", rel, f"python syntax error: {exc}"))
            if re.search(r"datetime\.utcnow\(|datetime\.utcfromtimestamp\(|\bimport imp\b|pkg_resources", src):
                out.append(Finding(name, "W008", "WARN", rel, "deprecated Python API (utcnow / imp / pkg_resources)"))
        elif ext in {".js", ".mjs", ".cjs"} and have_node and not p.name.endswith(".min.js"):
            code, msg = run(["node", "--check", str(p)])
            if code != 0:
                out.append(Finding(name, "E021", "ERROR", rel, "javascript syntax error: " + " | ".join(msg)))
        elif ext == ".sh" and have_bash:
            code, msg = run(["bash", "-n", str(p)])
            if code != 0:
                out.append(Finding(name, "E022", "ERROR", rel, "shell syntax error: " + " | ".join(msg)))
        elif ext == ".json":
            try:
                json.loads(p.read_text(encoding="utf-8"))
            except (ValueError, UnicodeDecodeError) as exc:
                out.append(Finding(name, "E023", "ERROR", rel, f"invalid JSON: {exc}"))
        elif ext in {".yaml", ".yml"}:
            try:
                yaml.safe_load(p.read_text(encoding="utf-8"))
            except yaml.YAMLError as exc:
                out.append(Finding(name, "E023", "ERROR", rel, f"invalid YAML: {exc}"))
        elif ext in {".xml", ".xsd"} and p.stat().st_size < 2_000_000:
            try:
                ET.parse(p)
            except ET.ParseError as exc:
                out.append(Finding(name, "E023", "ERROR", rel, f"invalid XML: {exc}"))


def check_repo(root: Path, out: list[Finding]):
    mp = root / ".claude-plugin" / "marketplace.json"
    skills = {p.name for p in (root / "skills").iterdir() if p.is_dir()}
    if not mp.exists():
        out.append(Finding("(repo)", "E030", "ERROR", str(mp.relative_to(root)), "marketplace.json missing"))
        return
    data = json.loads(mp.read_text(encoding="utf-8"))
    listed = set()
    for plugin in data.get("plugins", []):
        for s in plugin.get("skills", []):
            path = root / s
            listed.add(path.name)
            if not path.is_dir():
                out.append(Finding("(repo)", "E030", "ERROR", ".claude-plugin/marketplace.json", f"lists missing skill path {s}"))
    for s in sorted(skills - listed):
        out.append(Finding("(repo)", "E031", "ERROR", ".claude-plugin/marketplace.json", f"skill {s!r} is not listed in any plugin"))


def load_accepted(root: Path) -> list[dict]:
    """Warnings that were reviewed and judged fine, each with a reason (tests/lint_accepted.json)."""
    p = root / "tests" / "lint_accepted.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", nargs="?", default=".", help="repository root (default: .)")
    ap.add_argument("--json", dest="json_out", help="write findings to this JSON file")
    ap.add_argument("--strict", action="store_true", help="treat warnings as failures")
    ap.add_argument("--skill", action="append", help="only lint this skill (repeatable)")
    args = ap.parse_args(argv)

    root = Path(args.root).resolve()
    skills_dir = root / "skills"
    findings: list[Finding] = []
    dirs = sorted(p for p in skills_dir.iterdir() if p.is_dir())
    if args.skill:
        dirs = [d for d in dirs if d.name in set(args.skill)]
    for skill in dirs:
        fm, body = check_frontmatter(skill, findings)
        check_craft(skill, body, findings)
        check_links(skill, findings)
        check_files(skill, findings)
    if not args.skill:
        check_repo(root, findings)

    accepted = load_accepted(root)
    kept, waived = [], []
    for f in findings:
        (waived if any(a["skill"] == f.skill and a["code"] == f.code and a["match"] in f"{f.path} {f.message}" for a in accepted) else kept).append(f)
    findings = kept
    errors = [f for f in findings if f.severity == "ERROR"]
    warns = [f for f in findings if f.severity == "WARN"]
    for f in findings:
        print(f"{f.severity:5} {f.code} {f.skill:22} {f.path}: {f.message}")
    print(f"\n{len(dirs)} skills checked: {len(errors)} errors, {len(warns)} warnings" + (f" ({len(waived)} accepted, see tests/lint_accepted.json)" if waived else ""))
    if args.json_out:
        Path(args.json_out).write_text(json.dumps([asdict(f) for f in findings], indent=2), encoding="utf-8")
    return 1 if errors or (args.strict and warns) else 0


if __name__ == "__main__":
    sys.exit(main())
