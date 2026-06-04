"""
pdf_reader.py
Extracts text from PDF files using pypdf.
"""

from pypdf import PdfReader


def extract_text(pdf_path: str) -> tuple[str, dict]:
    """
    Extract all text from a PDF file.

    Args:
        pdf_path: Path to the PDF file.

    Returns:
        Tuple of (full_text, metadata_dict)
    """
    reader = PdfReader(pdf_path)

    # Extract metadata
    meta = reader.metadata or {}
    metadata = {
        "title": meta.get("/Title", "Unknown"),
        "author": meta.get("/Author", "Unknown"),
        "pages": len(reader.pages),
        "subject": meta.get("/Subject", ""),
    }

    # Extract text page by page
    pages_text = []
    for i, page in enumerate(reader.pages):
        page_text = page.extract_text()
        if page_text:
            pages_text.append(page_text)

    full_text = "\n".join(pages_text)
    return full_text, metadata


def extract_text_by_page(pdf_path: str) -> list[str]:
    """Return a list of text strings, one per page."""
    reader = PdfReader(pdf_path)
    return [page.extract_text() or "" for page in reader.pages]
