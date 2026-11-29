import unittest
from io import BytesIO
from unittest.mock import patch

from docx import Document
import pymupdf
import pytesseract

from resume_processor import ResumeProcessingError, process_resume


def make_docx() -> bytes:
    document = Document()
    document.add_paragraph(
        "Software Engineer with 6+ years of experience in backend testing."
    )
    document.add_paragraph(
        "Bengaluru. Led a team, increased reliability by 35%, portfolio available."
    )
    output = BytesIO()
    document.save(output)
    return output.getvalue()


def make_blank_pdf() -> bytes:
    document = pymupdf.open()
    document.new_page()
    output = document.tobytes()
    document.close()
    return output


def make_text_pdf() -> bytes:
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text(
        (72, 72),
        "Software Engineer with 6 years of experience in Bengaluru.",
    )
    output = document.tobytes()
    document.close()
    return output


class ResumeProcessorTests(unittest.TestCase):
    def test_docx_text_is_extracted_and_profile_fields_are_detected(self):
        profile = process_resume("resume.docx", make_docx())

        self.assertIn("Software Engineer", profile.text)
        self.assertEqual(profile.role, "Software engineering")
        self.assertEqual(profile.years_experience, 6)
        self.assertEqual(profile.location, "Bengaluru")
        self.assertIn("Backend", profile.skills)
        self.assertEqual(
            profile.evidence,
            frozenset({"portfolio", "metrics", "leadership"}),
        )
        self.assertEqual(profile.ocr_pages, 0)

    def test_non_it_role_is_detected_from_resume(self):
        document = Document()
        document.add_paragraph(
            "Registered nurse with 5 years of experience in patient care."
        )
        output = BytesIO()
        document.save(output)

        profile = process_resume("nurse.docx", output.getvalue())

        self.assertEqual(profile.role, "Healthcare")
        self.assertIn("Patient care", profile.skills)

    @patch("resume_processor.pytesseract.image_to_string")
    def test_text_pdf_is_extracted_without_running_ocr(self, ocr):
        profile = process_resume("resume.pdf", make_text_pdf())

        ocr.assert_not_called()
        self.assertEqual(profile.role, "Software engineering")
        self.assertEqual(profile.years_experience, 6)
        self.assertEqual(profile.ocr_pages, 0)
        self.assertEqual(profile.source_format, "PDF")

    @patch(
        "resume_processor.pytesseract.image_to_string",
        return_value="Product Manager with 5 years of experience in Bengaluru.",
    )
    def test_scanned_pdf_uses_ocr_and_analyzes_the_result(self, ocr):
        profile = process_resume("scan.pdf", make_blank_pdf())

        ocr.assert_called_once()
        self.assertEqual(profile.ocr_pages, 1)
        self.assertEqual(profile.role, "Product management")
        self.assertEqual(profile.years_experience, 5)
        self.assertEqual(profile.location, "Bengaluru")

    @patch(
        "resume_processor.pytesseract.image_to_string",
        side_effect=pytesseract.TesseractNotFoundError(),
    )
    def test_scanned_pdf_reports_missing_local_ocr_engine(self, _ocr):
        with self.assertRaisesRegex(ResumeProcessingError, "Install Tesseract"):
            process_resume("scan.pdf", make_blank_pdf())

    def test_invalid_docx_and_unsupported_file_types_are_rejected(self):
        with self.assertRaisesRegex(ResumeProcessingError, "valid DOCX"):
            process_resume("resume.docx", b"not a docx")
        with self.assertRaisesRegex(ResumeProcessingError, "PDF or DOCX"):
            process_resume("resume.txt", b"resume text")


if __name__ == "__main__":
    unittest.main()
