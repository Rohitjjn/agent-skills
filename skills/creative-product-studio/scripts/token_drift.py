#!/usr/bin/env python3
"""Find colours and primary font families in a project's code that its design tokens do not declare.

    python scripts/token_drift.py docs/product-studio/design-tokens.json . [--fail-on-drift]
    python scripts/token_drift.py tokens.json src --allow "#ffffff" --exclude "src/vendor/*"

Reads colour literals (hex and integer rgb()/rgba()) from CSS-like declarations and from quoted strings, and the first family
of each font-family declaration, then compares them with every colour and font token in every theme. Each stray colour is
listed with the nearest token and the perceptual distance (delta E, about 2 is barely visible, above 10 is clearly different).

Exit codes: 0 advisory run (drift is printed but does not fail), 1 drift found and --fail-on-drift given, 2 input unusable.

Limits: colours written as hsl(), oklch(), lab() and similar are counted but not compared; styles built at run time, images,
and SVG artwork are not read; a literal in the tokens file itself is the definition, so that file is skipped. Drift is a
question to answer (add a token, or use the existing one), not always a defect.
"""
from __future__ import annotations

import argparse
import fnmatch
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import _color  # noqa: E402
import _tokens  # noqa: E402
import validate_artifacts  # noqa: E402

SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", ".nuxt", ".svelte-kit", "coverage", "__pycache__", ".venv", "venv"}
SCAN_EXTS = {".css", ".scss", ".less", ".html", ".htm", ".js", ".jsx", ".mjs", ".ts", ".tsx", ".vue", ".svelte"}
DECL_RE = re.compile(r"(?:^|[{;\"'])\s*([\w-]+)\s*:\s*([^;{}\n]+)", re.M)
QUOTED_HEX_RE = re.compile(r"""(["'`])(#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4}))\1""")
HEX_IN_VALUE_RE = re.compile(r"(?<![\w&#])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})(?![\w-])")
RGB_RE = re.compile(r"rgba?\(\s*(\d{1,3})\s*[, ]\s*(\d{1,3})\s*[, ]\s*(\d{1,3})\s*(?:[,/]\s*[\d.]+%?\s*)?\)")
OTHER_COLOR_RE = re.compile(r"\b(?:hsla?|hwb|lab|lch|oklab|oklch|color-mix)\(")
FONT_RE = re.compile(r"font-family\s*:\s*([^;}\n]+)", re.I)
GENERIC_FONTS = {
    "serif", "sans-serif", "monospace", "cursive", "fantasy", "system-ui", "ui-sans-serif", "ui-serif", "ui-monospace", "ui-rounded",
    "inherit", "initial", "unset", "revert", "emoji", "math", "fangsong", "-apple-system", "blinkmacsystemfont",
}


ANCHOR_CONTEXT_RE = re.compile(r"""(?:href|src|\bto|\bfor|\bid|\bname|aria-[\w-]+|data-[\w-]+)\s*[~^$*|]?=\s*$""", re.I)


def line_of(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def declared(data: dict) -> tuple[dict[str, str], set[str]]:
    """All colour tokens (base and every theme) as {label: normalised hex}, and the declared font family names."""
    tokens, problems = _tokens.flatten(data.get("tokens"))
    if problems:
        raise ValueError("the token tree is malformed; run validate_artifacts.py design-tokens first")
    colours: dict[str, str] = {}
    fonts: set[str] = set()
    for theme in [None, *(data.get("themes") or {})]:
        overrides = _tokens.theme_overrides(data, theme)
        for path, token in tokens.items():
            try:
                value = _tokens.resolve(path, tokens, overrides)
            except _tokens.TokenError:
                continue
            if token.type == "color" and _color.is_hex(value):
                colours.setdefault(_color.normalise(value), path if theme is None else f"{path} ({theme} theme)")
            if token.type == "fontFamily":
                for name in value if isinstance(value, list) else [value]:
                    fonts.add(str(name).strip().strip("'\"").lower())
    return {hexv: label for hexv, label in colours.items()}, fonts


def colours_in(text: str):
    """Yield (line, normalised hex) for each comparable colour literal."""
    for m in QUOTED_HEX_RE.finditer(text):
        if ANCHOR_CONTEXT_RE.search(text[max(0, m.start() - 16):m.start()]):
            continue  # href="#add" is a fragment link, not a colour
        yield line_of(text, m.start()), _color.normalise(m.group(2))
    for decl in DECL_RE.finditer(text):
        value = decl.group(2)
        base = decl.start(2)
        for m in HEX_IN_VALUE_RE.finditer(value):
            yield line_of(text, base + m.start()), _color.normalise(m.group(0))
        for m in RGB_RE.finditer(value):
            r, g, b = (int(x) for x in m.groups())
            if max(r, g, b) <= 255:
                yield line_of(text, base + m.start()), _color.to_hex((r, g, b))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("tokens", help="design-tokens .json or .yaml file")
    parser.add_argument("project", help="project directory to scan")
    parser.add_argument("--allow", action="append", default=[], help="a hex colour to accept even though it is not a token (repeatable)")
    parser.add_argument("--exclude", action="append", default=[], help="glob, relative to the project, of files to skip (repeatable)")
    parser.add_argument("--fail-on-drift", action="store_true", help="exit 1 when drift is found")
    args = parser.parse_args(argv)

    tokens_path = Path(args.tokens).resolve()
    project = Path(args.project).resolve()
    if not project.is_dir():
        print(f"ERROR not a directory: {project}", file=sys.stderr)
        return 2
    try:
        data = validate_artifacts.load_file(tokens_path)
        if not isinstance(data, dict):
            raise ValueError("the tokens file must contain an object")
        colours, fonts = declared(data)
        allowed = {_color.normalise(a) for a in args.allow if _color.is_hex(a)}
    except (validate_artifacts.LoadError, ValueError) as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 2
    if not colours and not fonts:
        print("ERROR the tokens file declares no colour or font tokens to compare against", file=sys.stderr)
        return 2

    stray: dict[str, list[str]] = {}
    stray_fonts: list[str] = []
    other_formats = files = 0
    for path in sorted(project.rglob("*")):
        rel = path.relative_to(project)
        if (
            not path.is_file()
            or path.suffix.lower() not in SCAN_EXTS
            or path.resolve() == tokens_path
            or set(rel.parts) & SKIP_DIRS
            or ".min." in path.name
            or any(fnmatch.fnmatch(str(rel), pattern) for pattern in args.exclude)
        ):
            continue
        files += 1
        text = path.read_text(encoding="utf-8", errors="replace")
        other_formats += len(OTHER_COLOR_RE.findall(text))
        reported: set[tuple[int, str]] = set()
        for line, hexv in colours_in(text):
            if hexv in colours or hexv in allowed or (line, hexv) in reported:
                continue
            reported.add((line, hexv))
            stray.setdefault(hexv, []).append(f"{rel}:{line}")
        for m in FONT_RE.finditer(text):
            first = m.group(1).split(",")[0].strip().strip("'\"").lower()
            if first and not first.startswith(("var(", "$", "@")) and first not in GENERIC_FONTS and first not in fonts:
                stray_fonts.append(f"{rel}:{line_of(text, m.start())} font-family starts with '{first}', not a declared font token")

    for hexv, places in sorted(stray.items(), key=lambda kv: -len(kv[1])):
        near = _color.nearest(hexv, {label: h for h, label in colours.items()})
        hint = f"; nearest token {near[0]} ({near[1]}), delta E {near[2]:.1f}" if near else ""
        if near and near[2] < 3:
            hint += " (a near-copy: use the token)"
        print(f"DRIFT colour {hexv} used {len(places)} time(s), first at {places[0]}{hint}")
    for message in stray_fonts:
        print(f"DRIFT font {message}")
    print(f"token_drift: {files} file(s) read, {len(stray)} off-token colour(s), {len(stray_fonts)} off-token font declaration(s).")
    if other_formats:
        print(f"Not compared: {other_formats} colour literal(s) written as hsl(), oklch(), lab(), color-mix() or similar.")
    if files == 0:
        print("Nothing was scanned: no CSS, HTML, JS, TS, Vue or Svelte files found.")
    return 1 if args.fail_on_drift and (stray or stray_fonts) else 0


if __name__ == "__main__":
    sys.exit(main())
