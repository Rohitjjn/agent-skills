#!/usr/bin/env python3
"""Read a user's reply to numbered discovery questions into structured answers.

    python scripts/parse_replies.py --count 5 "1B, 2C, 3 Recommended, 4 Not sure"
    python scripts/parse_replies.py --questions questions.json --reply-file reply.txt
    python scripts/parse_replies.py --count 4 "recommend everything"
    echo "1: B  2: A and C  3 tum decide karo" | python scripts/parse_replies.py --count 3 -

Understands compact tokens (1B, 2 C, Q3: E, 2AC, 2 A and C), per-question phrases (recommended, not sure, you decide,
surprise me, something else) and whole-reply intents (recommend everything, you decide everything, surprise me, no questions,
options first, don't build yet, keep the current design) in English, Hinglish and a little Devanagari.

--questions FILE holds {"questions": [{"id": 1, "options": ["A","B","C"], "type": "single" or "multi", "recommended": "C"}]};
--count N means N single-choice questions with any letter allowed. Prints JSON: per-question status (answered, recommended,
not_sure, delegated, surprise, custom, conflict, unanswered), the whole-reply intents, warnings, and any text the script
could not interpret. It is a lexicon, not language understanding: whatever it cannot read stays in leftover_text and in
answer notes, and the agent must interpret that text itself. Exit codes: 0 parsed, 2 unusable input.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

PER_QUESTION = {
    "not_sure": [
        "not sure", "unsure", "i'm not sure", "im not sure", "i am not sure", "don't know", "dont know", "do not know", "i don't know",
        "i dont know", "idk", "no idea", "not certain", "can't decide", "cant decide", "confused", "pata nahi", "pata nhi", "pata nai",
        "mujhe pata nahi", "malum nahi", "maalum nahi", "samajh nahi aaya", "samajh nahi aa raha", "पता नहीं", "मुझे पता नहीं", "समझ नहीं आया",
    ],
    "recommended": [
        "recommended", "recommend", "your recommendation", "you recommend", "best option", "suggested", "go with recommended",
        "recommended rakho", "recommend karo", "tum recommend karo", "aap recommend karo", "jo best ho", "jo sabse accha ho", "jo sabse acha ho", "jo behtar ho",
    ],
    "delegated": [
        "you decide", "you choose", "your call", "up to you", "whatever you think", "whatever works best", "whatever", "doesn't matter",
        "does not matter", "dont care", "don't care", "any is fine", "anything", "any", "tum decide karo", "aap decide karo", "tum hi decide karo",
        "jo tumhe sahi lage", "jo theek lage", "jo sahi lage", "tumhari marzi", "kuch bhi", "koi bhi", "तुम तय करो", "कुछ भी", "कोई भी",
    ],
    "surprise": ["surprise me", "surprise", "kuch naya", "kuch alag", "surprise karo", "सरप्राइज"],
    "custom": ["something else", "other", "others", "kuch aur", "koi aur", "कुछ और"],
}

WHOLE_REPLY = {
    "recommend_all": [
        "recommend everything", "recommend all", "recommend the rest", "recommend for everything", "all recommended", "everything recommended",
        "go with recommended", "go with all recommended", "go with your recommendations", "go with your recommendation", "use the recommended",
        "use recommended", "take your recommendations", "recommended for all", "recommended for everything", "sab recommended rakho", "sab recommended", "sab kuch recommended",
        "sab recommend karo", "baaki sab recommended", "baaki recommended", "baki recommended", "सब रिकमेंडेड",
    ],
    "delegate_all": [
        "you decide everything", "you decide all", "you decide", "use your judgment", "use your judgement", "your call", "choose everything for me",
        "choose all for me", "decide everything for me", "decide everything", "decide for me", "whatever you think is best", "whatever you think",
        "whatever works best", "do whatever works", "i trust you", "full creative control", "up to you", "tum decide karo", "tum hi decide karo",
        "aap decide karo", "sab tum decide karo", "tum decide kar lo", "jo tumhe sahi lage", "jo theek lage", "jo tumhe theek lage", "tumhari marzi",
        "sab tum par chhod", "sab tum pe", "तुम तय करो", "आप तय करो",
    ],
    "surprise_me": ["surprise me", "surprise us", "kuch naya karo", "kuch alag karo", "surprise karo", "mujhe surprise karo", "सरप्राइज मी", "सरप्राइज़ मी"],
    "no_questions": [
        "do not ask questions", "do not ask me questions", "don't ask questions", "dont ask questions", "don't ask me questions", "no questions",
        "no more questions", "no further questions", "without questions", "stop asking questions", "don't ask anything", "do not ask anything", "no need to ask",
        "don't ask any more questions", "do not ask any more questions", "don't ask more questions", "don't ask me any questions", "do not ask me any questions",
        "don't ask any questions", "do not ask any questions",
        "sawal mat pucho", "sawaal mat pucho", "sawal mat poocho", "sawaal mat poochho", "questions mat pucho", "kuch mat pucho", "mat pucho",
    ],
    "options_only": [
        "give me options first", "show me options first", "options first", "options only", "only options", "i only want suggestions", "only suggestions",
        "just suggestions", "suggestions only", "i just want ideas", "give me directions first", "pehle options dikhao", "pehle options", "options dikhao",
        "sirf suggestions", "sirf options", "सिर्फ सुझाव",
    ],
    "dont_build_yet": [
        "don't build yet", "dont build yet", "do not build yet", "don't build anything yet", "do not build anything yet", "hold off on building",
        "no code yet", "don't start building", "do not start building", "abhi build mat karo", "abhi mat banao", "abhi banana mat", "abhi code mat likho",
        "abhi build nahi karna", "अभी मत बनाओ", "अभी बिल्ड मत करो",
    ],
    "preserve_current": [
        "keep the current design", "keep my design", "keep the existing design", "keep current design", "preserve my brand", "preserve the brand",
        "preserve my design", "preserve the current design", "preserve the existing brand", "keep my brand", "keep the brand", "don't change the design",
        "do not change the design", "mera design same rakho", "design same rakho", "brand same rakho", "purana design rakho", "current design rakho", "mera brand rakho",
    ],
}

CONNECTORS = r"(?:but|and|with|though|except|plus|also|however|lekin|par|magar|aur|bas)"
CAND_RE = re.compile(r"(?<![\w.#/-])(?:q(?:uestion)?\.?\s*#?\s*)?(\d{1,2})(?!\d)(?!\.\d)", re.I)
SEP_RE = re.compile(r"(\s*[:.)\-=]+\s*)|(\s+)|()")
LETTER_NOTE_RE = re.compile(rf"^([A-Z])(?:\s*[,.:;)\-–—]\s*|\s+(?={CONNECTORS}\b))(.*)$", re.S)
LOWER_NOTE_RE = re.compile(r"^([a-z])\s*[,.:;)]\s*(\S.*)$", re.S)
FILLER = {
    "also", "please", "pls", "plz", "kindly", "and", "then", "ok", "okay", "thanks", "thank", "you", "the", "rest", "sure", "hi", "hello", "hey",
    "yes", "yeah", "so", "just", "rakho", "bas", "karo", "kar", "do", "haan", "ji", "baaki", "sab", "all", "for", "me", "now",
}


def normalise(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    return text.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')


def lower(text: str) -> str:
    """Lowercase without changing the length, so offsets match the original."""
    return "".join(c.lower() if len(c.lower()) == 1 else c for c in text)


def leading_phrase(text_low: str) -> tuple[str, str] | None:
    """Longest per-question phrase that starts the text, as (kind, phrase)."""
    best: tuple[str, str] | None = None
    for kind, phrases in PER_QUESTION.items():
        for phrase in phrases:
            if text_low.startswith(phrase) and (len(text_low) == len(phrase) or not text_low[len(phrase)].isalnum()):
                if best is None or len(phrase) > len(best[1]):
                    best = (kind, phrase)
    return best


def parse_letters(segment: str) -> list[str] | None:
    """A pure list of option letters ('B', 'A and C', 'AC', 'a, c'), else None."""
    text = segment.strip().strip(".;")
    if not text:
        return None
    letters: list[str] = []
    for token in (t for t in re.split(r"\s*(?:,|/|&|\+|;|\band\b|\baur\b|\bor\b|\bya\b)\s*|\s+", text, flags=re.I) if t):
        token = token.strip(".)(:-")
        if len(token) == 1 and token.isalpha():
            letters.append(token.upper())
        elif 1 < len(token) <= 6 and token.isalpha() and token.isupper():
            letters.extend(token)
        else:
            return None
    return letters or None


def split_letter_note(text: str) -> tuple[list[str], str | None] | None:
    """An option letter followed by a remark: 'C but calmer', 'A, with warmer colours', 'b. thanks'."""
    m = LETTER_NOTE_RE.match(text)
    if m:
        return [m.group(1)], m.group(2).strip() or None
    m = LOWER_NOTE_RE.match(text)
    if m:
        return [m.group(1).upper()], m.group(2).strip() or None
    return None


def strip_filler(text: str | None) -> str | None:
    """Drop a remark that holds only pleasantries and filler words."""
    if not text:
        return None
    words = re.findall(r"[^\W\d_]+", lower(text))
    return text if any(w not in FILLER for w in words) else None


def plausible_answer(body: str) -> bool:
    text = body.strip(" \t\r\n,;")
    if not text:
        return True
    return bool(leading_phrase(lower(text))) or parse_letters(text) is not None or split_letter_note(text) is not None


def find_markers(norm: str, count: int | None) -> list[tuple[int, int, int]]:
    """Accepted question markers as (question number, marker start, body start)."""
    limit = count or 30
    candidates = [m for m in CAND_RE.finditer(norm) if 1 <= int(m.group(1)) <= limit]
    accepted: list[tuple[int, int, int]] = []
    taken: set[int] = set()
    for i, m in enumerate(candidates):
        number = int(m.group(1))
        if number in taken:
            continue
        sep = SEP_RE.match(norm, m.end())
        body_start = sep.end()
        explicit = bool(sep.group(1))
        stop = candidates[i + 1].start() if i + 1 < len(candidates) else len(norm)
        if explicit or plausible_answer(norm[body_start:stop]):
            accepted.append((number, m.start(), body_start))
            taken.add(number)
    return accepted


def parse_segment(text: str, meta: dict) -> tuple[dict, list[tuple[int, int]]]:
    """Parse one question's reply text. Returns the answer and the character spans of recognised phrases."""
    body = text.strip(" \t\r\n,;")
    low = lower(body)
    answer: dict = {"status": "unanswered", "options": [], "text": None, "note": None}
    spans: list[tuple[int, int]] = []
    options = meta.get("options")
    phrase = leading_phrase(low)
    if phrase:
        kind, word = phrase
        rest = body[len(word):].strip(" \t\r\n,;:.-")
        spans.append((0, len(word)))
        if kind == "custom":
            answer.update(status="custom", text=rest or None)
        else:
            answer.update(status=kind, note=rest or None)
            if kind == "recommended" and meta.get("recommended"):
                answer["options"] = [meta["recommended"]]
        return answer, spans
    letters = parse_letters(body)
    note = None
    if letters is None:
        split = split_letter_note(body)
        if split:
            letters, note = split
    if letters is None:
        answer.update(status="custom", text=body or None)
        if not body:
            answer["status"] = "unanswered"
        return answer, spans
    letters = list(dict.fromkeys(letters))
    invalid = [x for x in letters if options and x not in options]
    if invalid:
        answer.update(status="conflict", options=letters, note=f"option(s) {', '.join(invalid)} are not offered for this question")
    elif len(letters) > 1 and meta.get("type", "single") == "single":
        answer.update(status="conflict", options=letters, note="more than one option for a single-choice question")
    else:
        answer.update(status="answered", options=letters, note=note)
    return answer, spans


def find_whole_reply(low: str, skip: list[tuple[int, int]]) -> tuple[dict[str, bool], list[tuple[int, int]]]:
    found = {key: False for key in WHOLE_REPLY}
    spans: list[tuple[int, int]] = []
    for key, phrases in WHOLE_REPLY.items():
        for phrase in sorted(phrases, key=len, reverse=True):
            for m in re.finditer(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)", low):
                if any(m.start() < e and s < m.end() for s, e in skip + spans):
                    continue
                found[key] = True
                spans.append((m.start(), m.end()))
    return found, spans


def parse_reply(reply: str, questions: list[dict]) -> dict:
    norm = normalise(reply)
    low = lower(norm)
    count = len(questions) if questions else None
    by_id = {q["id"]: q for q in questions}
    markers = find_markers(norm, count)
    warnings: list[str] = []
    segments: list[tuple[int, int, int, int]] = []
    for idx, (number, start, body_start) in enumerate(markers):
        segments.append((number, start, body_start, markers[idx + 1][1] if idx + 1 < len(markers) else len(norm)))

    consumed: list[tuple[int, int]] = []
    for number, start, body_start, end in segments:
        _, spans = parse_segment(norm[body_start:end], by_id.get(number, {}))
        consumed.extend((body_start + s, body_start + e) for s, e in spans)
        consumed.append((start, body_start))
    flags, global_spans = find_whole_reply(low, consumed)

    blanked = list(norm)
    for s, e in global_spans:
        for i in range(s, e):
            blanked[i] = " "
    blanked_text = "".join(blanked)
    answers: dict[int, dict] = {}
    for number, start, body_start, end in segments:
        answer, _ = parse_segment(blanked_text[body_start:end], by_id.get(number, {}))
        answer["note"] = strip_filler(answer.get("note"))
        answer["text"] = strip_filler(answer.get("text"))
        if answer["status"] == "custom" and answer["text"] is None and not answer.get("note") and not any(
            p for p in PER_QUESTION["custom"] if lower(blanked_text[body_start:end]).strip(" ,;:.-").startswith(p)
        ):
            answer["status"] = "unanswered"
        answer["id"] = number
        answers[number] = answer
    preamble_end = markers[0][1] if markers else len(norm)

    order = [q["id"] for q in questions] if questions else sorted(answers)
    resolved = "surprise" if flags["surprise_me"] else "delegated" if flags["delegate_all"] else "recommended" if flags["recommend_all"] else None
    result = []
    for qid in order:
        answer = answers.get(qid) or {"id": qid, "status": "unanswered", "options": [], "text": None, "note": None}
        if answer["status"] == "unanswered" and resolved:
            answer = {**answer, "status": resolved, "from_whole_reply": True}
            rec = by_id.get(qid, {}).get("recommended")
            if resolved == "recommended" and rec:
                answer["options"] = [rec]
        result.append(answer)
    for qid in answers:
        if questions and qid not in by_id:
            warnings.append(f"question {qid} is not in the question list")

    leftover_text = re.sub(r"\s+", " ", blanked_text[:preamble_end]).strip(" ,;:.-!\n")
    leftover_text = strip_filler(leftover_text if re.search(r"[^\W\d_]", leftover_text) else "") or ""
    needs = bool(leftover_text) or any(a["status"] in {"custom", "conflict"} or a.get("note") for a in result)
    return {
        "answers": result,
        "whole_reply": flags,
        "warnings": warnings,
        "leftover_text": leftover_text,
        "needs_agent_interpretation": needs,
        "summary": {s: sum(1 for a in result if a["status"] == s) for s in sorted({a["status"] for a in result})},
    }


def load_questions(path: str | None, count: int | None) -> list[dict]:
    if path:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        questions = data.get("questions") if isinstance(data, dict) else None
        if not isinstance(questions, list) or not questions:
            raise ValueError("the questions file needs a non-empty 'questions' list")
        for q in questions:
            if not isinstance(q, dict) or not isinstance(q.get("id"), int):
                raise ValueError("every question needs an integer 'id'")
            options = q.get("options")
            if options is not None and not (isinstance(options, list) and options and all(isinstance(o, str) and len(o) == 1 and o.isalpha() for o in options)):
                raise ValueError(f"question {q['id']}: 'options' must be a list of single letters such as [\"A\", \"B\"]")
            if q.get("type", "single") not in ("single", "multi"):
                raise ValueError(f"question {q['id']}: 'type' must be single or multi")
            if options:
                q["options"] = [o.upper() for o in options]
            if q.get("recommended"):
                q["recommended"] = str(q["recommended"]).upper()
                if q.get("options") and q["recommended"] not in q["options"]:
                    raise ValueError(f"question {q['id']}: 'recommended' is not one of its options")
        return questions
    if count:
        if count < 1 or count > 30:
            raise ValueError("--count must be between 1 and 30")
        return [{"id": i, "type": "single"} for i in range(1, count + 1)]
    return []


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--questions", help="JSON file describing the questions that were asked")
    parser.add_argument("--count", type=int, help="number of questions, when there is no questions file")
    parser.add_argument("--reply-file", help="read the reply from this file")
    parser.add_argument("reply", nargs="*", help="the reply text, or - to read it from standard input")
    args = parser.parse_args(argv)
    try:
        questions = load_questions(args.questions, args.count)
        if args.reply_file:
            reply = Path(args.reply_file).read_text(encoding="utf-8")
        elif args.reply == ["-"]:
            reply = sys.stdin.read()
        else:
            reply = " ".join(args.reply)
    except (OSError, ValueError) as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 2
    if not reply.strip():
        print("ERROR the reply is empty", file=sys.stderr)
        return 2
    print(json.dumps(parse_reply(reply, questions), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
