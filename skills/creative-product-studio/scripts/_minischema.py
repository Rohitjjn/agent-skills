"""A small JSON Schema validator for the schemas bundled with this skill.

Standard library only, so the skill works where `jsonschema` is not installed.
It implements the subset the bundled schemas use and refuses anything else:
a schema keyword this module does not understand raises SchemaError instead of
being skipped, because a skipped keyword would let bad data pass silently.

Supported: $ref (local), type, enum, const, properties, required,
additionalProperties, patternProperties, items, minItems, maxItems,
uniqueItems, minLength, maxLength, pattern, minimum, maximum, oneOf, anyOf,
allOf, and boolean schemas. `format` and the annotation keywords are ignored,
as `jsonschema` does without a format checker.

Template mode: a blank template holds unfilled slots (empty string, null, a
string beginning TODO or TBD, or a string wrapped in angle brackets). In
template mode those scalar slots pass any content constraint (type, enum,
pattern, length, range) while required keys, unknown keys, and the shape of
objects and arrays are still enforced.
"""
from __future__ import annotations

import json
import re
from typing import Any

PLACEHOLDER_RE = re.compile(r"^\s*(?:TODO|TBD)\b|^\s*<[^<>]*>\s*$")

ANNOTATIONS = {"$schema", "$id", "$comment", "title", "description", "default", "examples", "format", "$defs", "definitions"}
ASSERTIONS = {
    "$ref", "type", "enum", "const", "properties", "required", "additionalProperties", "patternProperties",
    "items", "minItems", "maxItems", "uniqueItems", "minLength", "maxLength", "pattern", "minimum", "maximum",
    "oneOf", "anyOf", "allOf",
}
SUPPORTED = ANNOTATIONS | ASSERTIONS


class SchemaError(ValueError):
    """The schema uses something this validator does not implement."""


def is_placeholder(value: Any) -> bool:
    """True for an unfilled template slot."""
    return value is None or (isinstance(value, str) and (not value.strip() or bool(PLACEHOLDER_RE.search(value))))


def _type_ok(value: Any, name: str) -> bool:
    if name == "string":
        return isinstance(value, str)
    if name == "boolean":
        return isinstance(value, bool)
    if name == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if name == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if name == "array":
        return isinstance(value, list)
    if name == "object":
        return isinstance(value, dict)
    if name == "null":
        return value is None
    raise SchemaError(f"unsupported type {name!r}")


def _kind(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    return "object"


def _show(value: Any) -> str:
    text = json.dumps(value, ensure_ascii=False, default=str) if not isinstance(value, str) else repr(value)
    return text if len(text) <= 70 else text[:67] + "..."


def _resolve(ref: str, root: Any) -> Any:
    if not ref.startswith("#"):
        raise SchemaError(f"only local $ref values are supported, got {ref!r}")
    node = root
    for part in (p for p in ref[1:].split("/") if p):
        try:
            node = node[part.replace("~1", "/").replace("~0", "~")]
        except (KeyError, TypeError):
            raise SchemaError(f"$ref {ref!r} does not resolve") from None
    return node


def validate(instance: Any, schema: Any, *, template: bool = False) -> list[str]:
    """Return a list of human-readable problems; an empty list means valid."""
    errors: list[str] = []
    _check(instance, schema, schema, "$", template, errors)
    return errors


def _errors_for(value: Any, sub: Any, root: Any, path: str, template: bool) -> list[str]:
    found: list[str] = []
    _check(value, sub, root, path, template, found)
    return found


def _check(value: Any, schema: Any, root: Any, path: str, template: bool, errors: list[str]) -> None:
    if schema is True:
        return
    if schema is False:
        errors.append(f"{path}: this is not allowed here")
        return
    if not isinstance(schema, dict):
        raise SchemaError(f"{path}: a schema must be an object or a boolean")
    unknown = set(schema) - SUPPORTED
    if unknown:
        raise SchemaError(f"unsupported schema keyword(s): {', '.join(sorted(unknown))}")
    if "$ref" in schema:
        _check(value, _resolve(schema["$ref"], root), root, path, template, errors)
    if template and not isinstance(value, (dict, list)) and is_placeholder(value):
        return  # an unfilled slot: shape is checked, content is not

    if "type" in schema:
        names = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(_type_ok(value, n) for n in names):
            errors.append(f"{path}: expected {' or '.join(names)}, got {_kind(value)}")
            return
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: {_show(value)} is not one of {schema['enum']}")
    if "const" in schema and value != schema["const"]:
        errors.append(f"{path}: {_show(value)} must equal {_show(schema['const'])}")

    if isinstance(value, str):
        if "minLength" in schema and len(value) < schema["minLength"]:
            errors.append(f"{path}: must have at least {schema['minLength']} character(s)")
        if "maxLength" in schema and len(value) > schema["maxLength"]:
            errors.append(f"{path}: is {len(value)} characters, the limit is {schema['maxLength']}")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append(f"{path}: {_show(value)} does not match the pattern {schema['pattern']}")

    if _type_ok(value, "number"):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(f"{path}: {value} is below the minimum {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errors.append(f"{path}: {value} is above the maximum {schema['maximum']}")

    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            errors.append(f"{path}: needs at least {schema['minItems']} item(s), has {len(value)}")
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            errors.append(f"{path}: allows at most {schema['maxItems']} item(s), has {len(value)}")
        if schema.get("uniqueItems"):
            seen = [json.dumps(v, sort_keys=True, default=str) for v in value]
            if len(set(seen)) != len(seen):
                errors.append(f"{path}: items must be unique")
        if "items" in schema:
            for i, item in enumerate(value):
                _check(item, schema["items"], root, f"{path}[{i}]", template, errors)

    if isinstance(value, dict):
        props = schema.get("properties", {})
        patterns = schema.get("patternProperties", {})
        for name in schema.get("required", []):
            if name not in value:
                errors.append(f"{path}: missing required key '{name}'")
        for key, sub in value.items():
            child = f"{path}.{key}"
            matched = False
            if key in props:
                matched = True
                _check(sub, props[key], root, child, template, errors)
            for pat, psub in patterns.items():
                if re.search(pat, str(key)):
                    matched = True
                    _check(sub, psub, root, child, template, errors)
            if not matched:
                extra = schema.get("additionalProperties", True)
                if extra is False:
                    errors.append(f"{path}: unexpected key '{key}'")
                elif extra is not True:
                    _check(sub, extra, root, child, template, errors)

    for sub in schema.get("allOf", []):
        _check(value, sub, root, path, template, errors)
    if "anyOf" in schema:
        results = [_errors_for(value, sub, root, path, template) for sub in schema["anyOf"]]
        if all(results):
            errors.append(f"{path}: does not match any allowed shape")
            errors.extend(min(results, key=len))
    if "oneOf" in schema:
        results = [_errors_for(value, sub, root, path, template) for sub in schema["oneOf"]]
        matches = [i for i, found in enumerate(results) if not found]
        if not matches:
            errors.append(f"{path}: does not match any allowed shape; closest match reports:")
            errors.extend(min(results, key=len))
        elif len(matches) > 1:
            errors.append(f"{path}: matches {len(matches)} allowed shapes, expected exactly one")
