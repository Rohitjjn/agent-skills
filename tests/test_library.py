"""Tests for the library layer: registry, attribution, plugin manifests, MCP server and installer."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from _helpers import ROOT, SKILLS, can_import, have, load_module, py, run

SERVER = ROOT / "plugin" / "mcp_server.py"
INSTALL = ROOT / "cli" / "install.py"
SKILL_DIRS = sorted(p for p in SKILLS.iterdir() if (p / "SKILL.md").is_file())
RESERVED_MARKETPLACE_NAMES = {
    "claude-code-marketplace", "claude-code-plugins", "claude-plugins-official", "claude-plugins-community", "claude-community",
    "anthropic-marketplace", "anthropic-plugins", "agent-skills", "anthropic-agent-skills", "knowledge-work-plugins", "life-sciences",
    "claude-for-legal", "claude-for-financial-services", "financial-services-plugins", "healthcare",
}


def load_json(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


class Registry(unittest.TestCase):
    def test_registry_is_up_to_date(self):
        rc, out = py(ROOT / "scripts" / "build_registry.py", "--check")
        self.assertEqual(rc, 0, out)

    def test_registry_covers_every_skill(self):
        data = load_json("registry.json")
        self.assertEqual([s["name"] for s in data["skills"]], [p.name for p in SKILL_DIRS])
        for entry in data["skills"]:
            with self.subTest(skill=entry["name"]):
                self.assertTrue(entry["description"] and entry["tags"] and entry["triggers"])
                self.assertLessEqual(len(entry["description"]), 400)
                self.assertTrue((ROOT / entry["path"] / "SKILL.md").is_file())

    @unittest.skipUnless(can_import("yaml"), "PyYAML not installed")
    def test_stdlib_parser_agrees_with_pyyaml(self):
        import yaml

        builder = load_module(ROOT / "scripts" / "build_registry.py", "rb_build_registry")
        for folder in SKILL_DIRS:
            text = (folder / "SKILL.md").read_text(encoding="utf-8")
            expected = yaml.safe_load(re.match(r"\A---\n(.*?)\n---\n", text, re.S).group(1))
            parsed = builder.parse_frontmatter(text)
            for key in ("name", "description", "license", "metadata"):
                with self.subTest(skill=folder.name, key=key):
                    a, b = expected.get(key), parsed.get(key)
                    self.assertEqual(a.strip() if isinstance(a, str) else a, b.strip() if isinstance(b, str) else b)

    def test_missing_metadata_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / "skills" / "bare"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text("---\nname: bare\ndescription: A skill without metadata.\n---\nBody\n", encoding="utf-8")
            rc, out = py(ROOT / "scripts" / "build_registry.py", "--root", tmp)
            self.assertEqual(rc, 1, out)
            self.assertIn("metadata.tags", out)


class Attribution(unittest.TestCase):
    def test_upstream_modified_files_carry_a_notice(self):
        manifest = load_json("scripts/upstream_manifest.json")
        for skill, info in manifest["skills"].items():
            for rel in info["modified_files"]:
                with self.subTest(file=f"{skill}/{rel}"):
                    self.assertIn(manifest["notice"], (SKILLS / skill / rel).read_text(encoding="utf-8"))

    def test_authorship_is_recorded_honestly(self):
        manifest = load_json("scripts/upstream_manifest.json")["skills"]
        for entry in load_json("registry.json")["skills"]:
            with self.subTest(skill=entry["name"]):
                if entry["name"] in manifest:
                    self.assertIn("anthropics/skills", entry["based_on"])
                    expected = "upstream" if manifest[entry["name"]]["status"] == "tests-added" else "upgraded"
                    self.assertEqual(entry["origin"], expected)
                else:
                    self.assertEqual((entry["origin"], entry["author"]), ("original", "Rohit Badetia"))

    def test_every_skill_keeps_a_licence_or_says_why_not(self):
        for folder in SKILL_DIRS:
            with self.subTest(skill=folder.name):
                if folder.name != "doc-coauthoring":
                    self.assertTrue((folder / "LICENSE.txt").is_file())
        credits = (ROOT / "CREDITS.md").read_text(encoding="utf-8")
        self.assertIn("doc-coauthoring", credits)
        for folder in SKILL_DIRS:
            self.assertIn(f"`{folder.name}`", credits)


class Manifests(unittest.TestCase):
    def test_marketplace_and_plugin(self):
        market = load_json(".claude-plugin/marketplace.json")
        plugin = load_json(".claude-plugin/plugin.json")
        self.assertNotIn(market["name"], RESERVED_MARKETPLACE_NAMES)
        self.assertEqual([p["name"] for p in market["plugins"]], [plugin["name"]])
        self.assertEqual(market["plugins"][0]["skills"], [f"./skills/{p.name}" for p in SKILL_DIRS])
        server = plugin["mcpServers"]["rohit-skills"]
        self.assertEqual(server["args"], ["${CLAUDE_PLUGIN_ROOT}/plugin/mcp_server.py"])

    def test_project_config_gemini_extension_and_examples(self):
        self.assertEqual(load_json(".mcp.json")["mcpServers"]["rohit-skills"]["args"], ["plugin/mcp_server.py"])
        extension = load_json("gemini-extension.json")
        self.assertEqual(extension["name"], "rohit-agent-skills")
        self.assertEqual(extension["mcpServers"]["rohit-skills"]["args"], ["${extensionPath}${/}plugin${/}mcp_server.py"])
        for path in sorted((ROOT / "plugin" / "examples").glob("*.json")):
            with self.subTest(example=path.name):
                self.assertIn("mcp_server.py", path.read_text(encoding="utf-8"))
                json.loads(path.read_text(encoding="utf-8"))

    def test_seo_metadata_fits_github_limits(self):
        text = (ROOT / "GITHUB_SEO_METADATA.txt").read_text(encoding="utf-8")
        description = re.search(r"REPOSITORY DESCRIPTION.*?\n(.+)\n", text).group(1).strip()
        self.assertLessEqual(len(description), 350)
        topics = re.search(r"TOPICS.*?\n(.+)\n", text).group(1).split()
        self.assertEqual(len(topics), 20)
        self.assertEqual(len(set(topics)), 20)
        for topic in topics:
            self.assertRegex(topic, r"^[a-z0-9][a-z0-9-]{0,49}$")


class McpServer(unittest.TestCase):
    META = {"io.modelcontextprotocol/protocolVersion": "2026-07-28", "io.modelcontextprotocol/clientCapabilities": {}}

    def talk(self, messages: list, raw: str = "") -> list:
        data = "".join(json.dumps(m) + "\n" for m in messages) + raw
        done = subprocess.run([sys.executable, str(SERVER)], input=data.encode("utf-8"), capture_output=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr.decode())
        return [json.loads(line) for line in done.stdout.decode("utf-8").splitlines()]

    def call(self, name: str, arguments: dict) -> tuple[bool, str]:
        reply = self.talk([{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": name, "arguments": arguments}}])[0]
        return reply["result"]["isError"], reply["result"]["content"][0]["text"]

    def test_legacy_handshake(self):
        replies = self.talk([
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "1"}}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 3, "method": "ping"},
        ])
        self.assertEqual(len(replies), 3, "a notification must not be answered")
        self.assertEqual(replies[0]["result"]["protocolVersion"], "2025-06-18")
        self.assertEqual([t["name"] for t in replies[1]["result"]["tools"]], ["list_skills", "match_skills", "load_skill"])
        self.assertEqual(replies[2]["result"], {})

    def test_unknown_requested_version_negotiates_down(self):
        reply = self.talk([{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "1999-01-01"}}])[0]
        self.assertEqual(reply["result"]["protocolVersion"], "2025-11-25")

    def test_stateless_2026_requests(self):
        replies = self.talk([
            {"jsonrpc": "2.0", "id": 1, "method": "server/discover", "params": {"_meta": self.META}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"_meta": self.META, "name": "list_skills", "arguments": {"tag": "pdf"}}},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/list", "params": {"_meta": {**self.META, "io.modelcontextprotocol/protocolVersion": "2030-01-01"}}},
        ])
        self.assertIn("2026-07-28", replies[0]["result"]["supportedVersions"])
        self.assertEqual(replies[0]["result"]["resultType"], "complete")
        self.assertEqual(replies[1]["result"]["resultType"], "complete")
        self.assertEqual(replies[2]["error"]["code"], -32022)
        self.assertEqual(replies[2]["error"]["data"]["requested"], "2030-01-01")

    def test_protocol_errors(self):
        replies = self.talk([
            {"jsonrpc": "2.0", "id": 1, "method": "nope"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "delete_everything"}},
            {"id": 3, "method": "tools/list"},
        ], raw="{broken\n")
        self.assertEqual([r["error"]["code"] for r in replies], [-32601, -32602, -32600, -32700])

    def test_tools(self):
        error, text = self.call("match_skills", {"task_description": "merge two PDF files"})
        self.assertFalse(error)
        self.assertEqual(json.loads(text)["matches"][0]["name"], "pdf")
        self.assertEqual(json.loads(self.call("match_skills", {"task_description": "what is 18 percent of 4250"})[1])["matches"], [])
        error, text = self.call("load_skill", {"skill_name": "pdf"})
        self.assertFalse(error)
        self.assertIn("name: pdf", text)
        self.assertIn("scripts/", text)
        self.assertNotIn("evals/", text)
        for bad, expected in (({"skill_name": "pdff"}, "Did you mean"), ({"skill_name": "pdf", "file": "../../README.md"}, "not a file inside"),
                              ({"skill_name": "pdf", "file": "/etc/hostname"}, "not a file inside"), ({"skill_name": 5}, "non-empty")):
            with self.subTest(arguments=bad):
                error, text = self.call("load_skill", bad)
                self.assertTrue(error)
                self.assertIn(expected, text)
        self.assertTrue(self.call("list_skills", {"tag": "no-such-tag"})[0])
        self.assertTrue(self.call("match_skills", {"task_description": "x", "limit": 99})[0])


class Installer(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)

    def cli(self, *args):
        return py(INSTALL, *args)

    def test_list(self):
        rc, out = self.cli("--list")
        self.assertEqual(rc, 0, out)
        self.assertIn(f"{len(SKILL_DIRS)} skill(s)", out)

    def test_install_every_agent_without_evals(self):
        rc, out = self.cli("--agent", "all", "--project", self.tmp)
        self.assertEqual(rc, 0, out)
        for folder in (".claude", ".gemini", ".opencode", ".cursor"):
            with self.subTest(agent=folder):
                self.assertTrue((self.tmp / folder / "skills" / "pdf" / "SKILL.md").is_file())
        self.assertTrue((self.tmp / ".cursor" / "rules" / "skill-router.mdc").is_file())
        self.assertEqual(list(self.tmp.rglob("evals")), [])

    def test_single_skill_gets_router_with_matching_registry(self):
        self.assertEqual(self.cli("--agent", "claude", "--skill", "pdf", "--project", self.tmp)[0], 0)
        skills = self.tmp / ".claude" / "skills"
        self.assertEqual(sorted(p.name for p in skills.iterdir()), ["pdf", "skill-router"])
        data = json.loads((skills / "skill-router" / "registry.json").read_text(encoding="utf-8"))
        self.assertEqual([s["path"] for s in data["skills"]], ["../pdf", "../skill-router"])

    def test_existing_folders_are_kept_and_foreign_folders_never_deleted(self):
        target = self.tmp / ".claude" / "skills"
        (target / "pdf").mkdir(parents=True)
        (target / "pdf" / "notes.txt").write_text("mine", encoding="utf-8")
        rc, out = self.cli("--skill", "pdf", "--project", self.tmp, "--force")
        self.assertEqual(rc, 0, out)
        self.assertIn("not a skill", out)
        self.assertEqual((target / "pdf" / "notes.txt").read_text(encoding="utf-8"), "mine")
        self.assertEqual(self.cli("--skill", "docx", "--project", self.tmp)[0], 0)
        (target / "docx" / "SKILL.md").write_text("edited", encoding="utf-8")
        self.cli("--skill", "docx", "--project", self.tmp)
        self.assertEqual((target / "docx" / "SKILL.md").read_text(encoding="utf-8"), "edited")
        self.cli("--skill", "docx", "--project", self.tmp, "--force")
        self.assertNotEqual((target / "docx" / "SKILL.md").read_text(encoding="utf-8"), "edited")

    def test_dry_run_and_bad_input(self):
        self.assertEqual(self.cli("--agent", "all", "--project", self.tmp, "--dry-run")[0], 0)
        self.assertEqual(list(self.tmp.iterdir()), [])
        rc, out = self.cli("--skill", "no-such-skill", "--project", self.tmp)
        self.assertNotEqual(rc, 0)
        self.assertIn("unknown skill", out)
        self.assertEqual(self.cli()[0], 2)

    def test_setup_mcp_merges_and_never_overwrites_bad_files(self):
        config = self.tmp / ".mcp.json"
        config.write_text(json.dumps({"mcpServers": {"other": {"command": "x"}}}), encoding="utf-8")
        (self.tmp / "opencode.json").write_text("// comments make this not JSON\n{}", encoding="utf-8")
        rc, out = self.cli("--setup-mcp", "--write", "--project", self.tmp)
        self.assertEqual(rc, 0, out)
        servers = json.loads(config.read_text(encoding="utf-8"))["mcpServers"]
        self.assertEqual(sorted(servers), ["other", "rohit-skills"])
        self.assertTrue((self.tmp / ".mcp.json.bak").is_file())
        self.assertIn("comments", (self.tmp / "opencode.json").read_text(encoding="utf-8"))
        self.assertIn("not changed", out)

    def test_export_zip_is_upload_ready(self):
        rc, out = self.cli("--export-zip", "creative-product-studio", "--out", self.tmp)
        self.assertEqual(rc, 0, out)
        names = zipfile.ZipFile(self.tmp / "creative-product-studio.zip").namelist()
        self.assertLessEqual(len(names), 200)
        self.assertIn("creative-product-studio/SKILL.md", names)
        self.assertFalse([n for n in names if "/evals/" in n])

    @unittest.skipUnless(have("sh"), "no POSIX shell")
    def test_install_sh_wrapper(self):
        rc, out = run(["sh", ROOT / "install.sh", "--list", "--tag", "pdf"])
        self.assertEqual(rc, 0, out)
        self.assertIn("pdf", out)


if __name__ == "__main__":
    unittest.main()
