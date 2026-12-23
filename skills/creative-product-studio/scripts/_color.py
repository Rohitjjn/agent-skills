"""Colour maths for the bundled scripts (standard library only).

WCAG 2.x relative luminance and contrast ratio for sRGB hex colours, the
nearest colour that passes a contrast requirement, and a perceptual distance
(CIE76 delta E) for matching a stray colour to the closest design token.

Limits worth knowing: only hex colours are parsed. A foreground with alpha is
blended onto its background; a background with alpha cannot be judged without
knowing what sits behind it, so it is rejected rather than guessed. Text over
images or gradients needs a human or a rendered-pixel check.
"""
from __future__ import annotations

import colorsys
import re

HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")

# Minimum ratios from WCAG 2.x success criteria 1.4.3 (text), 1.4.6 (enhanced text) and 1.4.11 (non-text).
REQUIRED = {
    "AA": {"text": 4.5, "large": 3.0, "ui": 3.0},
    "AAA": {"text": 7.0, "large": 4.5, "ui": 3.0},
}


def is_hex(value: object) -> bool:
    return isinstance(value, str) and bool(HEX_RE.match(value.strip()))


def parse_hex(value: str) -> tuple[int, int, int, float]:
    """Parse #rgb, #rgba, #rrggbb or #rrggbbaa into (r, g, b, alpha)."""
    text = value.strip() if isinstance(value, str) else ""
    if not HEX_RE.match(text):
        raise ValueError(f"not a hex colour: {value!r}")
    digits = text[1:]
    if len(digits) in (3, 4):
        digits = "".join(ch * 2 for ch in digits)
    r, g, b = (int(digits[i:i + 2], 16) for i in (0, 2, 4))
    alpha = int(digits[6:8], 16) / 255 if len(digits) == 8 else 1.0
    return r, g, b, alpha


def to_hex(rgb: tuple[int, int, int]) -> str:
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(round(c)))) for c in rgb)


def normalise(value: str) -> str:
    """Lowercase six-digit hex without alpha, so equal colours compare equal."""
    r, g, b, _ = parse_hex(value)
    return to_hex((r, g, b))


def _linear(channel: int) -> float:
    c = channel / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(rgb: tuple[int, int, int]) -> float:
    r, g, b = rgb
    return 0.2126 * _linear(r) + 0.7152 * _linear(g) + 0.0722 * _linear(b)


def contrast(fg: tuple[int, int, int], bg: tuple[int, int, int]) -> float:
    lighter, darker = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def blend(fg: tuple[int, int, int, float], bg: tuple[int, int, int]) -> tuple[int, int, int]:
    r, g, b, a = fg
    return tuple(int(round(a * f + (1 - a) * c)) for f, c in zip((r, g, b), bg))  # type: ignore[return-value]


def ratio(fg_hex: str, bg_hex: str) -> float:
    """Contrast ratio of two hex colours, blending a translucent foreground onto the background."""
    fr, fg_, fb, fa = parse_hex(fg_hex)
    br, bg_, bb, ba = parse_hex(bg_hex)
    if ba < 1.0:
        raise ValueError("the background has transparency; composite it onto what sits behind it first")
    background = (br, bg_, bb)
    foreground = blend((fr, fg_, fb, fa), background) if fa < 1.0 else (fr, fg_, fb)
    return contrast(foreground, background)


def required(role: str, level: str = "AA") -> float:
    """Minimum ratio for a role: 'text', 'large' (large text) or 'ui' (components and graphics)."""
    try:
        return REQUIRED[level.upper()][role]
    except KeyError:
        raise ValueError(f"unknown role/level: {role!r}/{level!r}") from None


def suggest(fg_hex: str, bg_hex: str, needed: float) -> str | None:
    """Nearest colour to fg (same hue and saturation, lightness moved) that reaches `needed` on bg."""
    fr, fg_, fb, _ = parse_hex(fg_hex)
    br, bg_, bb, _ = parse_hex(bg_hex)
    background = (br, bg_, bb)
    h, l, s = colorsys.rgb_to_hls(fr / 255, fg_ / 255, fb / 255)
    away = 1 if luminance(background) < 0.5 else -1  # try moving away from the background first
    for step in range(0, 201):
        for direction in (away, -away):
            nl = l + direction * step * 0.005
            if not 0.0 <= nl <= 1.0:
                continue
            candidate = to_hex(tuple(round(c * 255) for c in colorsys.hls_to_rgb(h, nl, s)))  # type: ignore[arg-type]
            cr, cg, cb, _ = parse_hex(candidate)
            if contrast((cr, cg, cb), background) >= needed:
                return candidate
    return None


def _lab(rgb: tuple[int, int, int]) -> tuple[float, float, float]:
    r, g, b = (_linear(c) for c in rgb)
    x = (0.4124564 * r + 0.3575761 * g + 0.1804375 * b) / 0.95047
    y = 0.2126729 * r + 0.7151522 * g + 0.0721750 * b
    z = (0.0193339 * r + 0.1191920 * g + 0.9503041 * b) / 1.08883

    def f(t: float) -> float:
        return t ** (1 / 3) if t > 216 / 24389 else (24389 / 27 * t + 16) / 116

    fx, fy, fz = f(x), f(y), f(z)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def delta_e(a_hex: str, b_hex: str) -> float:
    """CIE76 colour difference. About 2 is barely noticeable, above about 10 is clearly different."""
    la, lb = _lab(parse_hex(a_hex)[:3]), _lab(parse_hex(b_hex)[:3])  # type: ignore[arg-type]
    return sum((x - y) ** 2 for x, y in zip(la, lb)) ** 0.5


def nearest(hex_value: str, candidates: dict[str, str]) -> tuple[str, str, float] | None:
    """Closest named candidate colour: (name, hex, delta E), or None when there are no candidates."""
    best = None
    for name, value in candidates.items():
        if not is_hex(value):
            continue
        d = delta_e(hex_value, value)
        if best is None or d < best[2]:
            best = (name, normalise(value), d)
    return best
