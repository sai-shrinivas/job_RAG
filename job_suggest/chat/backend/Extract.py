"""Extract.py — Extract and structure resume text from a PDF."""

from pypdf import PdfReader
try:
    import pytesseract
    from pdf2image import convert_from_path
except Exception:
    pytesseract=None
    convert_from_path=None
from .LLM import extract_details


def extract_pdf(pdf_path: str) -> dict:
    """Read a PDF resume and return a structured dict via the local LLM."""
    with open(pdf_path, "rb") as file:
        reader = PdfReader(file)
        text = ""
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"

    if not text.strip():
        if convert_from_path and pytesseract:
            images=convert_from_path(pdf_path)
            for img in images:
                text += pytesseract.image_to_string(img)
    if not text.strip():
        raise ValueError(f"Could not extract text from PDF: {pdf_path}")

    print("Text extracted from PDF.")
    return extract_details(text=text)


def extract_return(path: str) -> dict:
    """Convenience wrapper — kept for backward compatibility."""
    return extract_pdf(pdf_path=path)
