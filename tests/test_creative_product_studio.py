"""Tests for skills/creative-product-studio: structure, portability, scripts, artefacts and eval assets."""
from __future__ import annotations

import ast
import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from _helpers import ROOT, SKILLS, can_import, have, load_module, py, run

SKILL = SKILLS / "creative-product-studio"
SCRIPTS = SKILL / "scripts"
EXAMPLES = SKILL / "assets" / "examples"
TEMPLATES = SKILL / "assets" / "templates"
EVALS = SKILL / "evals"
HAVE_YAML = can_import("yaml")

EXAMPLE_FILES = {
    "product-dna": "product-dna.example.yaml",
    "design-tokens": "design-tokens.example.json",
    "asset-manifest": "asset-manifest.example.json",
    "discovery-state": "discovery-state.example.yaml",
}
TEMPLATE_FILES = {
    "product-dna": "product-dna.yaml",
    "design-tokens": "design-tokens.json",
    "asset-manifest": "asset-manifest.json",
    "discovery-state": "discovery-state.yaml",
}


def script(name: str, *args, **kw):
    return py(SCRIPTS / name, *args, **kw)


def frontmatter(path: Path) -> dict:
    import yaml

    return yaml.safe_load(re.match(r"\A---\n(.*?)\n---\n", path.read_text(encoding="utf-8"), re.S).group(1))


class Tmp(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)

    def write(self, rel: str, text: str) -> Path:
        target = self.tmp / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        return target

    def isolated_skill(self) -> Path:
        dest = self.tmp / "creative-product-studio"
        shutil.copytree(SKILL, dest, ignore=shutil.ignore_patterns("__pycache__"))
        return dest


class Structure(Tmp):
    @unittest.skipUnless(HAVE_YAML, "PyYAML not installed")
    def test_skill_md_frontmatter_and_size(self):
        fm = frontmatter(SKILL / "SKILL.md")
        self.assertEqual(fm["name"], SKILL.name)
        self.assertLessEqual(len(fm["description"]), 1024)
        self.assertNotRegex(fm["description"], r"[<>]")
        self.assertIn("LICENSE.txt", fm["license"])
        self.assertTrue((SKILL / "LICENSE.txt").is_file())
        self.assertLessEqual(len(fm["compatibility"]), 500)
        self.assertLess(len((SKILL / "SKILL.md").read_text(encoding="utf-8").splitlines()), 500)

    def test_every_reference_is_linked_from_skill_md(self):
        body = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        for folder in ("references", "examples", "agents"):
            files = sorted((SKILL / folder).glob("*.md"))
            self.assertTrue(files, f"{folder} is empty")
            for f in files:
                with self.subTest(file=f"{folder}/{f.name}"):
                    self.assertIn(f.name, body)

    @unittest.skipUnless(HAVE_YAML, "PyYAML not installed")
    def test_skill_selfcheck_passes_on_an_isolated_copy(self):
        """Proves the standalone folder works with no sibling skill and no repository around it."""
        copy = self.isolated_skill()
        rc, out = py(copy / "scripts" / "selfcheck.py")
        self.assertEqual(rc, 0, out)
        self.assertIn("0 problem(s)", out)

    @unittest.skipUnless(HAVE_YAML, "PyYAML not installed")
    def test_selfcheck_detects_breakage(self):
        copy = self.isolated_skill()
        (copy / "references" / "zz-orphan.md").write_text("# Orphan\n\n> **Read when:** never.\n", encoding="utf-8")
        with (copy / "SKILL.md").open("a", encoding="utf-8") as fh:
            fh.write("\nSee `references/missing-file.md`.\n")
        ref = copy / "references" / "engineering.md"
        ref.write_text(ref.read_text(encoding="utf-8") + "\nRun it from /home/someone/project.\n", encoding="utf-8")
        rc, out = py(copy / "scripts" / "selfcheck.py")
        self.assertEqual(rc, 1, out)
        for expected in ("zz-orphan.md", "missing-file.md", "machine-specific path"):
            self.assertIn(expected, out)

    def test_marketplace_registration(self):
        data = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        owners = [p["name"] for p in data["plugins"] if "./skills/creative-product-studio" in p["skills"]]
        self.assertEqual(owners, ["rohit-agent-skills"])

    @unittest.skipUnless(HAVE_YAML, "PyYAML not installed")
    def test_repository_linter_reports_nothing_for_this_skill(self):
        _, out = py(ROOT / "tests" / "skill_lint.py", ROOT)
        findings = [line for line in out.splitlines() if "creative-product-studio" in line]
        self.assertEqual(findings, [], "\n".join(findings))


@unittest.skipUnless(HAVE_YAML, "PyYAML not installed")
class Artefacts(Tmp):
    def validate(self, kind: str, path: Path, *args):
        return script("validate_artifacts.py", kind, path, *args)

    def test_schema_examples_are_valid(self):
        for kind, name in EXAMPLE_FILES.items():
            with self.subTest(kind=kind):
                rc, out = self.validate(kind, EXAMPLES / name)
                self.assertEqual(rc, 0, out)

    def test_blank_templates_pass_only_in_template_mode(self):
        for kind, name in TEMPLATE_FILES.items():
            with self.subTest(kind=kind):
                rc, out = self.validate(kind, TEMPLATES / name, "--template")
                self.assertEqual(rc, 0, out)
                rc, out = self.validate(kind, TEMPLATES / name)
                self.assertEqual(rc, 1, out)

    def test_invalid_artifacts_are_rejected(self):
        dna = (EXAMPLES / "product-dna.example.yaml").read_text(encoding="utf-8")
        tokens = json.loads((EXAMPLES / "design-tokens.example.json").read_text(encoding="utf-8"))
        manifest = json.loads((EXAMPLES / "asset-manifest.example.json").read_text(encoding="utf-8"))
        state = (EXAMPLES / "discovery-state.example.yaml").read_text(encoding="utf-8")

        def edit(base, fn):
            data = json.loads(json.dumps(base))
            fn(data)
            return json.dumps(data)

        def set_path(data, keys, value):
            for key in keys[:-1]:
                data = data[key]
            data[keys[-1]] = value

        sem = ["tokens", "color", "semantic"]
        cases = [
            ("product-dna", "dna.yaml", dna.replace("primary_action:", "primary_actionn:"), "primary_action"),
            ("product-dna", "dna.yaml", dna.replace("provenance: user", "provenance: guessed"), "guessed"),
            ("design-tokens", "t.json", edit(tokens, lambda d: set_path(d, sem + ["text", "default", "$value"], "{color.primitive.nope}")), "nope"),
            ("design-tokens", "t.json", edit(tokens, lambda d: set_path(d, sem + ["text", "default", "$value"], "{color.semantic.text.muted}") or set_path(d, sem + ["text", "muted", "$value"], "{color.semantic.text.default}")), "cycle"),
            ("design-tokens", "t.json", edit(tokens, lambda d: set_path(d, ["tokens", "color", "primitive", "paper-100", "$value"], "cream")), "cream"),
            ("design-tokens", "t.json", edit(tokens, lambda d: d["contrastPairs"].append({"foreground": "color.missing", "background": "color.semantic.surface.canvas", "role": "body-text"})), "color.missing"),
            ("asset-manifest", "m.json", edit(manifest, lambda d: d["assets"].append(dict(d["assets"][0]))), "duplicate asset id"),
            ("asset-manifest", "m.json", edit(manifest, lambda d: set_path(d, ["assets", 0, "dependencies"], ["leaf-set"])), "cycle"),
            ("asset-manifest", "m.json", edit(manifest, lambda d: d["assets"][0].pop("file")), "needs a file"),
            ("asset-manifest", "m.json", edit(manifest, lambda d: set_path(d, ["assets", 0, "license", "status"], "unknown")), "licence"),
            ("discovery-state", "s.yaml", state.replace("unresolved_blockers: []", "unresolved_blockers:\n  - {question: \"Which provider?\", why_blocking: \"Cannot guess.\"}"), "unresolved_blockers"),
        ]
        for i, (kind, name, text, expected) in enumerate(cases):
            with self.subTest(case=i, expected=expected):
                rc, out = self.validate(kind, self.write(f"{i}/{name}", text))
                self.assertEqual(rc, 1, out)
                self.assertIn(expected, out)

    def test_missing_and_malformed_input(self):
        for name, text in {"bad.json": "{not json", "bad.yaml": "a: [1, 2", "dup.yaml": "schema_version: '1.0'\nrevision: 1\nrevision: 2\n"}.items():
            with self.subTest(name=name):
                rc, out = self.validate("product-dna", self.write(name, text))
                self.assertEqual(rc, 2, out)
        rc, out = self.validate("product-dna", self.tmp / "absent.yaml")
        self.assertEqual(rc, 2, out)
        self.assertIn("file not found", out)
        rc, out = self.validate("auto", self.write("notes.json", "{}"))
        self.assertEqual(rc, 2, out)
        schema_mod = load_module(SCRIPTS / "_minischema.py", "cps_minischema")
        with self.assertRaises(schema_mod.SchemaError):
            schema_mod.validate({}, {"type": "object", "not": {}})

    def test_dna_cross_checks(self):
        dna = (EXAMPLES / "product-dna.example.yaml").read_text(encoding="utf-8")
        rc, out = self.validate("product-dna", self.write("a/product-dna.yaml", dna.replace("revision: 2\n", "revision: 3\n", 1)))
        self.assertEqual(rc, 1, out)
        self.assertIn("newest entry in revisions", out)
        rc, out = self.validate("product-dna", self.write("b/product-dna.yaml", dna.replace("    reversible: true\n    rationale: Shared low-cost phones", "    supersedes: d99\n    reversible: true\n    rationale: Shared low-cost phones")))
        self.assertEqual(rc, 1, out)
        self.assertIn("d99", out)
        expired = dna.replace("      kind: seasonal\n", "      kind: seasonal\n      expires: \"2001-01-01\"\n")
        rc, out = self.validate("product-dna", self.write("c/product-dna.yaml", expired))
        self.assertEqual(rc, 0, out)
        self.assertIn("expired", out)
        rc, out = self.validate("product-dna", self.write("d/product-dna.yaml", dna), "--root", self.tmp)
        self.assertEqual(rc, 0, out)
        self.assertIn("does not exist", out)

    @unittest.skipUnless(can_import("jsonschema"), "jsonschema not installed (optional cross-check)")
    def test_validator_agrees_with_jsonschema(self):
        import jsonschema
        import yaml

        schema_mod = load_module(SCRIPTS / "_minischema.py", "cps_minischema2")
        for kind, name in EXAMPLE_FILES.items():
            schema = json.loads((SKILL / "assets" / "schemas" / f"{kind}.schema.json").read_text(encoding="utf-8"))
            text = (EXAMPLES / name).read_text(encoding="utf-8")
            data = yaml.load(text, Loader=yaml.BaseLoader) if False else (json.loads(text) if name.endswith(".json") else yaml.safe_load(text))
            data = json.loads(json.dumps(data, default=str))
            validator = jsonschema.Draft202012Validator(schema)
            mutants = [data, {**data, "unexpected": 1}, {k: v for k, v in list(data.items())[1:]}, {**data, list(data)[0]: 42}]
            for i, mutant in enumerate(mutants):
                with self.subTest(kind=kind, mutant=i):
                    self.assertEqual(not list(validator.iter_errors(mutant)), not schema_mod.validate(mutant, schema))


class Colour(Tmp):
    def test_contrast_check(self):
        color = load_module(SCRIPTS / "_color.py", "cps_color")
        self.assertAlmostEqual(color.ratio("#000000", "#ffffff"), 21.0, places=1)
        rc, out = script("contrast_check.py", "pair", "#777777", "#ffffff")
        self.assertEqual(rc, 1, out)
        self.assertEqual(script("contrast_check.py", "pair", "#777777", "#ffffff", "--large")[0], 0)
        for bad in (["red", "#fff"], ["#000000", "#ffffff80"]):
            self.assertEqual(script("contrast_check.py", "pair", *bad)[0], 2)
        rc, out = script("contrast_check.py", "suggest", "#8a8a8a", "#ffffff")
        self.assertEqual(rc, 0, out)
        found = re.search(r"of the same hue: (#[0-9a-f]{6})", out).group(1)
        self.assertGreaterEqual(color.ratio(found, "#ffffff"), 4.5)
        rc, out = script("contrast_check.py", "tokens", EXAMPLES / "design-tokens.example.json")
        self.assertEqual(rc, 0, out)
        self.assertIn("0 failed, 0 skipped", out)
        data = json.loads((EXAMPLES / "design-tokens.example.json").read_text(encoding="utf-8"))
        data["tokens"]["color"]["primitive"]["neem-900"]["$value"] = "#d9d0bd"
        rc, out = script("contrast_check.py", "tokens", self.write("t.json", json.dumps(data)))
        self.assertEqual(rc, 1, out)
        self.assertIn("FAIL", out)
        data = json.loads((EXAMPLES / "design-tokens.example.json").read_text(encoding="utf-8"))
        data["tokens"]["color"]["primitive"]["neem-900"]["$value"] = "oklch(30% 0.02 150)"
        path = self.write("u.json", json.dumps(data))
        rc, out = script("contrast_check.py", "tokens", path)
        self.assertEqual(rc, 0, out)
        self.assertIn("NOT verified", out)
        self.assertEqual(script("contrast_check.py", "tokens", path, "--strict")[0], 1)
        for pair in ({"foreground": "color.a", "background": "color.a"}, {"foreground": "color.a", "background": "color.a", "role": "headline"}):
            broken = {"meta": {"name": "x", "version": "1"}, "tokens": {"color": {"$type": "color", "a": {"$value": "#000000"}}}, "contrastPairs": [pair]}
            rc, out = script("contrast_check.py", "tokens", self.write("v.json", json.dumps(broken)))
            self.assertEqual(rc, 2, out)
            self.assertIn("malformed", out)

    def test_contrast_matches_frontend_design(self):
        sibling = SKILLS / "frontend-design" / "scripts" / "contrast.py"
        if not sibling.is_file():
            self.skipTest("frontend-design is not present")
        ours = load_module(SCRIPTS / "_color.py", "cps_color2")
        theirs = load_module(sibling, "fd_contrast")
        for fg, bg in [("#1f2a24", "#f6efe2"), ("#777777", "#ffffff"), ("#2f6b4f", "#16201b"), ("#e89b00", "#000000")]:
            with self.subTest(fg=fg, bg=bg):
                self.assertAlmostEqual(ours.ratio(fg, bg), theirs.ratio(fg, bg), places=2)


class Assets(Tmp):
    @unittest.skipUnless(HAVE_YAML, "PyYAML not installed")
    def test_asset_scan_and_manifest(self):
        self.write("index.html", '<link rel="stylesheet" href="a.css"><img src="gone.png"><img src="ok.png" alt="">')
        self.write("a.css", 'b{background:url("missing.webp")}')
        self.write("ok.png", "x")
        self.write("my photo.png", "x")
        self.write("b.html", '<img src="my%20photo.png" alt="">')
        rc, out = script("check_assets.py", "scan", self.tmp)
        self.assertEqual(rc, 1, out)
        for expected in ("gone.png", "missing.webp", "NOALT"):
            self.assertIn(expected, out)
        self.assertNotIn("'ok.png'", out)
        self.assertNotIn("my%20photo", out)
        manifest = {"schema_version": "1.0", "project": "p", "assets": [{
            "id": "hero", "purpose": "hero art", "type": "vector", "status": "created", "priority": "essential", "placement": ["home"],
            "file": "art/hero.svg", "license": {"status": "original"}, "alt": {"decorative": True}, "source": {"kind": "authored"}}]}
        path = self.write("m.json", json.dumps(manifest))
        rc, out = script("check_assets.py", "manifest", path, "--root", self.tmp)
        self.assertEqual(rc, 1, out)
        self.assertIn("does not exist", out)
        self.write("art/hero.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1" aria-hidden="true"/>')
        rc, out = script("check_assets.py", "manifest", path, "--root", self.tmp)
        self.assertEqual(rc, 0, out)
        self.assertEqual(script("check_assets.py", "scan", self.tmp / "nope")[0], 2)

    def test_svg_hostile_input(self):
        ok = self.write("ok.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 4 4" role="img"><title>Leaf</title><path d="M0 0h4"/></svg>')
        self.assertEqual(script("check_assets.py", "svg", ok)[0], 0)
        bad = self.write("bad.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1" onload="x()"><script>x()</script></svg>')
        rc, out = script("check_assets.py", "svg", bad)
        self.assertEqual(rc, 1, out)
        self.assertIn("script", out)
        bomb = self.write("e.svg", '<?xml version="1.0"?><!DOCTYPE svg [<!ENTITY a "b">]><svg xmlns="http://www.w3.org/2000/svg">&a;</svg>')
        rc, out = script("check_assets.py", "svg", bomb)
        self.assertEqual(rc, 1, out)
        self.assertIn("refused", out)
        self.assertEqual(script("check_assets.py", "svg", self.write("x.svg", "<svg"))[0], 1)
        self.assertEqual(script("check_assets.py", "svg", self.tmp / "absent.svg")[0], 2)

    def test_token_drift_flags_off_system_values(self):
        tokens = EXAMPLES / "design-tokens.example.json"
        self.write("app/a.css", 'body{color:#1f2a24;background:#f6efe2;font-family:"Mukta",sans-serif}\nh1{color:#ff00aa;font-family:Comic Sans MS}')
        self.write("app/a.html", '<a href="#add">x</a><a href="#fee">y</a>')
        self.write("app/node_modules/x.css", "a{color:#abcdef}")
        rc, out = script("token_drift.py", tokens, self.tmp / "app")
        self.assertEqual(rc, 0, out)
        self.assertIn("#ff00aa", out)
        self.assertIn("comic sans ms", out)
        for absent in ("#1f2a24 used", "#aadddd", "#abcdef", "#ffeeee"):
            self.assertNotIn(absent, out)
        self.assertEqual(script("token_drift.py", tokens, self.tmp / "app", "--fail-on-drift")[0], 1)
        self.assertEqual(script("token_drift.py", self.tmp / "no.json", self.tmp / "app")[0], 2)


class Replies(Tmp):
    @classmethod
    def setUpClass(cls):
        cls.mod = load_module(SCRIPTS / "parse_replies.py", "cps_parse_replies")
        cls.questions = [{"id": i, "type": "single", "options": list("ABCDEF"), "recommended": "E"} for i in range(1, 6)]

    def parse(self, reply, questions=None):
        result = self.mod.parse_reply(reply, self.questions if questions is None else questions)
        return result, {a["id"]: a for a in result["answers"]}

    def test_compact_replies_resolve(self):
        result, a = self.parse("1B, 2C, 3 Recommended, 4 Not sure")
        self.assertEqual((a[1]["options"], a[2]["options"]), (["B"], ["C"]))
        self.assertEqual((a[3]["status"], a[3]["options"]), ("recommended", ["E"]))
        self.assertEqual(a[4]["status"], "not_sure")
        self.assertEqual(a[5]["status"], "unanswered")
        self.assertFalse(result["needs_agent_interpretation"])
        _, a = self.parse("1: B\n2: A and C\n3 surprise me", [{"id": 1, "options": list("ABC")}, {"id": 2, "type": "multi", "options": list("ABC")}, {"id": 3, "options": list("ABC")}])
        self.assertEqual(a[2]["options"], ["A", "C"])
        self.assertEqual(a[3]["status"], "surprise")
        result, a = self.parse("1B 2 C but make it calmer")
        self.assertEqual(a[2]["options"], ["C"])
        self.assertIn("calmer", a[2]["note"])
        self.assertTrue(result["needs_agent_interpretation"])

    def test_delegation_and_no_question_intents(self):
        result, a = self.parse("recommend everything")
        self.assertTrue(result["whole_reply"]["recommend_all"])
        self.assertEqual({x["status"] for x in a.values()}, {"recommended"})
        result, a = self.parse("1A, you decide everything and don't ask any more questions")
        self.assertTrue(result["whole_reply"]["delegate_all"])
        self.assertTrue(result["whole_reply"]["no_questions"])
        self.assertEqual(a[1]["options"], ["A"])
        self.assertEqual(a[2]["status"], "delegated")

    def test_options_only_and_do_not_build(self):
        result, _ = self.parse("Give me options first, don't build yet")
        self.assertTrue(result["whole_reply"]["options_only"])
        self.assertTrue(result["whole_reply"]["dont_build_yet"])
        result, _ = self.parse("Keep the current design")
        self.assertTrue(result["whole_reply"]["preserve_current"])

    def test_hinglish_replies(self):
        _, a = self.parse("1B, 2 pata nahi, 3 tum decide karo")
        self.assertEqual((a[2]["status"], a[3]["status"]), ("not_sure", "delegated"))
        result, a = self.parse("Sab recommended rakho, bas mera design same rakho")
        self.assertTrue(result["whole_reply"]["recommend_all"])
        self.assertTrue(result["whole_reply"]["preserve_current"])
        self.assertEqual(result["leftover_text"], "")

    def test_ambiguous_and_hostile_replies(self):
        result, a = self.parse("I have 2 kids and 3 dogs")
        self.assertEqual({x["status"] for x in a.values()}, {"unanswered"})
        self.assertTrue(result["needs_agent_interpretation"])
        _, a = self.parse("1 AC, 2Z")
        self.assertEqual(a[1]["status"], "conflict")
        self.assertEqual(a[2]["status"], "conflict")
        self.assertEqual(script("parse_replies.py", "--count", "3", "")[0], 2)
        self.assertEqual(script("parse_replies.py", "--questions", self.tmp / "no.json", "1A")[0], 2)
        self.assertEqual(script("parse_replies.py", "--questions", self.write("q.json", '{"questions": [{"id": "x"}]}'), "1A")[0], 2)
        for bad in ('{"questions": [{"id": 1, "options": 5}]}', '{"questions": [{"id": 1, "options": ["A"], "type": "many"}]}'):
            rc, out = script("parse_replies.py", "--questions", self.write("r.json", bad), "1A")
            self.assertEqual(rc, 2, out)
            self.assertNotIn("Traceback", out)
        rc, out = script("parse_replies.py", "--count", "2", "1A 2B")
        self.assertEqual(rc, 0, out)
        self.assertEqual(json.loads(out)["answers"][1]["options"], ["B"])


class EvalAssets(Tmp):
    def test_scenario_coverage_is_complete(self):
        coverage = json.loads((EVALS / "scenario-coverage.json").read_text(encoding="utf-8"))["scenarios"]
        self.assertEqual(sorted(int(k) for k in coverage), list(range(1, 46)))
        tree = ast.parse(Path(__file__).read_text(encoding="utf-8"))
        tests = {n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")}
        cases = {p.name for p in EVALS.iterdir() if p.is_dir()}
        referenced = set()
        for number, entry in coverage.items():
            with self.subTest(scenario=number):
                self.assertTrue(entry["cases"], "every scenario needs a behavioural case")
                self.assertLessEqual(set(entry["cases"]), cases)
                self.assertLessEqual(set(entry["tests"]), tests)
                referenced |= set(entry["cases"])
        self.assertEqual(cases - referenced, set(), "a case covers no listed scenario")

    def test_trigger_eval_set(self):
        items = json.loads((EVALS / "trigger-evals.json").read_text(encoding="utf-8"))
        queries = [i["query"] for i in items]
        self.assertEqual(len(queries), len(set(queries)))
        self.assertTrue(all(isinstance(i["should_trigger"], bool) and i["query"].strip() for i in items))
        positive = [i["query"] for i in items if i["should_trigger"]]
        negative = [i["query"] for i in items if not i["should_trigger"]]
        self.assertGreaterEqual(min(len(positive), len(negative)), 15)
        hinglish = re.compile(r"\b(hai|hain|karo|banao|chahiye|mera|mujhe|kaise|sirf)\b", re.I)
        self.assertTrue(any(hinglish.search(q) for q in positive))
        self.assertTrue(any(hinglish.search(q) for q in negative))

    @unittest.skipUnless(HAVE_YAML, "PyYAML not installed")
    def test_continuity_fixture_is_valid(self):
        files = EVALS / "continuity-across-sessions" / "files" / "docs" / "product-studio"
        for kind, name in (("product-dna", "product-dna.yaml"), ("design-tokens", "design-tokens.json")):
            with self.subTest(kind=kind):
                rc, out = script("validate_artifacts.py", kind, files / name)
                self.assertEqual(rc, 0, out)
        rc, out = script("contrast_check.py", "tokens", files / "design-tokens.json")
        self.assertEqual(rc, 0, out)

    @unittest.skipUnless(have("bash"), "bash not available")
    def test_file_cases_scaffold_into_a_clean_directory(self):
        cases = sorted(p for p in EVALS.iterdir() if (p / "place-files.sh").is_file())
        self.assertTrue(cases)
        for case in cases:
            with self.subTest(case=case.name):
                work = self.tmp / case.name
                work.mkdir()
                rc, out = run(["bash", case / "place-files.sh"], cwd=work)
                self.assertEqual(rc, 0, out)
                listed = (case / "prompt.md").read_text(encoding="utf-8").strip().splitlines()[-1]
                self.assertTrue(listed.startswith("Input files:"))
                for name in listed.removeprefix("Input files:").split(","):
                    self.assertTrue((work / name.strip()).is_file(), name)


if __name__ == "__main__":
    unittest.main()
