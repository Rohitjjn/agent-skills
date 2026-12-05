"""Functional tests for slack-gif-creator, webapp-testing, algorithmic-art, mcp-builder and web-artifacts-builder."""
import asyncio
import json
import os
import socket
import subprocess
import sys
import tempfile
import textwrap
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from _helpers import FIXTURES, SKILLS, SLOW, can_import, have, have_chromium, load_module, py, run


def tmpdir():
    return Path(tempfile.mkdtemp())


def port_open(port):
    s = socket.socket()
    s.settimeout(0.5)
    try:
        s.connect(("127.0.0.1", port))
        return True
    except OSError:
        return False
    finally:
        s.close()


@unittest.skipUnless(can_import("PIL") and can_import("numpy"), "Pillow/numpy not installed")
class SlackGif(unittest.TestCase):
    SK = SKILLS / "slack-gif-creator"

    def setUp(self):
        sys.path.insert(0, str(self.SK))
        for m in [m for m in sys.modules if m == "core" or m.startswith("core.")]:
            del sys.modules[m]

    def tearDown(self):
        sys.path.remove(str(self.SK))

    def test_build_validate_and_preview(self):
        from core.easing import interpolate
        from core.frame_composer import create_gradient_background, draw_circle, draw_star, draw_text
        from core.gif_builder import GIFBuilder
        from core.validators import is_slack_ready, validate_gif

        d = tmpdir()
        b = GIFBuilder(width=128, height=128, fps=10)
        for i in range(12):
            f = create_gradient_background(128, 128, (240, 248, 255), (200, 220, 255))
            draw_circle(f, (64, int(interpolate(30, 98, i / 11, "ease_out_bounce"))), 18, fill_color=(220, 60, 60), outline_color=(120, 20, 20), outline_width=2)
            draw_star(f, (100, 28), 14, fill_color=(250, 200, 0))
            draw_text(f, "hi", (64, 10), color=(20, 20, 20), centered=True)
            b.add_frame(f)
        b.save(str(d / "t.gif"), num_colors=48, optimize_for_emoji=True, remove_duplicates=True)
        ok, info = validate_gif(str(d / "t.gif"), is_emoji=True, verbose=False)
        self.assertTrue(ok, info)
        self.assertTrue(is_slack_ready(str(d / "t.gif"), is_emoji=True, verbose=False))
        rc, out = py(self.SK / "scripts/preview_small.py", d / "t.gif", d / "sheet.png")
        self.assertEqual(rc, 0, out)
        from PIL import Image

        with Image.open(d / "sheet.png") as sheet:
            self.assertGreater(sheet.size[0], 800)

    def test_unknown_easing_name_raises_instead_of_going_linear(self):
        from core.easing import get_easing

        self.assertEqual(get_easing("ease_out_bounce").__name__, "ease_out_bounce")
        with self.assertRaises(ValueError):
            get_easing("ease_out_bouncy")

    def test_flashing_check(self):
        from PIL import Image

        from core.validators import check_flashing

        d = tmpdir()
        strobe = [Image.new("RGB", (64, 64), (0, 0, 0) if i % 2 == 0 else (255, 255, 255)) for i in range(20)]
        strobe[0].save(d / "strobe.gif", save_all=True, append_images=strobe[1:], duration=100, loop=0)
        calm = [Image.new("RGB", (64, 64), (200 + i, 210, 220)) for i in range(20)]
        calm[0].save(d / "calm.gif", save_all=True, append_images=calm[1:], duration=100, loop=0)
        self.assertFalse(check_flashing(str(d / "strobe.gif"))[0])
        self.assertTrue(check_flashing(str(d / "calm.gif"))[0])


class WithServer(unittest.TestCase):
    WS = SKILLS / "webapp-testing/scripts/with_server.py"

    def test_server_and_its_children_are_stopped(self):
        port = 8766
        rc, out = py(self.WS, "--server", f"cd {tempfile.gettempdir()} && {sys.executable} -m http.server {port}", "--port", str(port), "--",
                     sys.executable, "-c", f"import urllib.request;print(urllib.request.urlopen('http://localhost:{port}/').status)")
        self.assertEqual(rc, 0, out)
        self.assertIn("200", out)
        self.assertFalse(port_open(port), "the server was left running (orphaned child process)")

    def test_exit_code_of_the_command_is_returned(self):
        port = 8768
        rc, _ = py(self.WS, "--server", f"{sys.executable} -m http.server {port}", "--port", str(port), "--", sys.executable, "-c", "import sys; sys.exit(7)")
        self.assertEqual(rc, 7)

    def test_a_server_that_dies_is_reported_at_once_with_its_output(self):
        import time

        t = time.time()
        rc, out = py(self.WS, "--server", "echo boom >&2; exit 3", "--port", "8767", "--", "true")
        self.assertEqual(rc, 1)
        self.assertIn("boom", out)
        self.assertLess(time.time() - t, 10)


@unittest.skipUnless(have_chromium(), "Playwright + Chromium not available")
class Browser(unittest.TestCase):
    WT = SKILLS / "webapp-testing"

    def test_screenshot_matrix_passes_a_clean_page(self):
        d = tmpdir()
        rc, out = py(self.WT / "scripts/screenshot_matrix.py", FIXTURES / "design/distinct.html", "--out", d, "--widths", "360", "1280", "--schemes", "light", "dark", "--ignore", "fonts")
        self.assertEqual(rc, 0, out)
        self.assertEqual(len(list(d.glob("*.png"))), 4)

    def test_screenshot_matrix_finds_overflow_and_missing_alt(self):
        d = tmpdir()
        page = d / "wide.html"
        page.write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>t</title></head>'
                        '<body><div id="banner" class="hero" style="width:900px;height:40px">wide</div><img src="data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw=="></body></html>', encoding="utf-8")
        rc, out = py(self.WT / "scripts/screenshot_matrix.py", page, "--out", d / "shots", "--widths", "360")
        self.assertEqual(rc, 1)
        self.assertIn("horizontal scroll at 360px", out)
        self.assertIn("#banner", out)
        self.assertIn("without alt", out)

    def test_examples_run_against_a_local_page(self):
        d = tmpdir()
        page = d / "form.html"
        page.write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Form</title></head><body>'
                        '<button type="button" onclick="document.getElementById(\'f\').hidden=false">Click Me</button>'
                        '<form id="f" hidden onsubmit="event.preventDefault();out.textContent=\'Thanks, \'+name.value">'
                        '<label for="name">Name</label><input id="name"><label for="email">Email</label><input id="email" type="email">'
                        '<button type="submit">Submit</button></form><p id="out"></p></body></html>', encoding="utf-8")
        env = {"OUTPUT_DIR": str(d)}
        rc, out = py(self.WT / "examples/static_html_automation.py", page, cwd=d, env=env)
        self.assertEqual(rc, 0, out)
        rc, out = py(self.WT / "examples/element_discovery.py", page.as_uri(), cwd=d)
        self.assertEqual(rc, 0, out)
        self.assertIn('button "Click Me"', out)
        rc, out = py(self.WT / "examples/console_logging.py", page.as_uri(), cwd=d, env=env)
        self.assertEqual(rc, 0, out)
        self.assertTrue((d / "console.log").exists())


@unittest.skipUnless(have_chromium() and have("npm"), "Playwright/Chromium or npm not available")
class GenerativeArtViewer(unittest.TestCase):
    def test_template_passes_the_determinism_and_export_checks(self):
        d = tmpdir()
        (d / "package.json").write_text("{}", encoding="utf-8")
        rc, out = run(["npm", "install", "p5@1.11.13", "--no-audit", "--no-fund"], cwd=d, timeout=240)
        p5 = d / "node_modules/p5/lib/p5.min.js"
        if rc != 0 or not p5.exists():
            self.skipTest("could not install p5 from npm (no network?)")
        rc, out = py(SKILLS / "algorithmic-art/scripts/check_viewer.py", SKILLS / "algorithmic-art/templates/viewer.html", "--p5", p5, "--json")
        self.assertEqual(rc, 0, out)
        checks = {c["check"]: c["ok"] for c in json.loads(out)["checks"]}
        for name in ("no console or page errors", "canvas is not blank", "different seeds differ", "same seed repeats after reload", "Download PNG works"):
            self.assertTrue(checks.get(name), name)


# ---------------------------------------------------------------------------------------------- mcp-builder
MOCK_API = textwrap.dedent('''
    import json, sys
    from http.server import BaseHTTPRequestHandler, HTTPServer
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            last = body["messages"][-1]
            done = isinstance(last["content"], list) and any(b.get("type") == "tool_result" for b in last["content"])
            content = [{"type": "text", "text": "<summary>ok</summary><feedback>clear</feedback><response>42</response>"}] if done else [{"type": "tool_use", "id": "toolu_1", "name": "add", "input": {"a": 2, "b": 40}}]
            out = json.dumps({"id": "m", "type": "message", "role": "assistant", "model": body["model"], "content": content, "stop_reason": "end_turn" if done else "tool_use", "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1}}).encode()
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)
    HTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
''')
SERVER_V1 = 'from mcp.server.fastmcp import FastMCP\nmcp = FastMCP("demo")\n@mcp.tool()\ndef add(a: int, b: int) -> int:\n    """Add two integers."""\n    return a + b\nmcp.run()\n'
SERVER_V2 = 'from mcp.server.mcpserver import MCPServer\nmcp = MCPServer("demo")\n@mcp.tool()\ndef add(a: int, b: int) -> int:\n    """Add two integers."""\n    return a + b\nmcp.run()\n'
EVAL_XML = "<evaluation><qa_pair><question>What is 2 plus 40? Use the add tool.</question><answer>42</answer></qa_pair></evaluation>"


class McpBuilder(unittest.TestCase):
    """Point MCP_PYTHON_V1 / MCP_PYTHON_V2 at interpreters that have mcp 1.x / 2.x and anthropic installed."""

    SC = SKILLS / "mcp-builder" / "scripts"

    def interpreters(self):
        found = {k: os.environ.get(f"MCP_PYTHON_{k}") for k in ("V1", "V2")}
        return {k: v for k, v in found.items() if v and Path(v).exists()}

    def test_connections_and_evaluation_work_on_both_sdk_lines(self):
        interps = self.interpreters()
        if not interps:
            self.skipTest("set MCP_PYTHON_V1 and/or MCP_PYTHON_V2 to interpreters with the mcp and anthropic packages")
        d = tmpdir()
        (d / "mock.py").write_text(MOCK_API, encoding="utf-8")
        (d / "eval.xml").write_text(EVAL_XML, encoding="utf-8")
        (d / "client.py").write_text(textwrap.dedent(f'''
            import asyncio, sys
            sys.path.insert(0, {str(self.SC)!r})
            from connections import create_connection
            async def main():
                async with create_connection("stdio", command=sys.executable, args=[sys.argv[1]]) as conn:
                    tools = await conn.list_tools()
                    res = await conn.call_tool("add", {{"a": 2, "b": 40}})
                    print("TOOLS", [t["name"] for t in tools], "RESULT", res)
            asyncio.run(main())
        '''), encoding="utf-8")
        port = 8793
        mock = subprocess.Popen([sys.executable, str(d / "mock.py"), str(port)])
        try:
            for _ in range(40):
                if port_open(port):
                    break
                import time

                time.sleep(0.1)
            for key, interp in interps.items():
                server = d / f"server_{key}.py"
                server.write_text(SERVER_V1 if key == "V1" else SERVER_V2, encoding="utf-8")
                with self.subTest(sdk=key):
                    rc, out = run([interp, d / "client.py", server])
                    self.assertEqual(rc, 0, out)
                    self.assertIn("'add'", out)
                    self.assertIn("42", out)
                    env = {"ANTHROPIC_API_KEY": "dummy", "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{port}"}
                    for order in (["eval.xml", "-t", "stdio", "-c", interp, "-a", str(server)], ["-t", "stdio", "-c", interp, "-a", str(server), "eval.xml"]):
                        rc, out = run([interp, self.SC / "evaluation.py", *order], cwd=d, env=env)
                        self.assertEqual(rc, 0, out)
                        self.assertIn("1/1 (100.0%)", out, f"argument order {order[0]}")
        finally:
            mock.terminate()
            mock.wait()

    def test_default_model_is_not_retired(self):
        text = (self.SC / "evaluation.py").read_text(encoding="utf-8")
        self.assertNotIn("claude-3", text)
        self.assertIn("claude-sonnet-5-5", text)


@unittest.skipUnless(SLOW and have("npm") and have("node") and have_chromium(), "set RUN_SLOW=1 (needs node, npm and network) to build a real artifact")
class WebArtifactsBuilder(unittest.TestCase):
    SC = SKILLS / "web-artifacts-builder" / "scripts"

    def test_init_theme_bundle_and_run(self):
        d = tmpdir()
        env = {"CI": "1"}
        rc, out = run(["bash", self.SC / "init-artifact.sh", "demo"], cwd=d, timeout=280, env=env)
        self.assertEqual(rc, 0, out[-800:])
        proj = d / "demo"
        (proj / "src/App.tsx").write_text('import { useState } from "react";\nimport { Button } from "@/components/ui/button";\nexport default function App() {\n  const [n, setN] = useState(0);\n  return (<main className="p-8"><p data-testid="count">Count: {n}</p><Button onClick={() => setN(n + 1)}>Add one</Button></main>);\n}\n', encoding="utf-8")
        rc, spec = py(SKILLS / "theme-factory/scripts/make_theme.py", "--example")
        (d / "spec.json").write_text(spec, encoding="utf-8")
        self.assertEqual(py(SKILLS / "theme-factory/scripts/make_theme.py", d / "spec.json", "--out", d / "theme")[0], 0)
        rc, out = py(self.SC / "apply_theme.py", d / "theme/theme.json", cwd=proj)
        self.assertEqual(rc, 0, out)
        rc, out = run(["bash", self.SC / "bundle-artifact.sh"], cwd=proj, timeout=280, env=env)
        self.assertEqual(rc, 0, out[-800:])
        bundle = proj / "bundle.html"
        self.assertTrue(bundle.exists())
        from playwright.sync_api import sync_playwright

        errors = []
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            page = b.new_page()
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.goto(bundle.as_uri())
            page.wait_for_selector("[data-testid=count]")
            page.click("text=Add one")
            self.assertEqual(page.inner_text("[data-testid=count]"), "Count: 1")
            self.assertEqual(page.evaluate("getComputedStyle(document.body).backgroundColor"), "rgb(233, 239, 230)")
            b.close()
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
