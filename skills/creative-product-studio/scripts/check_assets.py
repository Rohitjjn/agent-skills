#!/usr/bin/env python3
"""Check a product's assets: the manifest against files on disk, local references in the code, and SVG sanity.

    python scripts/check_assets.py manifest docs/product-studio/asset-manifest.json --root .
    python scripts/check_assets.py scan . [--public public --public static]
    python scripts/check_assets.py svg src/assets/darzi/darzi-rig.svg [more.svg ...]

manifest  validates the manifest (see validate_artifacts.py) and confirms every created or approved file exists under --root.
scan      finds local references in HTML, CSS, JS, TS, JSX, TSX, Vue and Svelte files that point at files that do not exist,
          and <img> tags with no alt attribute (alt="" is accepted: it marks a decorative image).
svg       parses each SVG and flags scripts, event handlers, external references, a missing viewBox, no accessible name or
          decorative marking, duplicate ids and heavy files. It refuses files that declare entities.

Exit codes: 0 nothing wrong, 1 problems found (warnings too with --strict), 2 the input could not be used.

Limits: references built at run time (template strings, concatenation, framework aliases such as @/ or ~/) cannot be resolved and
are skipped; a file that exists is not a file that is good. This does not judge artwork quality or consistency.
"""
from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import validate_artifacts  # noqa: E402

SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", ".nuxt", ".svelte-kit", "coverage", "__pycache__", ".venv", "venv"}
SCAN_EXTS = {".html", ".htm", ".css", ".scss", ".less", ".js", ".jsx", ".mjs", ".ts", ".tsx", ".vue", ".svelte"}
FILE_EXTS = {
    "css", "js", "mjs", "svg", "png", "jpg", "jpeg", "gif", "webp", "avif", "ico", "woff", "woff2", "ttf", "otf",
    "json", "webmanifest", "mp3", "mp4", "webm", "ogg", "wav", "pdf", "html", "htm", "riv", "lottie",
}
ATTR_RE = re.compile(r"""\b(src|href|poster|data-src)\s*=\s*(["'])(.*?)\2""", re.S)
SRCSET_RE = re.compile(r"""\bsrcset\s*=\s*(["'])(.*?)\1""", re.S)
CSS_URL_RE = re.compile(r"""url\(\s*(["']?)(.*?)\1\s*\)""", re.S)
CSS_IMPORT_RE = re.compile(r"""@import\s+(["'])([^"']+)\1""")
JS_IMPORT_RE = re.compile(r"""(?:import\s+(?:[\w*{},\s]+\s+from\s+)?|import\(\s*)(["'])([^"']+)\1""")
NEW_URL_RE = re.compile(r"""new\s+URL\(\s*(["'])([^"']+)\1\s*,\s*import\.meta\.url""")
IMG_RE = re.compile(r"<img\b[^>]*>", re.I | re.S)
ALT_RE = re.compile(r"""\balt\s*(=|(?=[\s/>]))""", re.I)
SCHEME_RE = re.compile(r"^(?:[a-zA-Z][a-zA-Z0-9+.\-]*:|//)")


def line_of(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def candidate_refs(path: Path, text: str):
    """Yield (line, reference) for every literal local-file reference found in a source file."""
    suffix = path.suffix.lower()
    code = suffix in {".js", ".jsx", ".mjs", ".ts", ".tsx"}
    if suffix not in {".css", ".scss", ".less"}:
        for m in ATTR_RE.finditer(text):
            yield line_of(text, m.start()), m.group(3)
        for m in SRCSET_RE.finditer(text):
            for part in m.group(2).split(","):
                if part.strip():
                    yield line_of(text, m.start()), part.strip().split()[0]
    if suffix in {".css", ".scss", ".less", ".html", ".htm", ".vue", ".svelte"}:
        for m in CSS_URL_RE.finditer(text):
            yield line_of(text, m.start()), m.group(2)
        for m in CSS_IMPORT_RE.finditer(text):
            yield line_of(text, m.start()), m.group(2)
    if code or suffix in {".vue", ".svelte"}:
        for m in JS_IMPORT_RE.finditer(text):
            ref = m.group(2)
            if ref.startswith((".", "/")):
                yield line_of(text, m.start()), ref
        for m in NEW_URL_RE.finditer(text):
            yield line_of(text, m.start()), m.group(2)


def resolve_ref(ref: str, source: Path, root: Path, public: list[str]) -> tuple[bool, list[Path]] | None:
    """Return None when the reference should be ignored, else (exists, places looked in)."""
    ref = ref.strip()
    if not ref or ref.startswith(("#", "~", "@")) or SCHEME_RE.match(ref) or re.search(r"[{}$<>`]|\bvar\(", ref):
        return None
    clean = unquote(ref.split("#")[0].split("?")[0])
    if not clean or clean.endswith("/"):
        return None
    if clean.rsplit(".", 1)[-1].lower() not in FILE_EXTS or "." not in clean.rsplit("/", 1)[-1]:
        return None
    if clean.startswith("/"):
        places = [root / clean.lstrip("/")] + [root / p / clean.lstrip("/") for p in public]
    else:
        places = [source.parent / clean]
    return any(p.exists() for p in places), places


def cmd_scan(args: argparse.Namespace) -> int:
    root = Path(args.dir).resolve()
    if not root.is_dir():
        print(f"ERROR not a directory: {root}", file=sys.stderr)
        return 2
    public = args.public or ["public", "static"]
    problems = 0
    files = 0
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in SCAN_EXTS or set(path.relative_to(root).parts) & SKIP_DIRS:
            continue
        files += 1
        text = path.read_text(encoding="utf-8", errors="replace")
        rel = path.relative_to(root)
        seen: set[tuple[int, str]] = set()
        found: list[tuple[int, str]] = []
        for line, ref in candidate_refs(path, text):
            outcome = resolve_ref(ref, path, root, public)
            if outcome is None or outcome[0] or (line, ref) in seen:
                continue
            seen.add((line, ref))
            looked = ", ".join(str(p.relative_to(root)) if p.is_relative_to(root) else str(p) for p in outcome[1][:3])
            found.append((line, f"BROKEN {rel}:{line} '{ref}' not found (looked at {looked})"))
        if path.suffix.lower() in {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte"}:
            for m in IMG_RE.finditer(text):
                if not ALT_RE.search(m.group(0)):
                    line = line_of(text, m.start())
                    found.append((line, f"NOALT  {rel}:{line} <img> has no alt attribute (use alt=\"\" if it is decorative)"))
        for _, message in sorted(found):
            print(message)
        problems += len(found)
    print(f"scan: {files} file(s) read, {problems} problem(s).")
    if files == 0:
        print("Nothing was scanned: no HTML, CSS, JS, TS, Vue or Svelte files under that directory.")
    return 1 if problems else 0


def cmd_manifest(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    try:
        result = validate_artifacts.validate_file("asset-manifest", Path(args.file), root=root)
    except validate_artifacts.LoadError as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 2
    for message in result["errors"]:
        print(f"ERROR {message}")
    for message in result["warnings"]:
        print(f"WARN  {message}")
    print(f"manifest: {len(result['errors'])} error(s), {len(result['warnings'])} warning(s); file paths resolved under {root}")
    return 1 if result["errors"] or (args.strict and result["warnings"]) else 0


def local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def check_svg(path: Path) -> tuple[list[str], list[str]]:
    errs: list[str] = []
    warns: list[str] = []
    try:
        raw = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return [f"cannot read: {exc}"], warns
    if re.search(r"<!ENTITY|<!DOCTYPE[^>]*\[", raw):
        return ["declares entities or an internal DTD; refused rather than parsed"], warns
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        return [f"not well-formed XML: {exc}"], warns
    if local(root.tag) != "svg":
        return [f"root element is <{local(root.tag)}>, not <svg>"], warns
    if not root.get("viewBox"):
        warns.append("no viewBox, so it cannot scale with its container")
    names = [local(e.tag) for e in root.iter()]
    if "script" in names:
        errs.append("contains a <script> element")
    if "foreignObject" in names:
        warns.append("uses <foreignObject>, which is poorly supported outside browsers")
    if "text" in names:
        warns.append("contains <text>; it depends on installed fonts, so convert to paths or use HTML text")
    seen_ids: dict[str, int] = {}
    for el in root.iter():
        for attr, value in el.attrib.items():
            name = local(attr)
            if name.lower().startswith("on"):
                errs.append(f"event handler attribute '{name}' on <{local(el.tag)}>")
            if name == "href" and isinstance(value, str):
                if value.lower().startswith("javascript:"):
                    errs.append("javascript: reference")
                elif re.match(r"^(https?:)?//", value):
                    warns.append(f"external reference {value[:60]}")
            if name == "id":
                seen_ids[value] = seen_ids.get(value, 0) + 1
    for value, count in seen_ids.items():
        if count > 1:
            warns.append(f"id '{value}' appears {count} times; url(#id) references become ambiguous")
    hidden = root.get("aria-hidden") == "true"
    named = root.get("role") == "img" and (
        root.get("aria-label") or root.get("aria-labelledby") or any(local(e.tag) == "title" and (e.text or "").strip() for e in root.iter())
    )
    if not hidden and not named:
        warns.append("neither informative (role=\"img\" plus a title or aria-label) nor decorative (aria-hidden=\"true\"); when used with an img element, alt text does this job instead")
    size = path.stat().st_size
    if size > 100_000:
        warns.append(f"{size // 1024} KB is heavy for an illustration; simplify paths or reduce precision")
    return errs, warns


def cmd_svg(args: argparse.Namespace) -> int:
    bad = 0
    for name in args.files:
        path = Path(name)
        if not path.is_file():
            print(f"ERROR not a file: {path}", file=sys.stderr)
            return 2
        errs, warns = check_svg(path)
        for message in errs:
            print(f"ERROR {path}: {message}")
        for message in warns:
            print(f"WARN  {path}: {message}")
        if not errs and not warns:
            print(f"ok    {path}")
        bad += len(errs) + (len(warns) if args.strict else 0)
    return 1 if bad else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    m = sub.add_parser("manifest")
    m.add_argument("file")
    m.add_argument("--root", default=".", help="project root that manifest paths are relative to (default: .)")
    m.add_argument("--strict", action="store_true")
    m.set_defaults(func=cmd_manifest)
    s = sub.add_parser("scan")
    s.add_argument("dir")
    s.add_argument("--public", action="append", help="extra folder, relative to dir, that serves root-relative URLs (default: public and static)")
    s.set_defaults(func=cmd_scan)
    v = sub.add_parser("svg")
    v.add_argument("files", nargs="+")
    v.add_argument("--strict", action="store_true", help="warnings fail too")
    v.set_defaults(func=cmd_svg)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
