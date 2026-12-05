#!/usr/bin/env python3
"""Find the measurable "generated page" tells in a built HTML or CSS file.

A script cannot judge taste. It can count defaults: the font everyone reaches for, the
purple gradient, one border-radius on everything, the tracked all-caps eyebrow above every
heading, stock marketing copy. It also enforces the accessibility floor, which is not a
matter of taste.

    python slop_lint.py index.html [styles.css ...]
    python slop_lint.py index.html --allow C02,T02      # tells the brief genuinely asks for
    python slop_lint.py index.html --json
    python slop_lint.py index.html --strict             # any remaining tell fails the run

Tells are advisory: each one is legitimate for some brief and a default for most. For every
tell, either change it or be able to say in one line why this brief wants it, then pass the
code to --allow. Exit code is 1 when an accessibility error remains (or, with --strict, any
tell), otherwise 0. Standard library only.
"""
from __future__ import annotations

import argparse
import colorsys
import json
import re
import sys
from collections import Counter
from dataclasses import asdict, dataclass
from html.parser import HTMLParser
from pathlib import Path

SANS_DEFAULTS = {"inter", "roboto", "arial", "helvetica", "helvetica neue", "open sans", "poppins",
                 "montserrat", "lato", "dm sans", "space grotesk", "plus jakarta sans", "manrope"}
SERIF_DEFAULTS = {"playfair display", "fraunces", "instrument serif", "cormorant garamond",
                  "dm serif display", "newsreader"}
SYSTEM_DEFAULTS = {"system-ui", "-apple-system", "blinkmacsystemfont", "segoe ui", "ui-sans-serif",
                   "sans-serif", "serif", "georgia", "times new roman", "ui-serif"}
STOCK_COPY = [
    "seamless", "elevate", "unleash", "revolutionize", "game-changer", "game changer", "cutting-edge",
    "next-generation", "next-gen", "world-class", "empower", "supercharge", "reimagine", "effortless",
    "robust", "leverage", "delve", "tapestry", "unlock the power", "to the next level", "all-in-one",
    "in today's fast-paced", "10x", "transform your",
]
PLACEHOLDERS = ["lorem ipsum", "your company", "john doe", "jane doe", "acme", "your name here", "todo", "xxxx"]
TINTED_BLACKS = {"#0b0b0b", "#0a0a0a", "#0d0d0d", "#111", "#111111", "#121212"}
ICON_EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")
INLINE = {"em", "i", "b", "strong", "span", "mark"}
HEADINGS = {"h1", "h2", "h3"}


@dataclass
class Finding:
    code: str
    severity: str  # error | warn | tell
    message: str
    evidence: str = ""


# ----------------------------------------------------------------------------- colour helpers
def parse_colors(text: str) -> list[tuple[int, int, int]]:
    out = []
    for m in re.finditer(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", text):
        h = m.group(1)
        h = "".join(c * 2 for c in h) if len(h) == 3 else h
        out.append((int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)))
    for m in re.finditer(r"rgba?\(\s*(\d{1,3})[\s,]+(\d{1,3})[\s,]+(\d{1,3})", text):
        out.append(tuple(min(255, int(g)) for g in m.groups()))
    for m in re.finditer(r"hsla?\(\s*([\d.]+)(?:deg)?[\s,]+([\d.]+)%[\s,]+([\d.]+)%", text):
        h, s, l = float(m.group(1)) / 360, float(m.group(2)) / 100, float(m.group(3)) / 100
        out.append(tuple(round(c * 255) for c in colorsys.hls_to_rgb(h % 1, l, s)))
    return out


def hls(rgb):
    h, l, s = colorsys.rgb_to_hls(*(c / 255 for c in rgb))
    return h * 360, l, s


def lum(rgb) -> float:
    def ch(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b) -> float:
    hi, lo = max(lum(a), lum(b)), min(lum(a), lum(b))
    return (hi + 0.05) / (lo + 0.05)


def is_purple(rgb) -> bool:
    h, l, s = hls(rgb)
    return 245 <= h <= 300 and s >= 0.35 and 0.25 <= l <= 0.8


def is_cream(rgb) -> bool:
    r, g, b = rgb
    return 238 <= r <= 252 and 232 <= g <= 248 and 215 <= b <= 240 and r >= g >= b and r - b >= 8


def is_terracotta(rgb) -> bool:
    h, l, s = hls(rgb)
    return 8 <= h <= 24 and s >= 0.4 and 0.38 <= l <= 0.65


def is_near_black(rgb) -> bool:
    return max(rgb) <= 34


def is_acid(rgb) -> bool:
    h, l, s = hls(rgb)
    return s >= 0.75 and l >= 0.45 and (65 <= h <= 155 or h <= 18 or h >= 350)


# ----------------------------------------------------------------------------- css helpers
def strip_comments(css: str) -> str:
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def rules(css: str):
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css):
        yield m.group(1).strip(), m.group(2)


def decls(body: str) -> dict[str, str]:
    out = {}
    for part in body.split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            out[k.strip().lower()] = v.strip()
    return out


def first_family(value: str) -> str:
    first = value.split(",")[0].strip().strip("\"'").lower()
    return first


# ----------------------------------------------------------------------------- html parsing
class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = False
        self.viewport = False
        self.title = False
        self.css_blocks: list[str] = []
        self.inline_styles: list[str] = []
        self.text: list[str] = []
        self.classes: Counter = Counter()
        self.imgs_without_alt = 0
        self.font_links: list[str] = []
        self.headings: list[tuple[str, list[str]]] = []  # (full text, inline-accent texts)
        self.labels: list[str] = []  # text of headings/buttons/links/list items
        self.short_text: list[str] = []  # every short text node (emoji-as-icon check)
        self.scripts: list[str] = []
        self._stack: list[str] = []
        self._in_style = self._in_script = False
        self._buf: list[str] = []
        self._heading_depth = 0
        self._heading_text: list[str] = []
        self._accent: list[str] = []
        self._inline_buf: list[str] = []
        self._inline_open = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self._stack.append(tag)
        if tag == "html" and a.get("lang"):
            self.lang = True
        if tag == "meta" and (a.get("name") or "").lower() == "viewport":
            self.viewport = True
        if tag == "title":
            self.title = True
        if tag == "img" and a.get("alt") is None:
            self.imgs_without_alt += 1
        if tag == "link" and "fonts.googleapis.com" in (a.get("href") or ""):
            self.font_links.append(a["href"])
        if tag == "style":
            self._in_style, self._buf = True, []
        if tag == "script":
            self._in_script, self._buf = True, []
        if a.get("style"):
            self.inline_styles.append(a["style"])
        for c in (a.get("class") or "").split():
            self.classes[c.lower()] += 1
        if tag in HEADINGS:
            self._heading_depth += 1
            self._heading_text, self._accent = [], []
        if self._heading_depth and tag in INLINE:
            self._inline_open += 1
            self._inline_buf = []

    def handle_endtag(self, tag):
        if self._stack and self._stack[-1] == tag:
            self._stack.pop()
        if tag == "style" and self._in_style:
            self.css_blocks.append("".join(self._buf))
            self._in_style = False
        if tag == "script" and self._in_script:
            self.scripts.append("".join(self._buf))
            self._in_script = False
        if self._heading_depth and tag in INLINE and self._inline_open:
            self._inline_open -= 1
            txt = " ".join("".join(self._inline_buf).split())
            if txt:
                self._accent.append(txt)
        if tag in HEADINGS and self._heading_depth:
            self._heading_depth -= 1
            full = " ".join("".join(self._heading_text).split())
            self.headings.append((full, list(self._accent)))
            self.labels.append(full)

    def handle_data(self, data):
        if self._in_style or self._in_script:
            self._buf.append(data)
            return
        if data.strip():
            self.text.append(data)
            if len(data.strip()) < 60:
                self.short_text.append(data.strip())
            tag = self._stack[-1] if self._stack else ""
            if tag in {"button", "a", "li"}:
                self.labels.append(data.strip())
        if self._heading_depth:
            self._heading_text.append(data)
            if self._inline_open:
                self._inline_buf.append(data)


# ----------------------------------------------------------------------------- the checks
def lint(sources: list[tuple[str, str]], allow: set[str]) -> list[Finding]:
    css_parts: list[str] = []
    page = Page()
    html_seen = False
    for name, text in sources:
        if name.lower().endswith((".html", ".htm")):
            html_seen = True
            page.feed(text)
            css_parts.extend(page.css_blocks)
            css_parts.extend(f"x{{{s}}}" for s in page.inline_styles)
        else:
            css_parts.append(text)
    css = strip_comments("\n".join(css_parts))
    all_rules = list(rules(css))
    prose = " ".join(page.text)
    words = max(len(prose.split()), 1)
    low = prose.lower()
    f: list[Finding] = []

    def add(code, sev, msg, ev=""):
        if code not in allow:
            f.append(Finding(code, sev, msg, ev[:160]))

    # --- typography
    fams = Counter()
    for sel, body in all_rules:
        for k, v in decls(body).items():
            if k == "font-family" or (k.startswith("--") and "font" in k and "," in v):
                fams[first_family(v)] += 1
    for url in page.font_links:
        for m in re.finditer(r"family=([A-Za-z+]+)", url):
            fams[m.group(1).replace("+", " ").lower()] += 1
    flagged = sorted(n for n in fams if n in SANS_DEFAULTS | SERIF_DEFAULTS | SYSTEM_DEFAULTS)
    if flagged and set(fams) <= (SANS_DEFAULTS | SERIF_DEFAULTS | SYSTEM_DEFAULTS):
        add("T01", "tell", "every typeface is a common default: " + ", ".join(flagged) +
            ". Pick faces for this subject and say why.")
    elif flagged:
        add("T01", "tell", "primary typeface is a common default: " + ", ".join(flagged))
    caps = 0
    for sel, body in all_rules:
        d = decls(body)
        ls = d.get("letter-spacing", "")
        m = re.match(r"([\d.]+)(em|px|rem)", ls)
        tracked = bool(m) and ((m.group(2) == "px" and float(m.group(1)) >= 1) or (m.group(2) != "px" and float(m.group(1)) >= 0.06))
        if d.get("text-transform") == "uppercase" and tracked:
            caps += 1
    eyebrows = sum(n for c, n in page.classes.items() if re.search(r"eyebrow|kicker|overline|pretitle|pre-title", c))
    if caps >= 3 or eyebrows >= 3:
        add("T02", "tell", f"tracked ALL-CAPS labels used as a pattern ({caps} rules, {eyebrows} eyebrow classes)")
    accent = [(h, a) for h, a in page.headings if a and len(h.split()) >= 3 and any(len(x.split()) <= 2 for x in a)]
    if accent:
        add("T03", "tell", "a single word or phrase in a headline is styled differently", accent[0][0])
    nums = Counter(re.findall(r"(?<![\w.])0([1-4])(?![\w.])", prose))
    if len(nums) >= 3:
        add("T04", "tell", "01/02/03 markers: confirm the content really is a sequence", ", ".join(sorted(nums)))

    # --- colour
    gradients = re.findall(r"(?:linear|radial|conic)-gradient\([^;{}]*", css)
    purple_g = [g for g in gradients if any(is_purple(c) for c in parse_colors(g)) or re.search(r"purple|violet|indigo|fuchsia", g, re.I)]
    if purple_g:
        add("C01", "tell", "purple/indigo gradient", purple_g[0])
    colors = parse_colors(css)
    bg_vals = []
    for sel, body in all_rules:
        for k, v in decls(body).items():
            if k in {"background", "background-color"} or (k.startswith("--") and re.search(r"bg|background|surface|paper|canvas", k)):
                bg_vals.extend(parse_colors(v))
    if any(is_cream(c) for c in bg_vals) and any(is_terracotta(c) for c in colors):
        add("C02", "tell", "warm cream background with a terracotta accent")
    if any(is_near_black(c) for c in bg_vals) and any(is_acid(c) for c in colors):
        add("C03", "tell", "near-black background with a single acid-green or vermilion accent")
    tinted = sorted({t for t in TINTED_BLACKS if re.search(re.escape(t) + r"\b", css, re.I)})
    if tinted:
        add("C04", "tell", "tinted near-black standing in for black: " + ", ".join(tinted))
    shadows = Counter(" ".join(d.get("box-shadow", "").split()) for _, b in all_rules for d in [decls(b)] if d.get("box-shadow") and d.get("box-shadow") != "none")
    if shadows and shadows.most_common(1)[0][1] >= 4:
        add("C05", "tell", f"the same box-shadow repeated {shadows.most_common(1)[0][1]} times", shadows.most_common(1)[0][0])
    radii = [d["border-radius"] for _, b in all_rules for d in [decls(b)] if "border-radius" in d and d["border-radius"] not in {"0", "0px", "50%", "9999px", "999px", "100%"}]
    if len(radii) >= 6 and len(set(radii)) == 1:
        add("C06", "tell", f"one border-radius ({radii[0]}) on {len(radii)} elements: radius should follow hierarchy")

    # --- layout and motion
    cards = sum(n for c, n in page.classes.items() if "card" in c)
    stats = sum(n for c, n in page.classes.items() if re.search(r"(^|-)(stat|stats|metric|kpi)(-|$)", c))
    if cards >= 6:
        add("L01", "tell", f"content chopped into {cards} 'card' elements")
    if stats >= 3:
        add("L02", "tell", "a row of big-number stats: the default hero proof")
    reveal = sum(n for c, n in page.classes.items() if re.search(r"fade-?(in|up)|reveal|animate-on-scroll|aos", c))
    scripts = " ".join(page.scripts)
    if reveal >= 3 or ("IntersectionObserver" in scripts and re.search(r"translate[YX]?\(", css + scripts)):
        add("L03", "tell", "fade-and-slide-up reveal on scroll across sections")
    lifts = sum(1 for s, b in all_rules if ":hover" in s and re.search(r"translateY\(\s*-", b))
    if lifts >= 3 or re.search(r"transition:\s*all", css):
        add("L04", "tell", "hover-lift on every card (or `transition: all`)")
    dots = prose.count(" · ")
    arrows = sum(1 for lab in page.labels if lab.rstrip().endswith(("→", "->")))
    if dots >= 3 or arrows >= 3:
        add("L05", "tell", f"template chrome: {dots} middle-dot meta strings, {arrows} labels ending in an arrow")
    emoji = [lab for lab in page.short_text if ICON_EMOJI.search(lab)]
    if len(emoji) >= 3:
        add("L06", "tell", "emoji used as icons in headings, buttons or list items", emoji[0])

    # --- copy
    stock = sorted({w for w in STOCK_COPY if w in low})
    if stock:
        add("W01", "tell", "stock marketing vocabulary: " + ", ".join(stock))
    ph = sorted({w for w in PLACEHOLDERS if re.search(r"\b" + re.escape(w) + r"\b", low)})
    if ph:
        add("W02", "tell", "placeholder copy left in: " + ", ".join(ph))
    dashes = prose.count("\u2014")
    if dashes >= 5 and dashes / words * 100 > 1.0:
        add("W03", "tell", f"{dashes} em dashes in {words} words")

    # --- accessibility floor (errors, not taste)
    if html_seen:
        if not page.viewport:
            add("A01", "error", 'missing <meta name="viewport" content="width=device-width, initial-scale=1">')
        if not page.lang:
            add("A02", "error", "<html> has no lang attribute")
        if page.imgs_without_alt:
            add("A05", "error", f"{page.imgs_without_alt} <img> without an alt attribute")
    kills_outline = any(re.search(r"outline\s*:\s*(none|0)\b", b) for _, b in all_rules)
    has_focus_style = any(":focus-visible" in s or ":focus" in s for s, _ in all_rules)
    if kills_outline and not has_focus_style:
        add("A03", "error", "outline removed with no :focus-visible replacement: keyboard users lose their place")
    moving = bool(re.search(r"@keyframes|transition\s*:|animation\s*:", css))
    if moving and "prefers-reduced-motion" not in css:
        add("A04", "error", "motion present but no prefers-reduced-motion handling")
    for sel, body in all_rules:
        d = decls(body)
        fg = parse_colors(d.get("color", ""))
        bgc = parse_colors(d.get("background-color", d.get("background", "")))
        if len(fg) == 1 and len(bgc) == 1 and "gradient" not in d.get("background", ""):
            r = contrast(fg[0], bgc[0])
            if r < 3.0:
                add("A06", "error", f"contrast {r:.2f}:1 in `{sel[:40]}` (needs 4.5:1 for body text, 3:1 for large text)")
            elif r < 4.5:
                add("A06", "warn", f"contrast {r:.2f}:1 in `{sel[:40]}`: passes only for large text and UI parts")
    return f


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", help=".html and/or .css files (HTML <style> blocks are read too)")
    ap.add_argument("--allow", default="", help="comma-separated codes the brief genuinely asks for")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true", help="fail on any remaining tell")
    args = ap.parse_args(argv)
    sources = []
    for name in args.files:
        p = Path(name)
        if not p.is_file():
            print(f"error: {name} not found", file=sys.stderr)
            return 2
        sources.append((name, p.read_text(encoding="utf-8", errors="replace")))
    allow = {c.strip().upper() for c in args.allow.split(",") if c.strip()}
    findings = lint(sources, allow)
    tells = [x for x in findings if x.severity == "tell"]
    errors = [x for x in findings if x.severity == "error"]
    if args.json:
        print(json.dumps({"tells": len(tells), "errors": len(errors), "findings": [asdict(x) for x in findings]}, indent=2))
    else:
        for x in findings:
            ev = f"  [{x.evidence}]" if x.evidence else ""
            print(f"{x.severity.upper():5} {x.code} {x.message}{ev}")
        print(f"\n{len(tells)} tell(s), {len(errors)} accessibility error(s)"
              + ("" if findings else " - nothing measurable found; now judge it by eye."))
    return 1 if errors or (args.strict and tells) else 0


if __name__ == "__main__":
    sys.exit(main())
