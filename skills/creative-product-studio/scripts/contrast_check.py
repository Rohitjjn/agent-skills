#!/usr/bin/env python3
"""WCAG 2.x contrast checks for hex colours and for the pairs declared in a design-tokens file.

    python scripts/contrast_check.py pair "#1f2a24" "#f6efe2"            # body text, level AA
    python scripts/contrast_check.py pair "#767676" "#ffffff" --large    # large text
    python scripts/contrast_check.py pair "#2f6b4f" "#f6efe2" --ui       # component or graphic
    python scripts/contrast_check.py suggest "#8a8a8a" "#ffffff"         # nearest colour that passes
    python scripts/contrast_check.py tokens docs/product-studio/design-tokens.json [--theme night] [--level AAA]

Exit codes: 0 every checked pair passes, 1 a pair fails (or, with --strict, was skipped), 2 the input could not be used.

What this cannot determine: text over photographs, gradients or video; translucent backgrounds; colours written as
rgb(), hsl(), oklch() and so on (they are reported as skipped, never passed); states such as hover and disabled
unless you declare a pair for them; and whether colour is the only carrier of meaning. A passing ratio does not
make a palette good or a page accessible.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import _color  # noqa: E402
import _tokens  # noqa: E402
import validate_artifacts  # noqa: E402

ROLE_KIND = {"body-text": "text", "large-text": "large", "ui-component": "ui", "graphic": "ui"}
KIND_LABEL = {"text": "normal text", "large": "large text", "ui": "UI component or graphic"}


def cmd_pair(args: argparse.Namespace) -> int:
    kind = "large" if args.large else "ui" if args.ui else "text"
    try:
        value = _color.ratio(args.foreground, args.background)
        needed = _color.required(kind, args.level)
    except ValueError as exc:
        print(f"ERROR {exc}. Only hex colours are supported; convert other formats to hex first.", file=sys.stderr)
        return 2
    print(f"foreground {args.foreground}  background {args.background}")
    print(f"contrast ratio {value:.2f}:1")
    for level in ("AA", "AAA"):
        for k in ("text", "large", "ui"):
            if level == "AAA" and k == "ui":
                continue
            need = _color.required(k, level)
            print(f"  {level:<3} {KIND_LABEL[k]:<24} needs {need:<4} {'pass' if value >= need else 'FAIL'}")
    ok = value >= needed
    print(f"Checked as {KIND_LABEL[kind]}, {args.level.upper()}, needs {needed}: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def cmd_suggest(args: argparse.Namespace) -> int:
    kind = "large" if args.large else "ui" if args.ui else "text"
    try:
        needed = _color.required(kind, args.level)
        current = _color.ratio(args.foreground, args.background)
    except ValueError as exc:
        print(f"ERROR {exc}. Only hex colours are supported.", file=sys.stderr)
        return 2
    if current >= needed:
        print(f"{args.foreground} on {args.background} is {current:.2f}:1 and already meets {needed}.")
        return 0
    found = _color.suggest(args.foreground, args.background, needed)
    if found is None:
        print(f"No colour of this hue reaches {needed}:1 on {args.background}; change the background or the hue.")
        return 1
    print(f"{args.foreground} is {current:.2f}:1 (needs {needed}). Nearest passing colour of the same hue: {found} at {_color.ratio(found, args.background):.2f}:1")
    return 0


def cmd_tokens(args: argparse.Namespace) -> int:
    try:
        data = validate_artifacts.load_file(Path(args.file))
    except validate_artifacts.LoadError as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 2
    if not isinstance(data, dict):
        print("ERROR the tokens file must contain an object", file=sys.stderr)
        return 2
    tokens, problems = _tokens.flatten(data.get("tokens"))
    if problems:
        print("ERROR the token tree is malformed; run validate_artifacts.py design-tokens first:", file=sys.stderr)
        for problem in problems[:5]:
            print(f"  {problem}", file=sys.stderr)
        return 2
    colours = [t for t in tokens.values() if t.type == "color"]
    pairs = [p for p in (data.get("contrastPairs") or []) if isinstance(p, dict)]
    if not colours:
        print("No colour tokens, nothing to check.")
        return 0
    if not pairs:
        print("FAIL no contrastPairs declared. Declare the text, surface, action and focus pairs the product uses so they can be checked.")
        return 1
    for n, pair in enumerate(pairs):
        minimum = pair.get("min", 4.5)
        ok = isinstance(pair.get("foreground"), str) and isinstance(pair.get("background"), str) and pair.get("role") in ROLE_KIND
        if not ok or isinstance(minimum, bool) or not isinstance(minimum, (int, float)):
            print(f"ERROR contrastPairs[{n}] is malformed (needs foreground, background and a role from {', '.join(ROLE_KIND)}); "
                  "run validate_artifacts.py design-tokens", file=sys.stderr)
            return 2
    try:
        themes = [args.theme] if args.theme else [None, *(data.get("themes") or {})]
        for theme in themes:
            _tokens.theme_overrides(data, theme)
    except _tokens.TokenError as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 2

    failures = skipped = checked = 0
    print(f"{'theme':<8} {'foreground':<34} {'background':<34} {'role':<13} {'ratio':>6} {'needs':>6}  result")
    for theme in themes:
        overrides = _tokens.theme_overrides(data, theme)
        for pair in pairs:
            fg_ref = _tokens.normalise_ref(pair["foreground"])
            bg_ref = _tokens.normalise_ref(pair["background"])
            label = f"{theme or 'base':<8} {fg_ref:<34} {bg_ref:<34} {pair['role']:<13}"
            try:
                fg = _tokens.resolve(fg_ref, tokens, overrides)
                bg = _tokens.resolve(bg_ref, tokens, overrides)
            except _tokens.TokenError as exc:
                print(f"{label} {'':>6} {'':>6}  SKIP ({exc})")
                skipped += 1
                continue
            if not (_color.is_hex(fg) and _color.is_hex(bg)):
                print(f"{label} {'':>6} {'':>6}  SKIP (not a hex colour: convert {fg if not _color.is_hex(fg) else bg})")
                skipped += 1
                continue
            needed = pair.get("min") or _color.required(ROLE_KIND[pair["role"]], args.level)
            try:
                value = _color.ratio(fg, bg)
            except ValueError as exc:
                print(f"{label} {'':>6} {'':>6}  SKIP ({exc})")
                skipped += 1
                continue
            checked += 1
            ok = value >= needed
            failures += 0 if ok else 1
            line = f"{label} {value:>6.2f} {needed:>6}  {'pass' if ok else 'FAIL'}"
            if not ok:
                fix = _color.suggest(fg, bg, needed)
                line += f" (nearest passing foreground: {fix})" if fix else " (no passing colour of this hue)"
            print(line)
    print(f"{checked} pair(s) checked, {failures} failed, {skipped} skipped.")
    if skipped:
        print("Skipped pairs were NOT verified.")
    return 1 if failures or (args.strict and skipped) else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    for name, helper in (("pair", cmd_pair), ("suggest", cmd_suggest)):
        p = sub.add_parser(name)
        p.add_argument("foreground")
        p.add_argument("background")
        group = p.add_mutually_exclusive_group()
        group.add_argument("--large", action="store_true", help="large text (at least 24px, or 18.66px bold)")
        group.add_argument("--ui", action="store_true", help="interface component or graphic")
        p.add_argument("--level", choices=["AA", "AAA", "aa", "aaa"], default="AA")
        p.set_defaults(func=helper)
    t = sub.add_parser("tokens")
    t.add_argument("file")
    t.add_argument("--theme", help="check only this theme (default: the base theme and every declared theme)")
    t.add_argument("--level", choices=["AA", "AAA", "aa", "aaa"], default="AA")
    t.add_argument("--strict", action="store_true", help="a skipped pair counts as a failure")
    t.set_defaults(func=cmd_tokens)
    args = parser.parse_args(argv)
    args.level = args.level.upper()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
