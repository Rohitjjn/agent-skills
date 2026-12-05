"""Functional tests for the design, writing and theming tools."""
import colorsys
import json
import sys
import tempfile
import unittest
from pathlib import Path

from _helpers import FIXTURES, SKILLS, can_import, load_module, py

FD = SKILLS / "frontend-design" / "scripts"
TF = SKILLS / "theme-factory" / "scripts"


class Contrast(unittest.TestCase):
    mod = load_module(FD / "contrast.py", "contrast_fd")

    def test_known_ratios(self):
        self.assertAlmostEqual(self.mod.ratio("#000000", "#ffffff"), 21.0, places=1)
        self.assertGreaterEqual(self.mod.ratio("#767676", "#ffffff"), 4.5)
        self.assertLess(self.mod.ratio("#777777", "#ffffff"), 4.5)

    def test_suggestion_passes_and_keeps_hue(self):
        fix = self.mod.nearest_passing("#d97757", "#faf9f5", 4.5)
        self.assertGreaterEqual(self.mod.ratio(fix, "#faf9f5"), 4.5)
        r, g, b = (int(fix[i:i + 2], 16) / 255 for i in (1, 3, 5))
        hue = colorsys.rgb_to_hls(r, g, b)[0] * 360
        self.assertTrue(5 <= hue <= 25, f"hue drifted to {hue}")

    def test_cli_exit_codes(self):
        self.assertEqual(py(FD / "contrast.py", "#000", "#fff")[0], 0)
        self.assertEqual(py(FD / "contrast.py", "#d97757", "#faf9f5")[0], 1)
        self.assertEqual(py(FD / "contrast.py", "nope", "#fff")[0], 2)


class SlopLint(unittest.TestCase):
    def lint(self, fixture, *extra):
        rc, out = py(FD / "slop_lint.py", FIXTURES / "design" / fixture, "--json", *extra)
        return rc, json.loads(out)

    def test_generic_page_collects_tells_and_errors(self):
        rc, rep = self.lint("slop.html")
        codes = {f["code"] for f in rep["findings"]}
        self.assertEqual(rc, 1)
        self.assertGreaterEqual(rep["tells"], 12)
        for expected in ("T01", "T02", "C01", "C02", "C04", "C05", "C06", "L01", "L03", "L04", "W01", "W02", "A01", "A02", "A03", "A04", "A05", "A06"):
            self.assertIn(expected, codes)

    def test_distinct_page_is_clean(self):
        rc, rep = self.lint("distinct.html")
        self.assertEqual((rc, rep["tells"], rep["errors"]), (0, 0, 0), rep["findings"])

    def test_allow_silences_acknowledged_tells(self):
        _, rep = self.lint("slop.html")
        tells = ",".join(f["code"] for f in rep["findings"] if f["severity"] == "tell")
        _, rep2 = self.lint("slop.html", "--allow", tells)
        self.assertEqual(rep2["tells"], 0)

    def test_strict_fails_on_any_tell(self):
        rc, _ = py(FD / "slop_lint.py", FIXTURES / "design" / "slop.html", "--allow", "A01,A02,A03,A04,A05,A06", "--strict")
        self.assertEqual(rc, 1)

    def test_bundled_viewer_template_is_clean_but_for_the_system_font(self):
        rc, out = py(FD / "slop_lint.py", SKILLS / "algorithmic-art/templates/viewer.html", "--allow", "T01")
        self.assertEqual(rc, 0, out)


class MakeTheme(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        rc, out = py(TF / "make_theme.py", "--example")
        self.assertEqual(rc, 0)
        self.spec = json.loads(out)

    def write(self, spec):
        p = self.tmp / "spec.json"
        p.write_text(json.dumps(spec), encoding="utf-8")
        return p

    def test_example_validates_and_writes_all_outputs(self):
        rc, out = py(TF / "make_theme.py", self.write(self.spec), "--out", self.tmp / "theme")
        self.assertEqual(rc, 0, out)
        for name in ("theme.json", "tokens.css", "pptx-theme.json", "theme.md"):
            self.assertTrue((self.tmp / "theme" / name).exists(), name)
        theme = json.loads((self.tmp / "theme/theme.json").read_text(encoding="utf-8"))
        self.assertEqual(set(theme["ramps"]["accent"]), {"50", "100", "200", "300", "400", "500", "600", "700", "800", "900"})
        css = (self.tmp / "theme/tokens.css").read_text(encoding="utf-8")
        self.assertIn("--color-accent-text", css)
        self.assertIn("prefers-reduced-motion", css)
        pp = json.loads((self.tmp / "theme/pptx-theme.json").read_text(encoding="utf-8"))
        self.assertFalse(any(v.startswith("#") for v in pp["colors"].values()))

    def test_ramp_is_a_real_tonal_ramp(self):
        mt = load_module(TF / "make_theme.py", "make_theme_t")
        ramp = mt.ramp("#2f5d50")
        lums = [mt.to_oklch(ramp[k])[0] for k in ("50", "300", "500", "700", "900")]
        self.assertEqual(lums, sorted(lums, reverse=True))
        self.assertLess(mt.to_oklch(ramp["50"])[1], 0.05, "lightest step should be a pale tint, not saturated")

    def test_low_contrast_is_an_error_with_a_suggestion(self):
        bad = json.loads(json.dumps(self.spec))
        bad["roles"]["muted"] = "#aab8b2"
        rc, out = py(TF / "make_theme.py", self.write(bad), "--check")
        self.assertEqual(rc, 1)
        self.assertIn("try #", out)

    def test_default_font_and_preset_clone_warn(self):
        spec = json.loads(json.dumps(self.spec))
        spec["fonts"]["body"]["family"] = "Inter"
        spec["roles"].update({"bg": "#1a2332", "surface": "#222d40", "text": "#f1faee", "muted": "#c5d2d3", "accent": "#2d8b8b", "accent_text": "#0c1118"})
        rc, out = py(TF / "make_theme.py", self.write(spec), "--check")
        self.assertEqual(rc, 0, out)
        self.assertIn("common default", out)
        self.assertIn("Ocean Depths", out)

    def test_missing_fallback_is_an_error(self):
        spec = json.loads(json.dumps(self.spec))
        del spec["fonts"]["display"]["fallback"]
        self.assertEqual(py(TF / "make_theme.py", self.write(spec), "--check")[0], 1)


@unittest.skipUnless(can_import("pptx"), "python-pptx not installed")
class BrandPptx(unittest.TestCase):
    def test_fonts_and_contrast_are_fixed(self):
        from pptx import Presentation
        from pptx.dml.color import RGBColor
        from pptx.enum.shapes import MSO_SHAPE
        from pptx.util import Inches, Pt

        tmp = Path(tempfile.mkdtemp())
        prs = Presentation()
        s = prs.slides.add_slide(prs.slide_layouts[1])
        s.shapes.title.text = "Quarterly review"
        s.placeholders[1].text = "Revenue up"
        s2 = prs.slides.add_slide(prs.slide_layouts[6])
        s2.background.fill.solid()
        s2.background.fill.fore_color.rgb = RGBColor(0x14, 0x14, 0x13)
        run = s2.shapes.add_textbox(Inches(1), Inches(1), Inches(6), Inches(1)).text_frame.paragraphs[0].add_run()
        run.text, run.font.size = "dark on dark", Pt(28)
        run.font.color.rgb = RGBColor(0x22, 0x22, 0x22)
        box = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1), Inches(3), Inches(2), Inches(1))
        box.fill.solid()
        box.fill.fore_color.rgb = RGBColor(0x33, 0x66, 0x99)
        prs.save(tmp / "in.pptx")
        script = SKILLS / "brand-guidelines/scripts/apply_brand_pptx.py"
        rc, out = py(script, tmp / "in.pptx", tmp / "out.pptx", "--recolor-shapes")
        self.assertEqual(rc, 0, out)
        stats = json.loads(out.strip().splitlines()[-1])
        self.assertGreaterEqual(stats["color_fixes"], 1)
        self.assertEqual(stats["shapes_recolored"], 1)
        q = Presentation(tmp / "out.pptx")
        title = next(sh for sh in q.slides[0].shapes if sh.is_placeholder and sh.has_text_frame and sh.text_frame.text == "Quarterly review")
        self.assertEqual(title.text_frame.paragraphs[0].runs[0].font.name, "Poppins")
        body = next(sh for sh in q.slides[0].shapes if sh.has_text_frame and sh.text_frame.text == "Revenue up")
        self.assertEqual(body.text_frame.paragraphs[0].runs[0].font.name, "Lora")
        fixed = next(sh for sh in q.slides[1].shapes if sh.has_text_frame and sh.text_frame.text == "dark on dark")
        self.assertEqual(str(fixed.text_frame.paragraphs[0].runs[0].font.color.rgb), "FAF9F5")
        rc, _ = py(script, tmp / "in.pptx", tmp / "nope.pptx", "--dry-run")
        self.assertEqual(rc, 0)
        self.assertFalse((tmp / "nope.pptx").exists())
        rc, out = py(script, tmp / "in.pptx", tmp / "sys.pptx", "--fonts", "system")
        self.assertEqual(Presentation(tmp / "sys.pptx").slides[0].shapes.title.text_frame.paragraphs[0].runs[0].font.name, "Arial")


@unittest.skipUnless(can_import("PIL") and can_import("numpy"), "Pillow/numpy not installed")
class CanvasTools(unittest.TestCase):
    CD = SKILLS / "canvas-design" / "scripts"

    def test_ledger_flags_the_three_faults(self):
        tmp = Path(tempfile.mkdtemp())
        ledger = {"width": 1080, "height": 1350, "margin": 64, "elements": [
            {"name": "title", "x": 64, "y": 64, "w": 300, "h": 180},
            {"name": "photo", "x": 0, "y": 0, "w": 1080, "h": 600, "layer": "bleed"},
            {"name": "caption", "x": 300, "y": 200, "w": 200, "h": 40},
            {"name": "stamp", "x": 1000, "y": 1300, "w": 120, "h": 40},
            {"name": "ok", "x": 600, "y": 700, "w": 100, "h": 100}]}
        p = tmp / "ledger.json"
        p.write_text(json.dumps(ledger), encoding="utf-8")
        rc, out = py(self.CD / "layout_ledger.py", p)
        self.assertEqual(rc, 1)
        self.assertIn("title overlaps caption", out)
        self.assertIn("stamp: falls off the page", out)
        self.assertNotIn("photo", out)
        ledger["elements"] = [e for e in ledger["elements"] if e["name"] in ("title", "photo", "ok")]
        p.write_text(json.dumps(ledger), encoding="utf-8")
        self.assertEqual(py(self.CD / "layout_ledger.py", p)[0], 0)

    def test_text_box_measures_with_the_real_font(self):
        mod = load_module(self.CD / "layout_ledger.py", "layout_ledger")
        font = sorted((SKILLS / "canvas-design/canvas-fonts").glob("*.ttf"))[0]
        x, y, w, h = mod.text_box(str(font), 80, "TIDE", 64, 64)
        self.assertGreater(w, 100)
        self.assertGreater(h, 30)
        w2 = mod.text_box(str(font), 80, "TIDE\nLOW", 64, 64)[3]
        self.assertGreater(w2, h)

    def test_render_checker(self):
        from PIL import Image, ImageDraw

        tmp = Path(tempfile.mkdtemp())
        im = Image.new("RGB", (800, 1000), "#e9efe6")
        d = ImageDraw.Draw(im)
        d.rectangle([80, 120, 720, 400], fill="#2f5d50")
        d.ellipse([200, 500, 600, 900], fill="#b3261e")
        im.save(tmp / "clean.png")
        self.assertEqual(py(self.CD / "check_render.py", tmp / "clean.png")[0], 0)
        im = Image.new("RGB", (800, 1000), "#e9efe6")
        d = ImageDraw.Draw(im)
        for i, c in enumerate(["#ff0000", "#00ff00", "#0000ff", "#ffff00", "#ff00ff", "#00ffff", "#884400", "#004488", "#448800", "#880044"]):
            d.rectangle([60 + i * 5, 80 + i * 85, 300 + i * 5, 150 + i * 85], fill=c)
        d.rectangle([700, 300, 800, 500], fill="#222222")
        im.save(tmp / "faulty.png")
        rc, out = py(self.CD / "check_render.py", tmp / "faulty.png")
        self.assertEqual(rc, 1)
        self.assertIn("right margin", out)
        self.assertIn("colours carry weight", out)
        self.assertEqual(py(self.CD / "check_render.py", tmp / "faulty.png", "--bleed", "--max-colors", "12")[0], 0)


class ProseLint(unittest.TestCase):
    PL = SKILLS / "internal-comms" / "scripts" / "prose_lint.py"
    SLOP = ("I hope this email finds you well! We're thrilled to announce that we've leveraged cutting-edge tools to seamlessly "
            "streamline onboarding \u2014 and it's not just faster, it's a game-changer for the team! Moving forward, we will delve "
            "into robust, scalable, and flexible processes.\n\n- **Speed**: faster \u2014 much faster\n- **Quality**: better \u2014 always better\n"
            "- **Trust**: higher \u2014 measurably higher\n- **Cost**: lower \u2014 a lot lower\n\nWe will touch base. We will circle back. We will keep going.\n")
    CLEAN = "Onboarding now takes two days instead of five. Maya's team replaced the manual access checklist with a script that runs on the first morning.\n"

    def flags(self, text, *extra):
        tmp = Path(tempfile.mkdtemp()) / "t.md"
        tmp.write_text(text, encoding="utf-8")
        rc, out = py(self.PL, tmp, "--json", *extra)
        self.assertEqual(rc, 0, out)
        return {f["code"] for f in next(iter(json.loads(out).values()))}

    def test_machine_sounding_text_is_flagged(self):
        self.assertGreaterEqual(self.flags(self.SLOP), {"P01", "P02", "P03", "P04", "P06", "P07", "P10"})

    def test_plain_text_is_not(self):
        self.assertEqual(self.flags(self.CLEAN), set())

    def test_emoji_allowance(self):
        self.assertIn("P08", self.flags("\U0001F680 Mobile update\n"))
        self.assertNotIn("P08", self.flags("\U0001F680 Mobile update\n", "--max-emoji", "1"))

    def test_strict_exit_code(self):
        tmp = Path(tempfile.mkdtemp()) / "t.md"
        tmp.write_text(self.SLOP, encoding="utf-8")
        self.assertEqual(py(self.PL, tmp, "--strict")[0], 1)


class ShadcnTheme(unittest.TestCase):
    SCRIPT = SKILLS / "web-artifacts-builder/scripts/apply_theme.py"
    CSS = "@tailwind base;\n@layer base {\n  :root {\n    --background: 0 0% 100%;\n    --foreground: 0 0% 3.9%;\n    --radius: 0.5rem;\n  }\n  .dark {\n    --background: 0 0% 3.9%;\n  }\n}\n"

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        rc, out = py(TF / "make_theme.py", "--example")
        spec = json.loads(out)
        (self.tmp / "theme.json").write_text(json.dumps(spec), encoding="utf-8")
        (self.tmp / "index.css").write_text(self.CSS, encoding="utf-8")
        self.spec = spec

    def test_tokens_are_rewritten_and_idempotent(self):
        rc, out = py(self.SCRIPT, self.tmp / "theme.json", "--css", self.tmp / "index.css")
        self.assertEqual(rc, 0, out)
        first = (self.tmp / "index.css").read_text(encoding="utf-8")
        r, g, b = (int(self.spec["roles"]["bg"][i:i + 2], 16) / 255 for i in (1, 3, 5))
        h, l, s = colorsys.rgb_to_hls(r, g, b)
        self.assertIn(f"--background: {h * 360:.0f} {s * 100:.1f}% {l * 100:.1f}%;", first)
        self.assertIn("--radius: 4px;", first)
        self.assertIn('--font-display: "Gloock"', first)
        self.assertIn("--background: 0 0% 3.9%;", first, "the .dark block must be left alone without --dark")
        py(self.SCRIPT, self.tmp / "theme.json", "--css", self.tmp / "index.css")
        self.assertEqual((self.tmp / "index.css").read_text(encoding="utf-8"), first)

    def test_missing_root_block_is_an_error(self):
        (self.tmp / "bad.css").write_text("body { color: red; }\n", encoding="utf-8")
        self.assertEqual(py(self.SCRIPT, self.tmp / "theme.json", "--css", self.tmp / "bad.css")[0], 1)


if __name__ == "__main__":
    unittest.main()
