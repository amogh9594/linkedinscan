import unittest
from io import BytesIO
from pathlib import Path

from docx import Document
import pymupdf
from streamlit.testing.v1 import AppTest


def make_docx_resume() -> bytes:
    document = Document()
    document.add_paragraph(
        "Software Engineer with 6 years of experience in Bengaluru. "
        "Backend testing, portfolio, led a team, improved uptime by 20%."
    )
    output = BytesIO()
    document.save(output)
    return output.getvalue()


def make_text_pdf_resume() -> bytes:
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text(
        (72, 72),
        "Software Engineer with 6 years of experience in Bengaluru.",
    )
    output = document.tobytes()
    document.close()
    return output


class ResumeAppTests(unittest.TestCase):
    def test_resume_upload_prefills_fields_and_estimates(self):
        app = AppTest.from_file(Path(__file__).resolve().parents[1] / "app.py").run()
        self.assertFalse(app.exception)

        app.file_uploader[0].upload("resume.docx", make_docx_resume()).run()
        app.button[0].click().run()

        self.assertFalse(app.exception)
        self.assertIn("from the DOCX file", app.success[0].value)
        self.assertEqual(app.selectbox(key="role").value, "Software engineering")
        self.assertEqual(app.number_input(key="years_experience").value, 6)
        self.assertEqual(app.selectbox(key="location").value, "Bengaluru")
        self.assertEqual(set(app.multiselect(key="skills").value), {"Backend", "Testing"})

        app.selectbox(key="role").select("Data and analytics").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.multiselect(key="skills").value, [])
        app.selectbox(key="role").select("Software engineering").run()
        app.selectbox(key="role").select("Healthcare").run()
        self.assertIn("Medication administration", app.multiselect(key="skills").options)
        self.assertNotIn("Backend", app.multiselect(key="skills").options)

        app.form_submit_button[0].click().run()

        self.assertFalse(app.exception)
        self.assertTrue(app.metric)
        self.assertEqual(app.metric[0].label, "Estimated current range")

    def test_text_pdf_explains_that_ocr_was_not_needed(self):
        app = AppTest.from_file(Path(__file__).resolve().parents[1] / "app.py").run()

        app.file_uploader[0].upload("resume.pdf", make_text_pdf_resume()).run()
        app.button[0].click().run()

        self.assertFalse(app.exception)
        self.assertIn("already contains readable text", app.success[0].value)
        self.assertIn("OCR was not needed", app.success[0].value)

if __name__ == "__main__":
    unittest.main()
