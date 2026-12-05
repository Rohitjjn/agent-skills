#!/usr/bin/env python3
"""Flag the measurable tells that make internal writing read as machine-written.

    python prose_lint.py draft.md [more.md ...]
    cat draft.md | python prose_lint.py -
    python prose_lint.py draft.md --max-emoji 1     # the 3P format allows one emoji
    python prose_lint.py draft.md --json --strict

It looks for stock phrases, filler openers, "not X but Y" framing, em-dash overuse, comma-triplets, bold
lead-in bullets on every line, exclamation marks, emoji, long sentences and repeated sentence openers.
These are signals to look at, not verdicts: each has legitimate uses. Exit code is 0 unless --strict is given
and something is flagged. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass

STOCK = [
    "delve", "leverage", "seamless", "robust", "cutting-edge", "game-changer", "game changer", "unlock the",
    "elevate", "tapestry", "ever-evolving", "in today's fast-paced", "it's important to note", "it is important to note",
    "it's worth noting", "it is worth noting", "at the end of the day", "circle back", "moving forward", "synergy",
    "passionate about", "excited to announce", "thrilled to", "dive deep", "deep dive", "navigate the complexities",
    "in the realm of", "a testament to", "don't hesitate to reach out", "please feel free to", "pleased to inform",
    "going forward", "touch base", "low-hanging fruit", "move the needle", "best-in-class", "world-class", "revolutionize",
]
OPENERS = [r"i hope this (?:email|message|note) finds you", r"just wanted to", r"as you may know", r"i wanted to reach out",
           r"in today's", r"hope you'?re doing well", r"i'?m writing to"]
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")
NOT_BUT = [re.compile(r"\bnot (?:just|only|merely|simply) [^.!?]{2,70}?,? but (?:also )?", re.I),
           re.compile(r"\b(?:it'?s|this is|that'?s|it is) not (?:about )?[^.!?]{2,50}?[,;\u2014\u2013-]+\s*(?:it'?s|but|rather|it is)\b", re.I)]
TRIPLET = re.compile(r"(?:\b[A-Za-z-]{3,}, ){2}(?:and|or) [A-Za-z-]{3,}\b")
BOLD_LEAD = re.compile(r"^\s*[-*] \*\*[^*]+\*\*\s*[:\u2014-]", re.M)


@dataclass
class Finding:
    code: str
    message: str
    evidence: str = ""


def sentences(text: str) -> list[str]:
    clean = re.sub(r"```.*?```", " ", text, flags=re.S)
    clean = "\n".join(line for line in clean.splitlines() if not line.lstrip().startswith("|"))  # table rows are not sentences
    clean = re.sub(r"[#>*_`]", "", clean)
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n{2,}|\n[-*] ", clean) if len(s.split()) >= 3]


def lint(text: str, max_emoji: int = 0) -> list[Finding]:
    f: list[Finding] = []
    low = text.lower()
    words = max(len(re.findall(r"\b[\w'-]+\b", text)), 1)
    hits = sorted({w for w in STOCK if re.search(r"(?<![\w-])" + re.escape(w), low)})
    if hits:
        f.append(Finding("P01", "stock phrases: " + ", ".join(hits)))
    first = " ".join(text.strip().split()[:25]).lower()
    for o in OPENERS:
        if re.search(o, first):
            f.append(Finding("P02", "filler opener: lead with the point", first[:60]))
            break
    nb = [m.group(0) for p in NOT_BUT for m in p.finditer(text)]
    if nb:
        f.append(Finding("P03", f"'not X but Y' framing used {len(nb)} time(s): say what the thing is", nb[0][:70]))
    dashes = text.count("\u2014")
    if dashes >= 3 and dashes / words * 100 > 1.0:
        f.append(Finding("P04", f"{dashes} em dashes in {words} words: most can be a period or a comma"))
    triplets = len(TRIPLET.findall(text))
    if triplets >= 2 and triplets / words * 100 > 0.8:
        f.append(Finding("P05", f"{triplets} three-item lists: lists of three are a reflex; keep the items that carry information"))
    bold = len(BOLD_LEAD.findall(text))
    if bold >= 4:
        f.append(Finding("P06", f"{bold} bullets open with a bold label: use it only where readers scan by label"))
    bangs = text.count("!")
    if bangs >= 2 and bangs / words * 100 > 0.7:
        f.append(Finding("P07", f"{bangs} exclamation marks"))
    emoji = len(EMOJI.findall(text))
    if emoji > max_emoji:
        f.append(Finding("P08", f"{emoji} emoji (allowed: {max_emoji})"))
    sents = sentences(text)
    if sents:
        lengths = [len(s.split()) for s in sents]
        avg = sum(lengths) / len(lengths)
        if avg > 26:
            f.append(Finding("P09", f"average sentence is {avg:.0f} words"))
        longest = max(lengths)
        if longest > 60:
            f.append(Finding("P09", f"one sentence runs {longest} words", sents[lengths.index(longest)][:70]))
        starts = [s.split()[0].lower() for s in sents]
        for i in range(len(starts) - 2):
            if starts[i] == starts[i + 1] == starts[i + 2] and starts[i] not in {"-", "*"}:
                f.append(Finding("P10", f"three sentences in a row start with '{starts[i]}'"))
                break
    return f


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", help="text or markdown files, or - for stdin")
    ap.add_argument("--max-emoji", type=int, default=0)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args(argv)
    report = {}
    for name in args.files:
        text = sys.stdin.read() if name == "-" else open(name, encoding="utf-8").read()
        report[name] = lint(text, args.max_emoji)
    total = sum(len(v) for v in report.values())
    if args.json:
        print(json.dumps({k: [asdict(x) for x in v] for k, v in report.items()}, indent=2))
    else:
        for name, items in report.items():
            for x in items:
                ev = f"  [{x.evidence}]" if x.evidence else ""
                print(f"{name}: {x.code} {x.message}{ev}")
        print(f"{total} flag(s)" + ("" if total else ": nothing measurable; read it aloud once anyway"))
    return 1 if args.strict and total else 0


if __name__ == "__main__":
    sys.exit(main())
