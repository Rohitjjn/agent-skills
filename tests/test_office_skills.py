"""Functional tests for docx, xlsx, pptx and pdf: real files through the real scripts."""
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from _helpers import SKILLS, can_import, have, py

DOCX, XLSX, PPTX, PDF = (SKILLS / s for s in ("docx", "xlsx", "pptx", "pdf"))
needs_office = unittest.skipUnless(have("soffice"), "LibreOffice (soffice) not installed")


def tmpdir():
    return Path(tempfile.mkdtemp())


@unittest.skipUnless(can_import("docx"), "python-docx not installed")
class Docx(unittest.TestCase):
    def make(self, d):
        from docx import Document

        doc = Document()
        doc.add_heading("Quarterly report", 1)
        doc.add_paragraph("Revenue grew 12%.")
        doc.save(d / "a.docx")
        return d / "a.docx"

    def test_auto_repair_makes_a_python_docx_file_validate(self):
        d = tmpdir()
        f = self.make(d)
        rc, out = py(DOCX / "scripts/office/validate.py", f, "--auto-repair")
        self.assertEqual(rc, 0, out)
        self.assertEqual(py(DOCX / "scripts/office/validate.py", f)[0], 0)

    def test_comment_is_added_and_file_still_validates(self):
        d = tmpdir()
        f = self.make(d)
        py(DOCX / "scripts/office/validate.py", f, "--auto-repair")
        rc, out = py(DOCX / "scripts/comment.py", f, "Check this number", "-o", d / "c.docx")
        self.assertEqual(rc, 0, out)
        names = zipfile.ZipFile(d / "c.docx").namelist()
        self.assertIn("word/comments.xml", names)
        self.assertEqual(py(DOCX / "scripts/office/validate.py", d / "c.docx")[0], 0)

    @needs_office
    def test_converts_to_pdf(self):
        d = tmpdir()
        f = self.make(d)
        rc, out = py(DOCX / "scripts/office/soffice.py", "--headless", "--convert-to", "pdf", f, cwd=d, timeout=240)
        self.assertTrue((d / "a.pdf").exists(), out)

    @needs_office
    def test_accept_changes_removes_tracked_insertion(self):
        d = tmpdir()
        f = self.make(d)
        zin = zipfile.ZipFile(f)
        x = zin.read("word/document.xml").decode()
        x = x.replace("<w:t>Revenue grew 12%.</w:t></w:r>", '<w:t>Revenue grew </w:t></w:r><w:ins w:id="90" w:author="T" w:date="2026-01-01T00:00:00Z"><w:r><w:t>13%.</w:t></w:r></w:ins>')
        with zipfile.ZipFile(d / "tc.docx", "w", zipfile.ZIP_DEFLATED) as zout:
            for i in zin.infolist():
                zout.writestr(i, x if i.filename == "word/document.xml" else zin.read(i.filename))
        rc, out = py(DOCX / "scripts/accept_changes.py", d / "tc.docx", d / "ok.docx", timeout=240)
        self.assertEqual(rc, 0, out)
        y = zipfile.ZipFile(d / "ok.docx").read("word/document.xml").decode()
        self.assertNotIn("<w:ins ", y)
        self.assertIn("13%", y)


@unittest.skipUnless(can_import("openpyxl"), "openpyxl not installed")
@needs_office
class Xlsx(unittest.TestCase):
    def test_recalc_reports_formula_errors(self):
        import openpyxl

        d = tmpdir()
        wb = openpyxl.Workbook()
        ws = wb.active
        ws["A1"], ws["A2"], ws["A3"], ws["B1"] = 10, 32, "=SUM(A1:A2)", "=1/0"
        wb.save(d / "a.xlsx")
        rc, out = py(XLSX / "scripts/recalc.py", d / "a.xlsx", "60", timeout=240)
        report = json.loads(out)
        self.assertEqual(report["status"], "errors_found")
        self.assertEqual(report["error_summary"]["#DIV/0!"]["locations"], ["Sheet!B1"])
        self.assertEqual(openpyxl.load_workbook(d / "a.xlsx", data_only=True).active["A3"].value, 42)

    def test_clean_workbook_reports_success(self):
        import openpyxl

        d = tmpdir()
        wb = openpyxl.Workbook()
        wb.active["A1"], wb.active["A2"] = 2, "=A1*21"
        wb.save(d / "ok.xlsx")
        rc, out = py(XLSX / "scripts/recalc.py", d / "ok.xlsx", "60", timeout=240)
        self.assertEqual(json.loads(out)["status"], "success")


@unittest.skipUnless(can_import("pptx"), "python-pptx not installed")
class Pptx(unittest.TestCase):
    def make(self, d):
        from pptx import Presentation

        p = Presentation()
        for i in range(3):
            s = p.slides.add_slide(p.slide_layouts[1])
            s.shapes.title.text = f"Slide {i + 1}"
            s.placeholders[1].text = "Point one\nPoint two"
        p.save(d / "a.pptx")
        return d / "a.pptx"

    def test_validates_and_extracts_text(self):
        d = tmpdir()
        f = self.make(d)
        self.assertEqual(py(PPTX / "scripts/office/validate.py", f)[0], 0)
        rc, out = py(PPTX / "scripts/slide_text.py", f)
        self.assertIn("# Slide 2", out)
        self.assertIn("Point two", out)

    def test_add_slide_from_layout(self):
        from pptx import Presentation

        d = tmpdir()
        f = self.make(d)
        rc, out = py(PPTX / "scripts/add_slide.py", f, "slide1.xml", "-o", d / "b.pptx")
        self.assertEqual(rc, 0, out)
        self.assertEqual(len(Presentation(d / "b.pptx").slides), 4)
        self.assertEqual(py(PPTX / "scripts/office/validate.py", d / "b.pptx")[0], 0)

    def test_clean_is_a_no_op_on_a_healthy_deck(self):
        d = tmpdir()
        f = self.make(d)
        zipfile.ZipFile(f).extractall(d / "un")
        rc, out = py(PPTX / "scripts/clean.py", d / "un")
        self.assertEqual(rc, 0, out)

    @needs_office
    @unittest.skipUnless(have("pdftoppm"), "pdftoppm not installed")
    def test_thumbnail_grid(self):
        d = tmpdir()
        f = self.make(d)
        rc, out = py(PPTX / "scripts/thumbnail.py", f, d / "grid", timeout=300)
        self.assertEqual(rc, 0, out)
        self.assertTrue((d / "grid.jpg").exists())


@unittest.skipUnless(can_import("reportlab") and can_import("pypdf"), "reportlab/pypdf not installed")
class Pdf(unittest.TestCase):
    def form(self, d):
        from reportlab.pdfgen import canvas

        c = canvas.Canvas(str(d / "form.pdf"))
        c.drawString(72, 760, "Name:")
        c.acroForm.textfield(name="full_name", x=130, y=752, width=200, height=18)
        c.drawString(72, 720, "Agree:")
        c.acroForm.checkbox(name="agree", x=130, y=714, size=14)
        c.drawString(72, 690, "Plan:")
        c.acroForm.radio(name="plan", value="basic", x=130, y=684, size=12)
        c.acroForm.radio(name="plan", value="pro", x=190, y=684, size=12)
        c.save()
        return d / "form.pdf"

    def test_fillable_form_round_trip(self):
        from pypdf import PdfReader

        d = tmpdir()
        f = self.form(d)
        self.assertIn("fillable", py(PDF / "scripts/check_fillable_fields.py", f)[1].lower())
        rc, out = py(PDF / "scripts/extract_form_field_info.py", f, d / "fields.json")
        self.assertEqual(rc, 0, out)
        fields = json.loads((d / "fields.json").read_text(encoding="utf-8"))
        values = []
        for fl in fields:
            if fl["type"] == "text":
                values.append({"field_id": fl["field_id"], "page": fl["page"], "value": "Asha Rao"})
            elif fl["type"] == "checkbox":
                values.append({"field_id": fl["field_id"], "page": fl["page"], "value": fl["checked_value"]})
            elif fl["type"] == "radio_group":
                values.append({"field_id": fl["field_id"], "page": fl["page"], "value": fl["radio_options"][1]["value"]})
        (d / "vals.json").write_text(json.dumps(values), encoding="utf-8")
        rc, out = py(PDF / "scripts/fill_fillable_fields.py", f, d / "vals.json", d / "filled.pdf")
        self.assertEqual(rc, 0, out)
        got = {k: v.get("/V") for k, v in PdfReader(d / "filled.pdf").get_fields().items()}
        self.assertEqual(got["full_name"], "Asha Rao")
        self.assertEqual(got["plan"], "/pro")
        self.assertNotIn(got["agree"], (None, "/Off"))

    def test_images_are_written_even_when_the_output_directory_is_missing(self):
        d = tmpdir()
        f = self.form(d)
        rc, out = py(PDF / "scripts/convert_pdf_to_images.py", f, d / "not" / "yet" / "there")
        self.assertEqual(rc, 0, out)
        self.assertTrue((d / "not/yet/there/page_1.png").exists())

    def test_non_fillable_structure_extraction(self):
        from reportlab.pdfgen import canvas

        d = tmpdir()
        c = canvas.Canvas(str(d / "flat.pdf"))
        c.drawString(72, 760, "Full name:")
        c.line(72, 700, 540, 700)
        c.save()
        rc, out = py(PDF / "scripts/extract_form_structure.py", d / "flat.pdf", d / "structure.json")
        self.assertEqual(rc, 0, out)
        data = json.loads((d / "structure.json").read_text(encoding="utf-8"))
        words = [lab["text"] for lab in data["labels"]]
        self.assertEqual(words, ["Full", "name:"])  # the extractor reports words, not phrases
        self.assertEqual(len(data["lines"]), 1)


if __name__ == "__main__":
    unittest.main()
