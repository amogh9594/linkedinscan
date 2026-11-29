"""Local resume text extraction and conservative field detection."""

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
import re
from zipfile import BadZipFile, ZipFile

from docx import Document
from PIL import Image
import pymupdf
import pytesseract

from estimator import EVIDENCE_UPLIFTS, ROLE_ANCHORS_LPA, skills_for_role


MAX_RESUME_BYTES = 10 * 1024 * 1024
MAX_PDF_PAGES = 20
MAX_DOCX_ENTRIES = 1000
MAX_DOCX_UNCOMPRESSED_BYTES = 25 * 1024 * 1024
MAX_EXTRACTED_CHARACTERS = 120_000
OCR_TEXT_THRESHOLD = 30

ROLE_KEYWORDS = {
    "Software engineering": (
        "software engineer",
        "software developer",
        "software development",
        "backend",
        "frontend",
        "front-end",
        "full stack",
        "full-stack",
        "programmer",
        "sde",
    ),
    "Data and analytics": (
        "data analyst",
        "data scientist",
        "data engineer",
        "business intelligence",
        "data analytics",
        "analytics",
        "machine learning",
    ),
    "Product management": (
        "product manager",
        "product owner",
        "product management",
        "product strategy",
    ),
    "Design and UX": (
        "ux designer",
        "ui designer",
        "user experience",
        "interaction design",
        "design systems",
    ),
    "Marketing": (
        "digital marketing",
        "growth marketing",
        "marketing",
        "seo",
        "content strategy",
        "campaign analytics",
    ),
    "Sales": (
        "account executive",
        "business development",
        "sales",
        "account manager",
        "pipeline management",
    ),
    "Finance": (
        "financial analyst",
        "financial modeling",
        "accountant",
        "finance",
        "accounting",
    ),
    "Human resources": (
        "human resources",
        "talent acquisition",
        "recruiter",
        "recruiting",
        "people analytics",
    ),
    "Operations": (
        "operations manager",
        "operations",
        "process improvement",
        "vendor management",
    ),
    "Healthcare": (
        "nurse",
        "physician",
        "doctor",
        "healthcare",
        "clinical",
        "medical practitioner",
        "pharmacist",
        "physiotherapist",
    ),
    "Education and training": (
        "teacher",
        "educator",
        "school principal",
        "lecturer",
        "professor",
        "instructional designer",
        "corporate trainer",
    ),
    "Legal": (
        "lawyer",
        "attorney",
        "legal counsel",
        "legal advisor",
        "advocate",
        "paralegal",
    ),
    "Core engineering": (
        "mechanical engineer",
        "civil engineer",
        "electrical engineer",
        "chemical engineer",
        "manufacturing engineer",
        "industrial engineer",
    ),
    "Architecture and construction": (
        "architect",
        "construction manager",
        "quantity surveyor",
        "site engineer",
        "interior architect",
    ),
    "Science and research": (
        "research scientist",
        "researcher",
        "laboratory technician",
        "lab technician",
        "scientist",
    ),
    "Media and communications": (
        "journalist",
        "communications specialist",
        "public relations",
        "video producer",
        "editor",
        "copywriter",
    ),
    "Customer support": (
        "customer support",
        "customer service",
        "technical support",
        "support specialist",
        "call center",
    ),
    "Hospitality and tourism": (
        "hospitality",
        "hotel manager",
        "chef",
        "tour guide",
        "travel consultant",
        "event coordinator",
    ),
    "Logistics and supply chain": (
        "logistics",
        "supply chain",
        "procurement",
        "warehouse manager",
        "transportation",
    ),
    "Public services": (
        "public administration",
        "civil servant",
        "government officer",
        "policy analyst",
        "public service",
    ),
    "Agriculture and environment": (
        "agriculture",
        "agronomist",
        "environmental scientist",
        "environmental consultant",
        "forester",
    ),
    "Skilled trades": (
        "electrician",
        "plumber",
        "welder",
        "carpenter",
        "hvac technician",
        "maintenance technician",
    ),
    "Banking and insurance": (
        "banking",
        "insurance",
        "underwriter",
        "claims adjuster",
        "credit analyst",
        "investment banker",
    ),
    "Retail": (
        "retail manager",
        "store manager",
        "merchandiser",
        "retail sales",
        "store operations",
    ),
    "Arts and entertainment": (
        "artist",
        "actor",
        "musician",
        "performer",
        "art director",
        "film producer",
    ),
    "Sports and fitness": (
        "coach",
        "personal trainer",
        "fitness instructor",
        "sports scientist",
        "athletic trainer",
    ),
    "Real estate": (
        "real estate",
        "property manager",
        "real estate agent",
        "property valuation",
        "leasing agent",
    ),
}

LOCATION_ALIASES = (
    (("delhi ncr", "gurugram", "gurgaon", "noida", "new delhi"), "Delhi NCR"),
    (("bengaluru", "bangalore"), "Bengaluru"),
    (("mumbai", "bombay"), "Mumbai"),
    (("hyderabad",), "Hyderabad"),
    (("pune",), "Pune"),
    (("chennai", "madras"), "Chennai"),
)


class ResumeProcessingError(ValueError):
    """Raised when an uploaded resume cannot be safely read."""


@dataclass(frozen=True)
class ResumeProfile:
    source_format: str
    text: str
    role: str | None
    years_experience: int | None
    location: str | None
    skills: frozenset[str]
    evidence: frozenset[str]
    ocr_pages: int


def process_resume(file_name: str, file_bytes: bytes) -> ResumeProfile:
    """Extract a PDF or DOCX locally and detect fields for user review."""
    if not file_bytes:
        raise ResumeProcessingError("The uploaded file is empty.")
    if len(file_bytes) > MAX_RESUME_BYTES:
        raise ResumeProcessingError("Resume files must be 10 MB or smaller.")

    extension = Path(file_name).suffix.lower()
    if extension == ".pdf":
        text, ocr_pages = _extract_pdf(file_bytes)
    elif extension == ".docx":
        text = _extract_docx(file_bytes)
        ocr_pages = 0
    else:
        raise ResumeProcessingError("Upload a PDF or DOCX resume.")

    text = _clean_text(text)
    if not text:
        raise ResumeProcessingError(
            "No readable text was found. Check the file or try a clearer scan."
        )

    role = _detect_role(text)
    selected_role = role if role in ROLE_ANCHORS_LPA else "Other"
    return ResumeProfile(
        source_format=extension[1:].upper(),
        text=text[:MAX_EXTRACTED_CHARACTERS],
        role=role,
        years_experience=_detect_experience(text),
        location=_detect_location(text),
        skills=_detect_skills(text, selected_role),
        evidence=_detect_evidence(text),
        ocr_pages=ocr_pages,
    )


def _extract_pdf(file_bytes: bytes) -> tuple[str, int]:
    if b"%PDF-" not in file_bytes[:1024]:
        raise ResumeProcessingError("The selected file is not a valid PDF.")

    try:
        document = pymupdf.open(stream=file_bytes, filetype="pdf")
    except (pymupdf.FileDataError, RuntimeError, ValueError) as exc:
        raise ResumeProcessingError("The PDF could not be opened.") from exc

    with document:
        if document.needs_pass:
            raise ResumeProcessingError("Password-protected PDFs are not supported.")
        if document.page_count > MAX_PDF_PAGES:
            raise ResumeProcessingError(
                f"PDFs must have {MAX_PDF_PAGES} pages or fewer."
            )

        pages: list[str] = []
        ocr_pages = 0
        for page_index in range(document.page_count):
            page_number = page_index + 1
            page = document.load_page(page_index)
            page_text = page.get_text("text").strip()
            if len(page_text) < OCR_TEXT_THRESHOLD:
                try:
                    image_bytes = page.get_pixmap(dpi=180, alpha=False).tobytes("png")
                    image = Image.open(BytesIO(image_bytes))
                    page_text = pytesseract.image_to_string(image, lang="eng").strip()
                except pytesseract.TesseractNotFoundError as exc:
                    raise ResumeProcessingError(
                        "OCR is needed for this scanned PDF. Install Tesseract "
                        "to read scanned resumes; see the README."
                    ) from exc
                except pytesseract.TesseractError as exc:
                    raise ResumeProcessingError(
                        f"OCR could not read PDF page {page_number}: {exc}"
                    ) from exc
                ocr_pages += 1
            pages.append(page_text)

    return "\n\n".join(pages), ocr_pages


def _extract_docx(file_bytes: bytes) -> str:
    try:
        with ZipFile(BytesIO(file_bytes)) as archive:
            entries = archive.infolist()
            if len(entries) > MAX_DOCX_ENTRIES:
                raise ResumeProcessingError("The DOCX contains too many entries.")
            if sum(entry.file_size for entry in entries) > MAX_DOCX_UNCOMPRESSED_BYTES:
                raise ResumeProcessingError("The DOCX expands beyond the allowed size.")
            if "word/document.xml" not in archive.namelist():
                raise ResumeProcessingError("The selected DOCX has no document content.")
    except BadZipFile as exc:
        raise ResumeProcessingError("The selected file is not a valid DOCX.") from exc

    try:
        document = Document(BytesIO(file_bytes))
    except (KeyError, ValueError) as exc:
        raise ResumeProcessingError("The DOCX document could not be read.") from exc

    paragraphs = [paragraph.text for paragraph in document.paragraphs]
    table_text = [
        cell.text
        for table in document.tables
        for row in table.rows
        for cell in row.cells
    ]
    return "\n".join(paragraphs + table_text)


def _clean_text(text: str) -> str:
    lines = (re.sub(r"[ \t]+", " ", line).strip() for line in text.splitlines())
    return "\n".join(line for line in lines if line)[:MAX_EXTRACTED_CHARACTERS]


def _contains_phrase(text: str, phrase: str) -> bool:
    return re.search(
        rf"(?<!\w){re.escape(phrase.casefold())}(?!\w)", text.casefold()
    ) is not None


def _detect_role(text: str) -> str | None:
    lowered = text.casefold()
    scores = {
        role: sum(_contains_phrase(lowered, keyword) for keyword in keywords)
        for role, keywords in ROLE_KEYWORDS.items()
    }
    role, score = max(scores.items(), key=lambda item: item[1])
    return role if score else None


def _detect_experience(text: str) -> int | None:
    patterns = (
        r"\b(\d{1,2})\s*\+?\s*(?:years?|yrs?)(?:\s+of)?\s+"
        r"(?:(?:relevant|professional)\s+)?experience\b",
        r"\bexperience\s*[:\-]\s*(\d{1,2})\s*\+?\s*(?:years?|yrs?)\b",
    )
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            years = int(match.group(1))
            return years if years <= 50 else None
    return None


def _detect_location(text: str) -> str | None:
    for aliases, location in LOCATION_ALIASES:
        if any(_contains_phrase(text, alias) for alias in aliases):
            return location
    return None


def _detect_skills(text: str, role: str) -> frozenset[str]:
    return frozenset(
        skill for skill in skills_for_role(role) if _contains_phrase(text, skill)
    )


def _detect_evidence(text: str) -> frozenset[str]:
    evidence: set[str] = set()
    lowered = text.casefold()
    if any(
        _contains_phrase(lowered, phrase)
        for phrase in ("portfolio", "github.com", "behance.net")
    ):
        evidence.add("portfolio")
    if re.search(r"\b\d+(?:\.\d+)?\s*%|\b(?:increased|reduced|improved)\b", lowered):
        evidence.add("metrics")
    if any(
        _contains_phrase(lowered, phrase)
        for phrase in ("leadership", "led a team", "team lead", "mentored")
    ):
        evidence.add("leadership")
    if any(
        _contains_phrase(lowered, phrase)
        for phrase in ("certification", "certified", "certifications")
    ):
        evidence.add("certifications")
    return frozenset(evidence & EVIDENCE_UPLIFTS.keys())
