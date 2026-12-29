#!/usr/bin/env python3
"""Install Rohit Badetia's agent skills into a project or your home folder. Python 3.9+ standard library only.

    python cli/install.py --list                        # what is available
    python cli/install.py --agent claude                # all skills into ./.claude/skills
    python cli/install.py --agent gemini --skill pdf    # one skill (plus skill-router) for Gemini CLI
    python cli/install.py --agent all --global          # every supported agent, in your home folder
    python cli/install.py --setup-mcp [--write]         # show (or write) MCP server config
    python cli/install.py --export-zip pdf              # a zip you can upload as a skill on claude.ai

Folders: claude .claude/skills, gemini .gemini/skills, opencode .opencode/skills, cursor .cursor/skills plus a small
router rule in .cursor/rules (--legacy-rules writes one rule per skill instead). --target DIR installs into any other
skills folder. Existing skill folders are kept unless you pass --force. Test cases (evals/) are not copied.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERVER = ROOT / "plugin" / "mcp_server.py"
ROUTER = "skill-router"
SERVER_NAME = "rohit-skills"
AGENTS = ("claude", "gemini", "opencode", "cursor")
PROJECT_DIRS = {"claude": ".claude/skills", "gemini": ".gemini/skills", "opencode": ".opencode/skills", "cursor": ".cursor/skills"}
GLOBAL_DIRS = {"claude": ".claude/skills", "gemini": ".gemini/skills", "opencode": ".config/opencode/skills", "cursor": ".cursor/skills"}
UPLOAD_FILE_LIMIT = 200  # claude.ai rejects skill zips with more files than this
IGNORE = shutil.ignore_patterns("evals", "__pycache__", "*.pyc", ".DS_Store")


def registry() -> list[dict]:
    try:
        return json.loads((ROOT / "registry.json").read_text(encoding="utf-8"))["skills"]
    except (OSError, ValueError, KeyError) as exc:
        raise SystemExit(f"ERROR cannot read registry.json ({exc}); run: python scripts/build_registry.py") from None


def select(skills: list[dict], wanted: list[str] | None, router: bool) -> list[str]:
    names = [s["name"] for s in skills]
    if not wanted:
        chosen = list(names)
    else:
        unknown = [w for w in wanted if w not in names]
        if unknown:
            raise SystemExit(f"ERROR unknown skill(s): {', '.join(unknown)}. See: python cli/install.py --list")
        chosen = list(dict.fromkeys(wanted))
    if router and ROUTER not in chosen:
        chosen.append(ROUTER)
    if not router and ROUTER in chosen and not (wanted and ROUTER in wanted):
        chosen.remove(ROUTER)
    return chosen


def copy_skill(name: str, dest: Path, force: bool, dry_run: bool) -> str:
    source, target = ROOT / "skills" / name, dest / name
    if target.exists():
        if not force:
            return "kept (already there; --force replaces it)"
        if not (target / "SKILL.md").is_file():
            return "skipped: that folder is not a skill, so it was not touched"
    if not dry_run:
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(source, target, ignore=IGNORE)
    return "would install" if dry_run else "installed"


def write_router_registry(dest: Path, skills: list[dict]) -> None:
    """The installed router gets a registry listing only what is really in this folder."""
    present = [{**s, "path": f"../{s['name']}"} for s in skills if (dest / s["name"] / "SKILL.md").is_file()]
    data = {"schema_version": "1.0", "library": "Rohit Badetia's Agent Skills", "count": len(present), "skills": present}
    (dest / ROUTER / "registry.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_text(path: Path, text: str, force: bool, dry_run: bool) -> None:
    if path.exists() and not force:
        print(f"  {path}: kept (already there)")
        return
    if not dry_run:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    print(f"  {path}: {'would write' if dry_run else 'written'}")


def cursor_rule(skill: dict, body: str) -> str:
    return f"---\ndescription: {json.dumps(skill['description'], ensure_ascii=False)}\nalwaysApply: false\n---\n{body}"


def install_legacy_cursor(base: Path, names: list[str], skills: dict[str, dict], force: bool, dry_run: bool) -> None:
    for name in names:
        source = ROOT / "skills" / name
        text = (source / "SKILL.md").read_text(encoding="utf-8")
        body = text.split("\n---\n", 1)[1] if text.startswith("---\n") else text
        files = base / ".cursor" / "skill-files" / name
        extra = [p for p in source.iterdir() if p.name not in {"SKILL.md", "evals", "__pycache__"}]
        if extra:
            body += f"\n\nThe files this skill mentions are in `.cursor/skill-files/{name}/`.\n"
            if not dry_run and (force or not files.exists()):
                shutil.copytree(source, files, ignore=IGNORE, dirs_exist_ok=True)
        write_text(base / ".cursor" / "rules" / f"{name}.mdc", cursor_rule(skills[name], body), force, dry_run)


def install(args: argparse.Namespace, skills: list[dict]) -> int:
    by_name = {s["name"]: s for s in skills}
    names = select(skills, args.skill, not args.no_router)
    base = Path.home() if args.is_global else Path(args.project).expanduser().resolve()
    if args.target:
        targets = [("custom", Path(args.target).expanduser().resolve())]
    else:
        agents = list(AGENTS) if "all" in args.agent else list(dict.fromkeys(args.agent))
        table = GLOBAL_DIRS if args.is_global else PROJECT_DIRS
        targets = [(a, base / table[a]) for a in agents]
    if not args.is_global and not args.target and not base.is_dir():
        raise SystemExit(f"ERROR project folder does not exist: {base}")
    for agent, dest in targets:
        print(f"{agent}: {dest}")
        if agent == "cursor" and args.legacy_rules:
            install_legacy_cursor(base, names, by_name, args.force, args.dry_run)
            continue
        if not args.dry_run:
            dest.mkdir(parents=True, exist_ok=True)
        results = {name: copy_skill(name, dest, args.force, args.dry_run) for name in names}
        for outcome in sorted(set(results.values())):
            group = [n for n, r in results.items() if r == outcome]
            print(f"  {outcome}: {len(group)} ({', '.join(group[:6])}{', ...' if len(group) > 6 else ''})")
        if not args.dry_run and (dest / ROUTER / "SKILL.md").is_file():
            write_router_registry(dest, skills)
        if agent == "cursor" and not args.is_global and ROUTER in names:
            rule = cursor_rule(
                {"description": "Route a task to the right skill in .cursor/skills before starting it."},
                "When a task may match an installed skill and you have not picked one yet, follow `.cursor/skills/skill-router/SKILL.md`.\n")
            write_text(base / ".cursor" / "rules" / "skill-router.mdc", rule, args.force, args.dry_run)
    print("Done. Restart or reload your agent so it sees new skills.")
    return 0


def mcp_entries(python: str, server: Path) -> dict[str, tuple[str, str, dict]]:
    """agent -> (project file, global file, server entry)."""
    plain = {"command": python, "args": [str(server)]}
    return {
        "claude": (".mcp.json", "", plain),
        "gemini": (".gemini/settings.json", ".gemini/settings.json", plain),
        "opencode": ("opencode.json", ".config/opencode/opencode.json", {"type": "local", "command": [python, str(server)], "enabled": True}),
        "cursor": (".cursor/mcp.json", ".cursor/mcp.json", plain),
    }


def merge_config(path: Path, key: str, entry: dict) -> str:
    data: dict = {}
    if path.is_file():
        try:
            data = json.loads(path.read_text(encoding="utf-8") or "{}")
        except ValueError:
            return "not changed: the file is not plain JSON (comments?); add the entry by hand"
        if not isinstance(data, dict) or not isinstance(data.get(key, {}), dict):
            return "not changed: unexpected structure; add the entry by hand"
    if data.get(key, {}).get(SERVER_NAME) == entry:
        return "already configured"
    if path.is_file():
        shutil.copy2(path, path.with_name(path.name + ".bak"))
    data.setdefault(key, {})[SERVER_NAME] = entry
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return "written (previous file saved as .bak)" if path.with_name(path.name + ".bak").is_file() else "written"


def setup_mcp(args: argparse.Namespace) -> int:
    agents = list(AGENTS) if not args.agent or "all" in args.agent else list(dict.fromkeys(args.agent))
    python = sys.executable or "python3"
    base = Path.home() if args.is_global else Path(args.project).expanduser().resolve()
    print(f"MCP server: {SERVER}\nInterpreter: {python}\n")
    for agent in agents:
        project_file, global_file, entry = mcp_entries(python, SERVER)[agent]
        key = "mcp" if agent == "opencode" else "mcpServers"
        rel = global_file if args.is_global else project_file
        if agent == "claude" and args.is_global:
            print(f"claude (user scope), run:\n  claude mcp add --scope user {SERVER_NAME} -- \"{python}\" \"{SERVER}\"\n")
            continue
        path = base / rel
        if args.write:
            print(f"{agent}: {path}: {merge_config(path, key, entry)}")
        else:
            print(f"{agent}: add to {path}\n{json.dumps({key: {SERVER_NAME: entry}}, indent=2)}\n")
    if not args.write:
        print("Add --write to merge these into the files (existing entries are kept).")
    return 0


def export_zip(name: str, out_dir: str, skills: list[dict]) -> int:
    select(skills, [name], router=False)
    source = ROOT / "skills" / name
    files = [p for p in sorted(source.rglob("*")) if p.is_file() and p.relative_to(source).parts[0] != "evals" and "__pycache__" not in p.parts]
    if len(files) > UPLOAD_FILE_LIMIT:
        print(f"ERROR {name} has {len(files)} files; claude.ai accepts at most {UPLOAD_FILE_LIMIT}", file=sys.stderr)
        return 1
    target = Path(out_dir).expanduser() / f"{name}.zip"
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, f"{name}/{path.relative_to(source).as_posix()}")
    print(f"wrote {target} ({len(files)} files, test cases left out)")
    return 0


def list_skills(skills: list[dict], tag: str) -> int:
    rows = [s for s in skills if not tag or tag.lower() in [t.lower() for t in s["tags"]]]
    for s in rows:
        print(f"{s['name']:<24} {s['origin']:<9} {s['description'][:90]}{'...' if len(s['description']) > 90 else ''}")
    print(f"{len(rows)} skill(s)")
    return 0 if rows else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--list", action="store_true", help="list skills")
    parser.add_argument("--tag", default="", help="with --list, only this tag")
    parser.add_argument("--agent", action="append", choices=[*AGENTS, "all"], help="repeatable; default claude when installing")
    parser.add_argument("--skill", action="append", help="install only this skill (repeatable)")
    parser.add_argument("--project", default=".", help="project folder (default: current folder)")
    parser.add_argument("--global", dest="is_global", action="store_true", help="install in your home folder instead")
    parser.add_argument("--target", help="install into this skills folder (for other agents)")
    parser.add_argument("--force", action="store_true", help="replace skill folders and files that already exist")
    parser.add_argument("--dry-run", action="store_true", help="show what would happen, change nothing")
    parser.add_argument("--no-router", action="store_true", help="do not add skill-router")
    parser.add_argument("--legacy-rules", action="store_true", help="cursor: write one .cursor/rules/*.mdc per skill")
    parser.add_argument("--setup-mcp", action="store_true", help="print MCP config for the chosen agents (all by default)")
    parser.add_argument("--write", action="store_true", help="with --setup-mcp, merge the config into the files")
    parser.add_argument("--export-zip", metavar="SKILL", help="make an upload-ready zip of one skill")
    parser.add_argument("--out", default=".", help="with --export-zip, output folder")
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):  # Windows consoles with a legacy code page
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    skills = registry()
    if args.list:
        return list_skills(skills, args.tag)
    if args.export_zip:
        return export_zip(args.export_zip, args.out, skills)
    if args.setup_mcp:
        return setup_mcp(args)
    if not (args.agent or args.skill or args.target):
        parser.print_help()
        return 2
    args.agent = args.agent or ["claude"]
    return install(args, skills)


if __name__ == "__main__":
    sys.exit(main())
