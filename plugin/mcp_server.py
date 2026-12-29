#!/usr/bin/env python3
"""rohit-agent-skills: an MCP server for this skill library. Python 3.9+ standard library only.

Speaks JSON-RPC 2.0 over stdio (one message per line) in both protocol styles:
  * 2026-07-28 (stateless): each request carries `_meta`, clients may call server/discover;
  * 2024-11-05 to 2025-11-25: the initialize / notifications/initialized handshake.

Tools: list_skills(tag), match_skills(task_description, limit), load_skill(skill_name, file).
Skills are read from registry.json next to this server's parent folder; regenerate it with scripts/build_registry.py.
Nothing is written to stdout except protocol messages; diagnostics go to stderr. The server only reads files.
"""
from __future__ import annotations

import difflib
import json
import math
import os
import re
import sys
from pathlib import Path

ROOT = Path(os.environ.get("ROHIT_SKILLS_ROOT") or Path(__file__).resolve().parent.parent).resolve()
VERSION = "1.0.0"
SERVER_INFO = {"name": "rohit-agent-skills", "title": "Rohit Badetia's Agent Skills", "version": VERSION}
MODERN = ("2026-07-28",)
LEGACY = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
META_VERSION = "io.modelcontextprotocol/protocolVersion"
META_CAPABILITIES = "io.modelcontextprotocol/clientCapabilities"
META_SERVER = "io.modelcontextprotocol/serverInfo"
PARSE_ERROR, INVALID_REQUEST, METHOD_NOT_FOUND, INVALID_PARAMS, INTERNAL_ERROR, UNSUPPORTED_VERSION = -32700, -32600, -32601, -32602, -32603, -32022
MAX_FILE_BYTES = 200_000
ROUTER = "skill-router"
INSTRUCTIONS = (
    "A library of agent skills. For a task that may match one, call match_skills with the user's request, then load_skill on a "
    "high or medium confidence match and follow it. If nothing matches, do the task normally."
)

TOOLS = [
    {
        "name": "list_skills",
        "title": "List skills",
        "description": "List the skills in this library with a short description, tags and triggers. Optionally filter by tag.",
        "inputSchema": {
            "type": "object",
            "properties": {"tag": {"type": "string", "description": "Only skills carrying this tag, for example 'pdf' or 'design'. Empty lists all."}},
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
    },
    {
        "name": "match_skills",
        "title": "Match skills to a task",
        "description": "Recommend the skill or skills that fit a task. Pass the user's request in their own words (English or Hinglish).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "task_description": {"type": "string", "description": "The user's request or a short description of the task."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 5, "description": "Most matches to return (default 3)."},
            },
            "required": ["task_description"],
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
    },
    {
        "name": "load_skill",
        "title": "Load a skill",
        "description": "Return a skill's full SKILL.md instructions and the list of its bundled files. Pass `file` to read one bundled file.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "skill_name": {"type": "string", "description": "Skill name as listed, for example 'pdf'."},
                "file": {"type": "string", "description": "Optional path inside the skill folder, such as references/forms.md."},
            },
            "required": ["skill_name"],
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
    },
]


class ToolError(Exception):
    """A problem the model can fix by changing its arguments; reported inside the tool result."""


class ProtocolError(Exception):
    def __init__(self, code: int, message: str, data: object = None):
        super().__init__(message)
        self.code, self.message, self.data = code, message, data


# --------------------------------------------------------------------------- library
def load_registry() -> list[dict]:
    path = ROOT / "registry.json"
    try:
        skills = json.loads(path.read_text(encoding="utf-8"))["skills"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise ToolError(f"cannot read {path} ({exc}); run: python scripts/build_registry.py") from None
    return skills


STOPWORDS = set(
    "a an and are as at be but by can could do does for from get give have help i if in into is it its just me my need of on "
    "or our please should so some that the their them then there this to use using want was we what when which will with would you your "
    "hai ho hoon ka ke ki ko se mein par aur ya yeh ye woh mujhe mera meri mere apna apne apni kar karo karna do de dena chahiye ek".split()
)
ALIASES = {"ppt": "pptx", "powerpoint": "pptx", "xls": "xlsx", "workbook": "xlsx", "spreadsheet": "xlsx", "deck": "slide", "homepage": "landing",
           "website": "web", "site": "web", "phone": "mobile", "banao": "make", "bana": "make", "banani": "make", "banado": "make", "likho": "write", "naam": "name"}


def tokens(text: str) -> list[str]:
    out = []
    for word in re.findall(r"[a-z0-9]+|[\u0900-\u097f]+", text.lower()):
        if len(word) > 5 and word.endswith("ing"):
            word = word[:-3]
        elif len(word) > 4 and word.endswith("ed"):
            word = word[:-2]
            if len(word) > 3 and word[-1] == word[-2] and word[-1] not in "aeiousl":
                word = word[:-1]
        elif len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
            word = word[:-1]
        word = ALIASES.get(word, word)
        if word not in STOPWORDS:
            out.append(word)
    return out


def rank(task: str, skills: list[dict]) -> list[tuple[float, dict, list[str]]]:
    """Score every skill against the task: trigger phrases first, then name, tags and rarer description words."""
    task_tokens = set(tokens(task))
    plain_task = " ".join(tokens(task))
    documents = [set(tokens(s["description"] + " " + " ".join(s["triggers"]) + " " + " ".join(s["tags"]))) for s in skills]
    frequency: dict[str, int] = {}
    for doc in documents:
        for word in doc:
            frequency[word] = frequency.get(word, 0) + 1
    ranked = []
    for skill, doc in zip(skills, documents):
        if skill["name"] == ROUTER:
            continue
        why: list[str] = []
        phrase_scores = []
        for trigger in skill["triggers"]:
            words = set(tokens(trigger))
            if not words:
                continue
            hits = words & task_tokens
            share = len(hits) / len(words)
            if len(words) > 1 and f" {' '.join(tokens(trigger))} " in f" {plain_task} ":
                phrase_scores.append((8 + len(words), trigger))
            elif share == 1:
                phrase_scores.append((6 if len(words) == 1 else 4 + 2 * len(words), trigger))
            elif len(hits) >= 2 and share >= 0.5:
                phrase_scores.append((2 + len(hits) * share, trigger))
        score = 0.0
        if phrase_scores:
            phrase_scores.sort(reverse=True)
            score += phrase_scores[0][0] + 0.3 * sum(p[0] for p in phrase_scores[1:3])
            why.append(f"trigger: {phrase_scores[0][1]}")
        name_words = set(tokens(skill["name"].replace("-", " ")))
        if name_words <= task_tokens:
            score += 7
            why.append("names the skill")
        tag_hits = set(tokens(" ".join(skill["tags"]))) & task_tokens
        if tag_hits:
            score += 2 * len(tag_hits)
            why.append("tags: " + ", ".join(sorted(tag_hits)))
        rare = sum(math.log((len(skills) + 1) / (frequency[w] + 1)) for w in doc & task_tokens)
        score += 0.8 * rare
        ranked.append((round(score, 2), skill, why))
    ranked.sort(key=lambda r: (-r[0], r[1]["name"]))
    return ranked


def match(task: str, limit: int = 3) -> dict:
    ranked = [r for r in rank(task, load_registry()) if r[0] >= 3.5][:limit]
    matches = []
    for i, (score, skill, why) in enumerate(ranked):
        runner_up = ranked[1][0] if len(ranked) > 1 else 0
        confidence = "high" if i == 0 and score >= 10 and score >= 1.3 * runner_up else "medium" if score >= 5.5 else "low"
        matches.append({"name": skill["name"], "confidence": confidence, "score": score, "why": why, "description": short(skill["description"])})
    if not matches:
        note = "No skill clearly fits. Do the task normally; do not force a skill."
    elif matches[0]["confidence"] == "low":
        note = "Only weak matches. Load one only if its description really fits the task."
    else:
        note = "Load the first match with load_skill and follow it."
    return {"matches": matches, "note": note}


def short(description: str, limit: int = 220) -> str:
    text = " ".join(description.split())
    if len(text) <= limit:
        return text
    cut = text.rfind(". ", 0, limit)
    return text[: cut + 1] if cut > 80 else text[: limit - 3].rstrip() + "..."


def find_skill(name: str) -> dict:
    skills = load_registry()
    wanted = name.strip().lower()
    for skill in skills:
        if skill["name"] == wanted:
            return skill
    close = difflib.get_close_matches(wanted, [s["name"] for s in skills], n=3, cutoff=0.5)
    hint = f" Did you mean: {', '.join(close)}?" if close else " Call list_skills to see the names."
    raise ToolError(f"no skill named {name!r}.{hint}")


def skill_dir(skill: dict) -> Path:
    path = (ROOT / skill["path"]).resolve()
    if not path.is_relative_to(ROOT / "skills") or not (path / "SKILL.md").is_file():
        raise ToolError(f"skill folder for {skill['name']!r} is missing; rebuild the registry")
    return path


def bundled_files(folder: Path) -> list[str]:
    files = []
    for path in sorted(folder.rglob("*")):
        parts = path.relative_to(folder).parts
        if path.is_file() and parts[0] != "evals" and "__pycache__" not in parts and parts != ("SKILL.md",):
            files.append("/".join(parts))
    return files


def read_text(path: Path) -> str:
    if path.stat().st_size > MAX_FILE_BYTES:
        raise ToolError(f"{path.name} is larger than {MAX_FILE_BYTES // 1000} KB; read it from disk at {path}")
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        raise ToolError(f"{path.name} is a binary file; use it from disk at {path}") from None


# --------------------------------------------------------------------------- tools
def tool_list_skills(args: dict) -> str:
    tag = str(args.get("tag") or "").strip().lower()
    skills = [s for s in load_registry() if not tag or tag in [t.lower() for t in s["tags"]]]
    if not skills:
        tags = sorted({t for s in load_registry() for t in s["tags"]})
        raise ToolError(f"no skill has the tag {tag!r}. Tags: {', '.join(tags)}")
    rows = [{"name": s["name"], "origin": s["origin"], "description": short(s["description"]), "tags": s["tags"], "triggers": s["triggers"][:4]} for s in skills]
    return json.dumps({"count": len(rows), "skills": rows}, ensure_ascii=False)


def tool_match_skills(args: dict) -> str:
    task = args.get("task_description")
    if not isinstance(task, str) or not task.strip():
        raise ToolError("task_description must be a non-empty string")
    limit = args.get("limit", 3)
    if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 5:
        raise ToolError("limit must be an integer from 1 to 5")
    return json.dumps(match(task[:4000], limit), ensure_ascii=False)


def tool_load_skill(args: dict) -> str:
    name = args.get("skill_name")
    if not isinstance(name, str) or not name.strip():
        raise ToolError("skill_name must be a non-empty string")
    folder = skill_dir(find_skill(name))
    requested = args.get("file")
    if requested:
        if not isinstance(requested, str):
            raise ToolError("file must be a string path inside the skill folder")
        target = (folder / requested).resolve()
        if not target.is_relative_to(folder) or not target.is_file():
            raise ToolError(f"{requested!r} is not a file inside the {folder.name} skill")
        return read_text(target)
    content = read_text(folder / "SKILL.md")
    files = bundled_files(folder)
    listing = "\n".join(f"- {f}" for f in files[:150]) + (f"\n- ... {len(files) - 150} more" if len(files) > 150 else "")
    return (
        f"{content}\n\n---\nSkill folder on disk: {folder}\n"
        f"Bundled files (read one with load_skill(skill_name=\"{folder.name}\", file=...), or from disk):\n{listing or '- none'}"
    )


HANDLERS = {"list_skills": tool_list_skills, "match_skills": tool_match_skills, "load_skill": tool_load_skill}


# --------------------------------------------------------------------------- protocol
def call_tool(params: dict) -> dict:
    name = params.get("name")
    if name not in HANDLERS:
        raise ProtocolError(INVALID_PARAMS, f"Unknown tool: {name}")
    args = params.get("arguments")
    if args is None:
        args = {}
    if not isinstance(args, dict):
        raise ProtocolError(INVALID_PARAMS, "arguments must be an object")
    allowed = set(next(t for t in TOOLS if t["name"] == name)["inputSchema"]["properties"])
    try:
        if set(args) - allowed:
            raise ToolError(f"unknown argument(s): {', '.join(sorted(set(args) - allowed))}")
        text, failed = HANDLERS[name](args), False
    except ToolError as exc:
        text, failed = str(exc), True
    except Exception as exc:  # noqa: BLE001 - report to the model instead of crashing the server
        print(f"rohit-agent-skills: {name} failed: {exc!r}", file=sys.stderr)
        text, failed = f"the server could not complete {name}: {exc}", True
    return {"content": [{"type": "text", "text": text}], "isError": failed}


def modern_request(method: str, params: dict, meta: dict) -> dict:
    version = meta.get(META_VERSION)
    if version not in MODERN:
        raise ProtocolError(UNSUPPORTED_VERSION, "Unsupported protocol version", {"supported": [*MODERN, *LEGACY], "requested": version})
    if not isinstance(meta.get(META_CAPABILITIES), dict):
        raise ProtocolError(INVALID_PARAMS, f"missing _meta {META_CAPABILITIES}")
    cache = {"ttlMs": 300_000, "cacheScope": "public"}
    if method == "server/discover":
        result = {"supportedVersions": [*MODERN, *LEGACY], "capabilities": {"tools": {}}, "instructions": INSTRUCTIONS, **cache}
    elif method == "tools/list":
        result = {"tools": TOOLS, **cache}
    elif method == "tools/call":
        result = call_tool(params)
    else:
        raise ProtocolError(METHOD_NOT_FOUND, f"Method not found: {method}")
    return {"resultType": "complete", **result, "_meta": {META_SERVER: SERVER_INFO}}


def legacy_request(method: str, params: dict) -> dict:
    if method == "initialize":
        requested = params.get("protocolVersion")
        return {
            "protocolVersion": requested if requested in LEGACY else LEGACY[0],
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": SERVER_INFO,
            "instructions": INSTRUCTIONS,
        }
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": TOOLS}
    if method == "tools/call":
        return call_tool(params)
    if method == "server/discover":
        raise ProtocolError(INVALID_PARAMS, f"server/discover needs _meta {META_VERSION}")
    raise ProtocolError(METHOD_NOT_FOUND, f"Method not found: {method}")


def error(request_id: object, code: int, message: str, data: object = None) -> dict:
    body = {"code": code, "message": message}
    if data is not None:
        body["data"] = data
    return {"jsonrpc": "2.0", "id": request_id, "error": body}


def handle(message: object) -> dict | None:
    """One decoded message in, the response out (None for notifications and client responses)."""
    if not isinstance(message, dict):
        return error(None, INVALID_REQUEST, "Invalid Request")
    method = message.get("method")
    if method is None and ("result" in message or "error" in message):
        return None
    request_id = message.get("id")
    if message.get("jsonrpc") != "2.0" or not isinstance(method, str):
        return error(request_id, INVALID_REQUEST, "Invalid Request")
    if "id" not in message:
        return None
    params = message.get("params", {})
    if not isinstance(params, dict):
        return error(request_id, INVALID_PARAMS, "params must be an object")
    meta = params.get("_meta") if isinstance(params.get("_meta"), dict) else {}
    try:
        result = modern_request(method, params, meta) if META_VERSION in meta else legacy_request(method, params)
    except ProtocolError as exc:
        return error(request_id, exc.code, exc.message, exc.data)
    except Exception as exc:  # noqa: BLE001
        print(f"rohit-agent-skills: {method} failed: {exc!r}", file=sys.stderr)
        return error(request_id, INTERNAL_ERROR, "Internal error")
    return {"jsonrpc": "2.0", "id": request_id, "result": result}


def serve(stdin=None, stdout=None) -> None:
    stdin = stdin or sys.stdin.buffer
    stdout = stdout or sys.stdout.buffer

    def send(payload: object) -> None:
        line = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
        stdout.write(line.encode("utf-8") + b"\n")
        stdout.flush()

    for raw in iter(stdin.readline, b""):
        if not raw.strip():
            continue
        try:
            message = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError, RecursionError):
            send(error(None, PARSE_ERROR, "Parse error"))
            continue
        if isinstance(message, list):  # JSON-RPC batches, allowed by the 2025-03-26 protocol
            replies = [r for r in (handle(m) for m in message) if r is not None]
            if not message:
                send(error(None, INVALID_REQUEST, "Invalid Request"))
            elif replies:
                send(replies)
            continue
        reply = handle(message)
        if reply is not None:
            send(reply)


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv and argv[0] == "--version":
        print(VERSION)
        return 0
    try:
        serve()
    except (KeyboardInterrupt, BrokenPipeError):
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
