"""Things that are duplicated on purpose must stay identical; indexes must match their sources."""
import filecmp
import json
import re
import unittest

from _helpers import ROOT, SKILLS, load_module


class Duplicates(unittest.TestCase):
    def same(self, *paths):
        first = paths[0]
        for other in paths[1:]:
            self.assertTrue(filecmp.cmp(first, other, shallow=False), f"{other} differs from {first}")

    def test_contrast_tool_copies(self):
        self.same(*(SKILLS / s / "scripts" / "contrast.py" for s in ("frontend-design", "theme-factory", "brand-guidelines")))

    def test_prose_tools_copies(self):
        self.same(SKILLS / "internal-comms/scripts/prose_lint.py", SKILLS / "doc-coauthoring/scripts/prose_lint.py")
        self.same(SKILLS / "internal-comms/references/plain-writing.md", SKILLS / "doc-coauthoring/references/plain-writing.md")

    def test_office_trees_identical(self):
        base = SKILLS / "docx/scripts/office"
        for s in ("pptx", "xlsx"):
            cmp = filecmp.dircmp(base, SKILLS / s / "scripts/office", ignore=["__pycache__"])
            self.assertEqual((cmp.left_only, cmp.right_only, cmp.diff_files), ([], [], []), f"docx vs {s} office/ trees differ")

    def test_color_predicates_agree(self):
        mt = load_module(SKILLS / "theme-factory/scripts/make_theme.py", "make_theme")
        sl = load_module(SKILLS / "frontend-design/scripts/slop_lint.py", "slop_lint")
        samples = ["#f4f1ea", "#faf9f5", "#d97757", "#c15f3c", "#0b0b0b", "#10b981", "#8b5cf6", "#1a2332", "#e9efe6", "#2f5d50", "#b3261e", "#6366f1"]
        for hx in samples:
            rgb = tuple(int(hx[i:i + 2], 16) for i in (1, 3, 5))
            h, l, s = mt._hls(hx)[0], mt._hls(hx)[1], mt._hls(hx)[2]
            with self.subTest(color=hx):
                self.assertEqual(sl.is_purple(rgb), 245 <= h <= 300 and s >= 0.35 and 0.25 <= l <= 0.8)
                self.assertEqual(sl.is_terracotta(rgb), 8 <= h <= 24 and s >= 0.4 and 0.38 <= l <= 0.65)
                self.assertEqual(sl.is_acid(rgb), s >= 0.75 and l >= 0.45 and (65 <= h <= 155 or h <= 18 or h >= 350))


class Indexes(unittest.TestCase):
    def test_theme_index_matches_theme_files_and_passes_contrast(self):
        contrast = load_module(SKILLS / "theme-factory/scripts/contrast.py", "contrast")
        data = json.loads((SKILLS / "theme-factory/themes/themes.json").read_text(encoding="utf-8"))["themes"]
        self.assertEqual(len(data), 10)
        for t in data:
            md = (SKILLS / "theme-factory/themes" / f"{t['slug']}.md").read_text(encoding="utf-8")
            pal = dict(re.findall(r"\*\*(.+?)\*\*: `(#[0-9a-fA-F]{6})`", md))
            with self.subTest(theme=t["slug"]):
                self.assertEqual(pal, t["palette"])
                self.assertGreaterEqual(contrast.ratio(t["roles"]["text"], t["roles"]["bg"]), 4.5)

    def test_brand_table_matches_computed_contrast(self):
        contrast = load_module(SKILLS / "brand-guidelines/scripts/contrast.py", "contrast")
        palette = json.loads((SKILLS / "brand-guidelines/assets/anthropic-brand.json").read_text(encoding="utf-8"))["colors"]
        names = {k.replace("_", " ").title(): v for k, v in palette.items()}
        text = (SKILLS / "brand-guidelines/SKILL.md").read_text(encoding="utf-8")
        rows = re.findall(r"^\| (\w[\w ]*) on (\w[\w ]*) \| ([\d.]+):1 \|", text, re.M)
        self.assertGreaterEqual(len(rows), 10)
        for fg, bg, shown in rows:
            self.assertAlmostEqual(float(shown), contrast.ratio(names[fg], names[bg]), places=2, msg=f"{fg} on {bg}")


if __name__ == "__main__":
    unittest.main()
