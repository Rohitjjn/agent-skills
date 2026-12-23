#!/usr/bin/env python3
"""Validate Creative Product Studio artefacts, then cross-check what a schema cannot express.

    python scripts/validate_artifacts.py product-dna docs/product-studio/product-dna.yaml
    python scripts/validate_artifacts.py design-tokens docs/product-studio/design-tokens.json
    python scripts/validate_artifacts.py asset-manifest docs/product-studio/asset-manifest.json --root .
    python scripts/validate_artifacts.py discovery-state discovery-state.yaml
    python scripts/validate_artifacts.py auto FILE          # guess the kind from the file name

Options: --template accepts unfilled template slots (shape is checked, content and cross-checks are not),
--root DIR resolves file paths named inside the artefact, --strict makes warnings fail, --json prints the result as JSON.

Exit codes: 0 valid, 1 invalid, 2 the file or the options could not be used.
YAML files need PyYAML; without it, save the artefact as JSON. Unquoted dates stay text and duplicate keys are errors.
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import _color  # noqa: E402
import _minischema  # noqa: E402
import _tokens  # noqa: E402

SCHEMA_DIR = HERE.parent / "assets" / "schemas"
KINDS = {
    "product-dna": "product-dna.schema.json",
    "design-tokens": "design-tokens.schema.json",
    "asset-manifest": "asset-manifest.schema.json",
    "discovery-state": "discovery-state.schema.json",
}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
VISUAL_ASSET_TYPES = {"vector", "raster", "photograph", "3d", "animation", "icon", "procedural", "video"}


class LoadError(Exception):
    """The file could not be read or parsed."""


def _yaml_loader():
    import yaml

    class Loader(yaml.SafeLoader):
        pass

    # Keep 2026-12-20 as text, and refuse duplicate keys instead of silently keeping the last one.
    Loader.yaml_implicit_resolvers = {
        key: [(tag, rx) for tag, rx in rules if tag != "tag:yaml.org,2002:timestamp"]
        for key, rules in yaml.SafeLoader.yaml_implicit_resolvers.items()
    }

    def construct_mapping(loader, node, deep=False):
        mapping: dict[Any, Any] = {}
        for key_node, value_node in node.value:
            key = loader.construct_object(key_node, deep=deep)
            if key in mapping:
                raise yaml.constructor.ConstructorError(None, None, f"duplicate key {key!r}", key_node.start_mark)
            mapping[key] = loader.construct_object(value_node, deep=deep)
        return mapping

    Loader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, construct_mapping)
    return yaml, Loader


def load_file(path: Path) -> Any:
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise LoadError(f"file not found: {path}") from None
    except (OSError, UnicodeDecodeError) as exc:
        raise LoadError(f"cannot read {path}: {exc}") from None
    if path.suffix.lower() in {".yaml", ".yml"}:
        try:
            yaml, loader = _yaml_loader()
        except ImportError:
            raise LoadError("reading YAML needs PyYAML (pip install pyyaml); alternatively save the artefact as JSON") from None
        try:
            return yaml.load(text, Loader=loader)
        except yaml.YAMLError as exc:
            raise LoadError(f"invalid YAML in {path}: {exc}") from None
    try:
        return json.loads(text)
    except ValueError as exc:
        raise LoadError(f"invalid JSON in {path}: {exc}") from None


def detect_kind(path: Path) -> str | None:
    name = path.name.lower()
    for kind, hints in (
        ("product-dna", ("product-dna", "product_dna")),
        ("design-tokens", ("design-tokens", "design_tokens", "tokens")),
        ("asset-manifest", ("asset-manifest", "asset_manifest", "manifest")),
        ("discovery-state", ("discovery-state", "discovery_state", "discovery")),
    ):
        if any(h in name for h in hints):
            return kind
    return None


def _dupes(values: list[Any]) -> list[Any]:
    return sorted({v for v in values if v is not None and values.count(v) > 1}, key=str)


def _missing_path(root: Path | None, rel: Any) -> bool:
    return bool(root and isinstance(rel, str) and rel.strip() and not (root / rel).exists())


# --------------------------------------------------------------------------- product DNA
def check_product_dna(data: dict, root: Path | None) -> tuple[list[str], list[str]]:
    errs: list[str] = []
    warns: list[str] = []
    decisions = [d for d in (data.get("decisions") or []) if isinstance(d, dict)]
    ids = [d.get("id") for d in decisions]
    for dup in _dupes(ids):
        errs.append(f"$.decisions: duplicate decision id '{dup}'")
    known = set(ids)
    superseding = {d.get("supersedes") for d in decisions if d.get("supersedes")}
    for n, d in enumerate(decisions):
        target = d.get("supersedes")
        if target and target not in known:
            errs.append(f"$.decisions[{n}].supersedes: '{target}' is not a decision id in this file")
        if target and target == d.get("id"):
            errs.append(f"$.decisions[{n}].supersedes: a decision cannot supersede itself")
        if d.get("status") == "superseded" and d.get("id") not in superseding:
            warns.append(f"$.decisions[{n}]: '{d.get('id')}' is marked superseded but no decision names it in supersedes")

    numbers = [r.get("revision") for r in (data.get("revisions") or []) if isinstance(r, dict) and isinstance(r.get("revision"), int)]
    if numbers:
        if numbers != sorted(set(numbers)):
            errs.append("$.revisions: revision numbers must be unique and ascending")
        if max(numbers) != data.get("revision"):
            errs.append(f"$.revision is {data.get('revision')} but the newest entry in revisions is {max(numbers)}")
    elif isinstance(data.get("revision"), int) and data["revision"] > 1:
        warns.append("$.revisions: revision is above 1 but there is no history of what changed")

    colors = [c for c in ((data.get("visual") or {}).get("colors") or []) if isinstance(c, dict)]
    for dup in _dupes([c.get("name") for c in colors]):
        errs.append(f"$.visual.colors: duplicate colour name '{dup}'")
    for n, c in enumerate(colors):
        value = c.get("value")
        if isinstance(value, str) and value.startswith("#") and not _color.is_hex(value):
            errs.append(f"$.visual.colors[{n}].value: '{value}' is not a valid hex colour")
    if len(colors) > 12:
        warns.append(f"$.visual.colors: {len(colors)} colours; a palette this large rarely reads as chosen")

    creative = data.get("creative") or {}
    if not creative.get("thesis"):
        warns.append("$.creative.thesis: missing; a substantial product needs one sentence that predicts design decisions")
    if len(creative.get("signature_elements") or []) > 5:
        warns.append("$.creative.signature_elements: more than five; signature elements should be a small coherent set")

    character = data.get("character") or {}
    if character.get("enabled") is True and not (character.get("name") and (character.get("bible_path") or character.get("rules"))):
        warns.append("$.character: enabled without a name and a bible_path or rules; consistency has nothing to hold on to")
    if "accessibility" not in data:
        warns.append("$.accessibility: missing; record the target standard and any motion policy")

    for n, a in enumerate(data.get("assumptions") or []):
        if isinstance(a, dict) and a.get("confidence") == "low" and not a.get("validate_by"):
            warns.append(f"$.assumptions[{n}]: low confidence and no validate_by; say how it will be checked")
    for n, u in enumerate(data.get("unresolved") or []):
        if isinstance(u, dict) and u.get("impact") == "high":
            warns.append(f"$.unresolved[{n}]: high-impact issue still open: {u.get('issue')}")

    today = datetime.date.today().isoformat()
    for n, t in enumerate((data.get("lifecycle") or {}).get("temporary") or []):
        expires = t.get("expires") if isinstance(t, dict) else None
        if isinstance(expires, str) and DATE_RE.match(expires) and expires < today:
            warns.append(f"$.lifecycle.temporary[{n}]: '{t.get('name')}' expired on {expires} but is still listed")

    for label, rel in (
        ("$.visual.tokens_file", (data.get("visual") or {}).get("tokens_file")),
        ("$.character.bible_path", character.get("bible_path")),
        ("$.illustration.manifest_path", (data.get("illustration") or {}).get("manifest_path")),
    ):
        if _missing_path(root, rel):
            warns.append(f"{label}: '{rel}' does not exist under {root}")
    return errs, warns


# --------------------------------------------------------------------------- asset manifest
def check_asset_manifest(data: dict, root: Path | None) -> tuple[list[str], list[str]]:
    errs: list[str] = []
    warns: list[str] = []
    assets = [a for a in (data.get("assets") or []) if isinstance(a, dict)]
    ids = [a.get("id") for a in assets]
    for dup in _dupes(ids):
        errs.append(f"$.assets: duplicate asset id '{dup}'")
    known = set(ids)
    for n, a in enumerate(assets):
        where = f"$.assets[{n}] ({a.get('id')})"
        for dep in a.get("dependencies") or []:
            if dep == a.get("id"):
                errs.append(f"{where}.dependencies: an asset cannot depend on itself")
            elif dep not in known:
                errs.append(f"{where}.dependencies: '{dep}' is not an asset id in this manifest")
        for dup in _dupes([v.get("id") for v in (a.get("variants") or []) if isinstance(v, dict)]):
            errs.append(f"{where}.variants: duplicate variant id '{dup}'")
        status = a.get("status")
        source = a.get("source") or {}
        if status in {"created", "approved"}:
            if not a.get("file"):
                errs.append(f"{where}: status '{status}' needs a file path")
            licence = (a.get("license") or {}).get("status")
            if licence in (None, "unknown"):
                errs.append(f"{where}.license: resolve the licence before an asset is '{status}' (it is {licence or 'missing'})")
            if not source:
                warns.append(f"{where}.source: no provenance recorded")
            alt = a.get("alt")
            if a.get("type") in VISUAL_ASSET_TYPES:
                if not isinstance(alt, dict):
                    errs.append(f"{where}.alt: say whether the asset is decorative or give alt text")
                elif alt.get("decorative") is False and not str(alt.get("text") or "").strip():
                    errs.append(f"{where}.alt: an informative asset needs alt text")
            if isinstance(alt, dict) and alt.get("decorative") is True and str(alt.get("text") or "").strip():
                warns.append(f"{where}.alt: marked decorative but also has alt text; choose one")
            if _missing_path(root, a.get("file")):
                errs.append(f"{where}.file: '{a.get('file')}' does not exist under {root}")
            for v in a.get("variants") or []:
                if isinstance(v, dict) and _missing_path(root, v.get("file")):
                    errs.append(f"{where}.variants: file '{v.get('file')}' does not exist under {root}")
        if source.get("kind") == "generated" and not source.get("tool"):
            warns.append(f"{where}.source: generated asset without the tool recorded")
        if status == "blocked" and not a.get("blocked_reason"):
            warns.append(f"{where}: blocked without a blocked_reason")
        if status == "needed" and a.get("priority") == "essential":
            warns.append(f"{where}: essential asset is still needed")

    graph = {a.get("id"): [d for d in (a.get("dependencies") or []) if d in known and d != a.get("id")] for a in assets}
    state: dict[Any, int] = {}

    def visit(node: Any, trail: list[Any]) -> None:
        if state.get(node) == 2:
            return
        if state.get(node) == 1:
            errs.append("$.assets: dependency cycle " + " -> ".join(map(str, trail[trail.index(node):] + [node])))
            return
        state[node] = 1
        for nxt in graph.get(node, []):
            visit(nxt, trail + [node])
        state[node] = 2

    for node in list(graph):
        visit(node, [])
    return errs, warns


# --------------------------------------------------------------------------- design tokens
def check_design_tokens(data: dict, root: Path | None) -> tuple[list[str], list[str]]:
    errs: list[str] = []
    warns: list[str] = []
    tokens, problems = _tokens.flatten(data.get("tokens"))
    errs.extend(f"$.tokens: {p}" for p in problems)
    for path, tok in tokens.items():
        where = f"$.tokens.{path}"
        if tok.type is None:
            errs.append(f"{where}: no $type; set it on the token or on a parent group")
            continue
        target = _tokens.alias_target(tok.value)
        if target is not None:
            if target not in tokens:
                errs.append(f"{where}: alias '{target}' does not exist")
                continue
            if tokens[target].type and tokens[target].type != tok.type:
                errs.append(f"{where}: is {tok.type} but its alias '{target}' is {tokens[target].type}")
                continue
        try:
            literal = _tokens.resolve(path, tokens)
        except _tokens.TokenError as exc:
            errs.append(f"{where}: {exc}")
            continue
        problem = _tokens.check_value(tok.type, literal)
        if problem:
            errs.append(f"{where}: {problem}")

    for theme_name, theme in (data.get("themes") or {}).items():
        overrides = {}
        for key, value in (theme.get("overrides") or {}).items():
            path = _tokens.normalise_ref(key)
            where = f"$.themes.{theme_name}.overrides"
            if path not in tokens:
                errs.append(f"{where}: '{key}' is not a token")
                continue
            overrides[path] = value
            target = _tokens.alias_target(value)
            if target is not None:
                if target not in tokens:
                    errs.append(f"{where}: '{key}' points at '{target}', which does not exist")
                elif tokens[target].type and tokens[path].type and tokens[target].type != tokens[path].type:
                    errs.append(f"{where}: '{key}' is {tokens[path].type} but '{target}' is {tokens[target].type}")
            else:
                problem = _tokens.check_value(tokens[path].type, value)
                if problem:
                    errs.append(f"{where}: '{key}': {problem}")
        seen: set[str] = set()
        for path in tokens:
            try:
                _tokens.resolve(path, tokens, overrides)
            except _tokens.TokenError as exc:
                message = f"$.themes.{theme_name}: {exc}"
                if message not in seen:
                    seen.add(message)
                    errs.append(message)

    pairs = [p for p in (data.get("contrastPairs") or []) if isinstance(p, dict)]
    for n, pair in enumerate(pairs):
        for side in ("foreground", "background"):
            ref = _tokens.normalise_ref(str(pair.get(side, "")))
            if ref not in tokens:
                errs.append(f"$.contrastPairs[{n}].{side}: '{ref}' is not a token")
            elif tokens[ref].type != "color":
                errs.append(f"$.contrastPairs[{n}].{side}: '{ref}' is not a colour token")
    if any(t.type == "color" for t in tokens.values()) and not pairs:
        warns.append("$.contrastPairs: none declared, so text and surface colour combinations are unchecked")
    return errs, warns


# --------------------------------------------------------------------------- discovery state
def check_discovery_state(data: dict, root: Path | None) -> tuple[list[str], list[str]]:
    errs: list[str] = []
    warns: list[str] = []
    if data.get("status") in {"ready", "building"} and data.get("unresolved_blockers"):
        errs.append("$.unresolved_blockers: must be empty when status is 'ready' or 'building'")
    for n, a in enumerate(data.get("inferred_assumptions") or []):
        if isinstance(a, dict) and a.get("reversible") is False:
            warns.append(f"$.inferred_assumptions[{n}]: irreversible assumption; confirm it with the user before relying on it")
    if data.get("interaction") == "non-interactive" and data.get("batches_asked", 0):
        warns.append("$.batches_asked: a non-interactive run cannot have asked questions")
    modes = data.get("modes") or []
    if "AUTO" in modes and len(modes) > 1:
        warns.append("$.modes: AUTO combined with specific modes; choose one approach")
    if data.get("status") == "ready" and not (data.get("explicit_requirements") or data.get("requested_deliverables")):
        warns.append("$.status: ready, but no explicit requirements or deliverables are recorded")
    return errs, warns


CHECKS = {
    "product-dna": check_product_dna,
    "design-tokens": check_design_tokens,
    "asset-manifest": check_asset_manifest,
    "discovery-state": check_discovery_state,
}


def validate_file(kind: str, path: Path, *, template: bool = False, root: Path | None = None) -> dict:
    """Validate one file. Returns {'errors': [...], 'warnings': [...]} and raises LoadError for unusable input."""
    data = load_file(path)
    schema = json.loads((SCHEMA_DIR / KINDS[kind]).read_text(encoding="utf-8"))
    errors = _minischema.validate(data, schema, template=template)
    warnings: list[str] = []
    if not errors and not template and isinstance(data, dict):
        errors, warnings = CHECKS[kind](data, root)
    return {"errors": errors, "warnings": warnings}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("kind", choices=[*KINDS, "auto"], help="artefact type, or auto to guess from the file name")
    parser.add_argument("file", help="path to a .json, .yaml or .yml file")
    parser.add_argument("--template", action="store_true", help="accept unfilled template slots")
    parser.add_argument("--root", help="project root for resolving file paths named inside the artefact")
    parser.add_argument("--strict", action="store_true", help="treat warnings as failures")
    parser.add_argument("--json", dest="as_json", action="store_true", help="print the result as JSON")
    args = parser.parse_args(argv)

    path = Path(args.file)
    kind = args.kind
    if kind == "auto":
        kind = detect_kind(path) or ""
        if not kind:
            print(f"cannot guess the artefact type from '{path.name}'; name it explicitly", file=sys.stderr)
            return 2
    root = Path(args.root).resolve() if args.root else None
    if root is not None and not root.is_dir():
        print(f"--root is not a directory: {root}", file=sys.stderr)
        return 2
    try:
        result = validate_file(kind, path, template=args.template, root=root)
    except LoadError as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 2
    except _minischema.SchemaError as exc:
        print(f"ERROR the bundled schema could not be applied: {exc}", file=sys.stderr)
        return 2

    errors, warnings = result["errors"], result["warnings"]
    ok = not errors and not (args.strict and warnings)
    if args.as_json:
        print(json.dumps({"kind": kind, "file": str(path), "valid": ok, **result}, indent=2))
    else:
        print(f"validate_artifacts: {kind} {path}" + (" (template mode)" if args.template else ""))
        for message in errors:
            print(f"ERROR {message}")
        for message in warnings:
            print(f"WARN  {message}")
        print(f"Result: {'VALID' if ok else 'INVALID'} ({len(errors)} error(s), {len(warnings)} warning(s))")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
