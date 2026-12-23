"""Design-token helpers shared by the bundled scripts (standard library only).

The token file layout is modelled on the Design Tokens Community Group
convention: a token is an object with `$value` and usually `$type`; a group is
an object holding tokens or other groups and may set `$type` for everything
inside it; a value written as `{group.token}` is an alias. It is a community
format, not a W3C Recommendation, so check the current specification before
claiming compliance with it.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

ALIAS_RE = re.compile(r"^\{([^{}]+)\}$")
COLOR_FN_RE = re.compile(r"^(?:rgb|rgba|hsl|hsla|hwb|lab|lch|oklab|oklch|color|color-mix)\(.+\)$", re.I)
DIM_RE = re.compile(r"^-?(?:\d+|\d*\.\d+)(?:px|rem|em|%|vw|vh|vmin|vmax|ch|pt|dvh|svh|lvh)?$")
DURATION_RE = re.compile(r"^(?:\d+|\d*\.\d+)(?:ms|s)$")
HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")
WEIGHT_WORDS = {"thin", "extra-light", "light", "normal", "regular", "medium", "semi-bold", "bold", "extra-bold", "black"}


class TokenError(ValueError):
    """An alias that cannot be resolved (missing target or a cycle)."""


@dataclass
class Token:
    path: str
    value: Any
    type: str | None


def normalise_ref(ref: str) -> str:
    """Accept `color.text.default` and `{color.text.default}` alike."""
    text = ref.strip()
    match = ALIAS_RE.match(text)
    return match.group(1).strip() if match else text


def alias_target(value: Any) -> str | None:
    if isinstance(value, str):
        match = ALIAS_RE.match(value.strip())
        if match:
            return match.group(1).strip()
    return None


def flatten(root: Any) -> tuple[dict[str, Token], list[str]]:
    """Walk the token tree. Returns tokens by dotted path, plus structural problems found on the way."""
    tokens: dict[str, Token] = {}
    problems: list[str] = []

    def walk(group: dict, prefix: tuple[str, ...], inherited: str | None) -> None:
        group_type = group.get("$type", inherited)
        for key, node in group.items():
            if str(key).startswith("$"):
                continue
            path = prefix + (str(key),)
            dotted = ".".join(path)
            if "." in str(key) or "{" in str(key) or "}" in str(key):
                problems.append(f"{dotted}: token and group names cannot contain '.', '{{' or '}}'")
                continue
            if not isinstance(node, dict):
                problems.append(f"{dotted}: expected a token or a group, got {type(node).__name__}")
                continue
            if "$value" in node:
                tokens[dotted] = Token(dotted, node["$value"], node.get("$type", group_type))
            else:
                walk(node, path, group_type)

    if isinstance(root, dict):
        walk(root, (), None)
    else:
        problems.append("tokens: expected an object")
    return tokens, problems


def resolve(path: str, tokens: dict[str, Token], overrides: dict[str, Any] | None = None, _seen: tuple[str, ...] = ()) -> Any:
    """Follow aliases from `path` to a literal value. `overrides` (a theme) replace token values by path."""
    if path not in tokens:
        raise TokenError(f"unknown token '{path}'")
    if path in _seen:
        raise TokenError("alias cycle: " + " -> ".join(_seen + (path,)))
    value = (overrides or {}).get(path, tokens[path].value)
    target = alias_target(value)
    if target is None:
        return value
    if target not in tokens:
        raise TokenError(f"'{path}' points at '{target}', which does not exist")
    return resolve(target, tokens, overrides, _seen + (path,))


def theme_overrides(data: dict, theme: str | None) -> dict[str, Any]:
    """Overrides for a named theme with keys normalised to dotted paths; empty for the base theme."""
    if not theme:
        return {}
    try:
        raw = data["themes"][theme]["overrides"]
    except (KeyError, TypeError):
        raise TokenError(f"unknown theme '{theme}'") from None
    return {normalise_ref(k): v for k, v in raw.items()}


def check_value(type_name: str | None, value: Any) -> str | None:
    """Return a problem description when `value` does not suit `type_name`, else None."""
    if value is None:
        return "value is empty"
    if type_name == "color":
        if isinstance(value, str) and (HEX_RE.match(value.strip()) or COLOR_FN_RE.match(value.strip())):
            return None
        return f"{value!r} is not a hex colour or a CSS colour function"
    if type_name == "dimension":
        ok = isinstance(value, (int, float)) and not isinstance(value, bool)
        ok = ok or (isinstance(value, str) and bool(DIM_RE.match(value.strip())))
        return None if ok else f"{value!r} is not a number with an optional CSS unit"
    if type_name == "duration":
        return None if isinstance(value, str) and DURATION_RE.match(value.strip()) else f"{value!r} is not a duration such as 200ms or 0.4s"
    if type_name == "fontFamily":
        names = value if isinstance(value, list) else [value]
        ok = bool(names) and all(isinstance(n, str) and n.strip() for n in names)
        return None if ok else f"{value!r} is not a font family name or a list of names"
    if type_name == "fontWeight":
        if isinstance(value, (int, float)) and not isinstance(value, bool) and 1 <= value <= 1000:
            return None
        return None if isinstance(value, str) and value.strip().lower() in WEIGHT_WORDS else f"{value!r} is not a weight from 1 to 1000 or a weight name"
    if type_name == "cubicBezier":
        ok = isinstance(value, list) and len(value) == 4 and all(isinstance(n, (int, float)) and not isinstance(n, bool) for n in value)
        ok = ok and 0 <= value[0] <= 1 and 0 <= value[2] <= 1
        return None if ok else f"{value!r} is not four numbers with x values between 0 and 1"
    if type_name == "number":
        return None if isinstance(value, (int, float)) and not isinstance(value, bool) else f"{value!r} is not a number"
    return None
