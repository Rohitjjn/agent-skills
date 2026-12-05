#!/usr/bin/env python3
"""Turn a theme spec into validated design tokens.

The creative decisions (what this subject looks like) are yours. This script checks the
parts that are arithmetic, and writes the files every artifact type needs.

    python make_theme.py spec.json --out theme/        # validate, then write tokens
    python make_theme.py spec.json --check             # validate only
    python make_theme.py --example > spec.json         # print a starter spec

Writes to --out:  theme.json  tokens.css  pptx-theme.json  theme.md

Errors (exit 1): missing roles or fonts, text pairs under WCAG AA. Warnings: palette sits
on a common default (cream + terracotta, near-black + acid accent, purple on white, tinted
black), a typeface is a common default, or the palette is within a hair of a bundled preset.
Standard library only; contrast.py must sit next to this file.
"""
from __future__ import annotations

import argparse
import colorsys
import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from contrast import hex_to_rgb, nearest_passing, ratio, rgb_to_hex  # noqa: E402

REQUIRED_ROLES = ("bg", "surface", "text", "muted", "accent", "accent_text")
COMMON_FONTS = {"inter", "roboto", "arial", "helvetica", "open sans", "poppins", "montserrat", "lato", "dm sans",
                "space grotesk", "plus jakarta sans", "manrope", "playfair display", "fraunces", "instrument serif",
                "cormorant garamond", "dm serif display", "newsreader", "dejavu sans", "freesans", "system-ui"}
TINTED_BLACKS = {"#0b0b0b", "#0a0a0a", "#0d0d0d", "#111111", "#121212"}
EXAMPLE = {
    "name": "Tidewrack",
    "description": "A tide-table identity for shoreline walkers: kelp, brine and a single warning flag.",
    "roles": {"bg": "#e9efe6", "surface": "#dbe5dc", "text": "#14221f", "muted": "#3e5750",
              "accent": "#2f5d50", "accent_text": "#f4f8f2", "flag": "#b3261e"},
    "fonts": {
        "display": {"family": "Gloock", "fallback": "Georgia, serif", "source": "google"},
        "body": {"family": "Bricolage Grotesque", "fallback": "'Gill Sans', sans-serif", "source": "google"},
    },
    "shape": {"radius": {"sm": "2px", "md": "4px", "lg": "10px"}},
    "type_scale_ratio": 1.25,
    "motion": "none on load; 150ms colour change on hover only",
    "best_for": "Reference tools, field guides, anything read outdoors on a bright phone screen.",
}


# ----------------------------------------------------------------------------- colour science
def _lin(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _gam(c: float) -> float:
    c = max(0.0, min(1.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def to_oklch(hex_: str) -> tuple[float, float, float]:
    r, g, b = (_lin(c / 255) for c in hex_to_rgb(hex_))
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    bb = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return L, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360


def from_oklch(L: float, C: float, h: float) -> str:
    """Gamut-map by reducing chroma until the colour fits sRGB."""
    for _ in range(40):
        a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
        l_ = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
        m_ = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
        s_ = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
        rgb = (4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
               -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
               -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_)
        if all(-0.0005 <= c <= 1.0005 for c in rgb) or C < 1e-4:
            return rgb_to_hex(tuple(_gam(c) * 255 for c in rgb))
        C *= 0.93
    return rgb_to_hex(tuple(_gam(c) * 255 for c in rgb))


STEPS = {"50": 0.97, "100": 0.93, "200": 0.86, "300": 0.78, "400": 0.69,
         "500": 0.60, "600": 0.52, "700": 0.44, "800": 0.35, "900": 0.26}


def _taper(L: float) -> float:
    """Chroma follows lightness: full in the middle, fading toward very light and very dark steps."""
    if L > 0.75:
        return max(0.12, (1 - L) / 0.25)
    if L < 0.35:
        return max(0.35, L / 0.35)
    return 1.0


def ramp(hex_: str, chroma_cap: float | None = None) -> dict[str, str]:
    _, C, h = to_oklch(hex_)
    C = min(C, chroma_cap) if chroma_cap is not None else C
    return {k: from_oklch(L, C * _taper(L), h) for k, L in STEPS.items()}


def lab(hex_: str) -> tuple[float, float, float]:
    r, g, b = (_lin(c / 255) for c in hex_to_rgb(hex_))
    x = (0.4124564 * r + 0.3575761 * g + 0.1804375 * b) / 0.95047
    y = 0.2126729 * r + 0.7151522 * g + 0.0721750 * b
    z = (0.0193339 * r + 0.1191920 * g + 0.9503041 * b) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116  # noqa: E731
    return 116 * f(y) - 16, 500 * (f(x) - f(y)), 200 * (f(y) - f(z))


def delta_e(a: str, b: str) -> float:
    return math.dist(lab(a), lab(b))


def _hls(hex_: str):
    h, l, s = colorsys.rgb_to_hls(*(c / 255 for c in hex_to_rgb(hex_)))
    return h * 360, l, s


# ----------------------------------------------------------------------------- validation
def validate(spec: dict, presets: list[dict]) -> tuple[list[str], list[str]]:
    errors, warns = [], []
    roles = spec.get("roles", {})
    for r in REQUIRED_ROLES:
        v = roles.get(r)
        if not isinstance(v, str) or not re.match(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$", v):
            errors.append(f"roles.{r} must be a hex colour, got {v!r}")
    for key in ("name", "description"):
        if not spec.get(key):
            errors.append(f"{key} is required")
    fonts = spec.get("fonts", {})
    for slot in ("display", "body"):
        f = fonts.get(slot)
        if not isinstance(f, dict) or not f.get("family") or not f.get("fallback"):
            errors.append(f"fonts.{slot} needs family and fallback (a real stack, so text survives a failed load)")
        elif f["family"].lower() in COMMON_FONTS:
            warns.append(f"fonts.{slot}: {f['family']} is a common default; pick it only if the brief asks for it")
    if errors:
        return errors, warns

    def need(fg, bg, minimum, label, hard=True):
        r = ratio(roles[fg], roles[bg])
        if r < minimum:
            fix = nearest_passing(roles[fg], roles[bg], minimum)
            msg = f"{label}: {fg} {roles[fg]} on {bg} {roles[bg]} is {r:.2f}:1, needs {minimum}:1" + (f" (try {fix})" if fix else "")
            (errors if hard else warns).append(msg)

    need("text", "bg", 4.5, "body text")
    need("text", "surface", 4.5, "text on surface")
    need("muted", "bg", 4.5, "secondary text")
    need("muted", "surface", 4.5, "secondary text on surface", hard=False)
    need("accent_text", "accent", 4.5, "label on accent fill")
    need("accent", "bg", 3.0, "accent as UI part or large text")
    if ratio(roles["accent"], roles["bg"]) < 4.5:
        warns.append("accent is under 4.5:1 on bg: use it for fills, rules and large text, not small link text")

    bgs = [roles["bg"], roles["surface"]]
    colors = [v for v in roles.values() if isinstance(v, str)]

    def cream(h):
        r, g, b = hex_to_rgb(h)
        return 238 <= r <= 252 and 232 <= g <= 248 and 215 <= b <= 240 and r >= g >= b and r - b >= 8

    def terracotta(h):
        hh, l, s = _hls(h)
        return 8 <= hh <= 24 and s >= 0.4 and 0.38 <= l <= 0.65

    def acid(h):
        hh, l, s = _hls(h)
        return s >= 0.75 and l >= 0.45 and (65 <= hh <= 155 or hh <= 18 or hh >= 350)

    def purple(h):
        hh, l, s = _hls(h)
        return 245 <= hh <= 300 and s >= 0.35 and 0.25 <= l <= 0.8

    if any(cream(b) for b in bgs) and any(terracotta(c) for c in colors):
        warns.append("warm cream + terracotta is the most common generated palette right now; keep it only if the subject earns it")
    if any(max(hex_to_rgb(b)) <= 34 for b in bgs) and any(acid(c) for c in colors):
        warns.append("near-black + a single acid-green or vermilion accent is a common generated palette")
    if purple(roles["accent"]) and min(hex_to_rgb(roles["bg"])) > 225:
        warns.append("purple accent on a near-white background is the classic generated look")
    tinted = [c for c in colors if c.lower() in TINTED_BLACKS]
    if tinted:
        warns.append(f"{', '.join(tinted)} is the stock 'tinted near-black'; derive your dark from the palette's own hue instead")
    for p in presets:
        d = sum(delta_e(roles[k], p["roles"][k]) for k in ("bg", "text", "accent")) / 3
        if d < 10:
            warns.append(f"palette is within ΔE {d:.1f} of the bundled preset '{p['name']}': that is a preset, not an identity")
    return errors, warns


# ----------------------------------------------------------------------------- writers
def write_outputs(spec: dict, out: Path, presets) -> None:
    out.mkdir(parents=True, exist_ok=True)
    roles = spec["roles"]
    accent_ramp = ramp(roles["accent"])
    bg_h = to_oklch(roles["bg"])[2]
    neutral = {k: from_oklch(L, 0.012, bg_h) for k, L in STEPS.items()}
    ratio_n = float(spec.get("type_scale_ratio", 1.25))
    radius = spec.get("shape", {}).get("radius", {"sm": "2px", "md": "4px", "lg": "8px"})
    report = {
        "text_on_bg": round(ratio(roles["text"], roles["bg"]), 2),
        "muted_on_bg": round(ratio(roles["muted"], roles["bg"]), 2),
        "accent_text_on_accent": round(ratio(roles["accent_text"], roles["accent"]), 2),
        "accent_on_bg": round(ratio(roles["accent"], roles["bg"]), 2),
    }
    (out / "theme.json").write_text(json.dumps({**spec, "ramps": {"accent": accent_ramp, "neutral": neutral}, "contrast": report}, indent=2), encoding="utf-8")

    css = [f"/* {spec['name']}: {spec['description']} */", ":root {"]
    for k, v in roles.items():
        css.append(f"  --color-{k.replace('_', '-')}: {v};")
    for k, v in accent_ramp.items():
        css.append(f"  --accent-{k}: {v};")
    for k, v in neutral.items():
        css.append(f"  --neutral-{k}: {v};")
    for slot, f in spec["fonts"].items():
        css.append(f"  --font-{slot}: \"{f['family']}\", {f['fallback']};")
    for k, v in radius.items():
        css.append(f"  --radius-{k}: {v};")
    for n in range(-2, 6):
        css.append(f"  --step-{n}: {ratio_n ** n:.3f}rem;")
    css += ["}", "@media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation: none !important; transition: none !important; } }"]
    (out / "tokens.css").write_text("\n".join(css) + "\n", encoding="utf-8")

    pp = {"name": spec["name"], "colors": {k: v.lstrip("#").upper() for k, v in roles.items()},
          "fonts": {"major": spec["fonts"]["display"]["family"], "minor": spec["fonts"]["body"]["family"]},
          "font_sources": {s: f.get("source", "unknown") for s, f in spec["fonts"].items()}}
    (out / "pptx-theme.json").write_text(json.dumps(pp, indent=2), encoding="utf-8")

    md = [f"# {spec['name']}", "", spec["description"], "", "## Color Palette", ""]
    md += [f"- **{k.replace('_', ' ').title()}**: `{v}`" for k, v in roles.items()]
    md += ["", "## Typography", ""]
    md += [f"- **{s.title()}**: {f['family']} (fallback: {f['fallback']}; source: {f.get('source', 'unknown')})" for s, f in spec["fonts"].items()]
    md += ["", "## Contrast", ""] + [f"- {k.replace('_', ' ')}: {v}:1" for k, v in report.items()]
    if spec.get("motion"):
        md += ["", "## Motion", "", spec["motion"]]
    if spec.get("best_for"):
        md += ["", "## Best Used For", "", spec["best_for"]]
    (out / "theme.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def load_presets() -> list[dict]:
    p = Path(__file__).resolve().parent.parent / "themes" / "themes.json"
    return json.loads(p.read_text(encoding="utf-8"))["themes"] if p.exists() else []


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", nargs="?", help="theme spec JSON")
    ap.add_argument("--out", help="directory to write tokens into")
    ap.add_argument("--check", action="store_true", help="validate only")
    ap.add_argument("--example", action="store_true", help="print a starter spec and exit")
    args = ap.parse_args(argv)
    if args.example:
        print(json.dumps(EXAMPLE, indent=2))
        return 0
    if not args.spec:
        ap.error("a spec file is required (or use --example)")
    try:
        spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"error: cannot read spec: {exc}", file=sys.stderr)
        return 2
    errors, warns = validate(spec, load_presets())
    for e in errors:
        print(f"ERROR {e}")
    for w in warns:
        print(f"WARN  {w}")
    if errors:
        return 1
    if not args.check:
        if not args.out:
            ap.error("--out is required unless --check is given")
        write_outputs(spec, Path(args.out), load_presets())
        print(f"wrote theme.json, tokens.css, pptx-theme.json, theme.md to {args.out}")
    print("ok" if not warns else f"ok with {len(warns)} warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
