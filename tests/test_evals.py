"""Every skill ships test cases in skill-creator's case-folder format. Check they are well formed."""
import re
import unittest

import yaml

from _helpers import SKILLS

NAME_RE = re.compile(r"^[a-z][a-z0-9-]*$")
RESERVED = {"results", "mocks", "node_modules", "files", "true", "false", "null"}
PROMPT_KEYS = {"tags", "max_turns", "timeout_seconds", "allowed_tools"}


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"\A---\n(.*?)\n---\n(.*)\Z", text, re.S)
    assert m, f"{path}: no settings block"
    return yaml.safe_load(m.group(1)), m.group(2).strip()


class EvalFormat(unittest.TestCase):
    def cases(self):
        for skill in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
            for d in sorted((skill / "evals").glob("*/")) if (skill / "evals").exists() else []:
                yield skill.name, d

    def test_every_skill_has_at_least_two_cases(self):
        for skill in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
            n = len([d for d in (skill / "evals").iterdir() if d.is_dir()]) if (skill / "evals").exists() else 0
            self.assertGreaterEqual(n, 2, f"{skill.name} has {n} eval case(s)")

    def test_case_folders_are_well_formed(self):
        count = 0
        for skill, d in self.cases():
            count += 1
            with self.subTest(case=f"{skill}/{d.name}"):
                self.assertRegex(d.name, NAME_RE)
                self.assertNotIn(d.name, RESERVED)
                settings, prompt = frontmatter(d / "prompt.md")
                self.assertTrue(set(settings) <= PROMPT_KEYS, f"unknown prompt.md keys {set(settings) - PROMPT_KEYS}")
                self.assertTrue(prompt, "empty prompt")
                case = yaml.safe_load((d / "case.yaml").read_text(encoding="utf-8"))
                self.assertEqual(case["schema_version"], "1.1")
                self.assertEqual(case["name"], d.name)
                self.assertTrue(str(case["expected_outcome"]).strip())
                graders = sorted((d / "graders").glob("*.md"))
                self.assertGreaterEqual(len(graders), 1)
                for i, g in enumerate(graders, 1):
                    self.assertRegex(g.name, r"^\d\d-[a-z0-9-]+\.md$")
                    meta, body = frontmatter(g)
                    self.assertEqual(meta, {"type": "llm", "focus": "trace", "weight": 1})
                    self.assertTrue(body)
                files = d / "files"
                if files.exists():
                    self.assertTrue((d / "place-files.sh").exists())
                    self.assertEqual(case["context"]["scaffold_script"], "place-files.sh")
                    last = prompt.splitlines()[-1]
                    self.assertTrue(last.startswith("Input files:"), "prompt must end with an Input files line")
                    for name in (n.strip() for n in last.split(":", 1)[1].split(",")):
                        self.assertTrue((files / name).exists(), f"input file {name} missing")
        self.assertGreaterEqual(count, 38)


if __name__ == "__main__":
    unittest.main()
