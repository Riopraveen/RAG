"""Extract text from PDF, DOCX, and TXT files."""

import os
from pypdf import PdfReader
from docx import Document


def extract_text(file_path: str) -> list:
    """Route to the correct extractor based on file extension.
    Returns: list of dicts with 'content' and 'page' keys.
    """
    ext = os.path.splitext(file_path)[1].lower()
    extractors = {
        ".pdf": _extract_pdf,
        ".docx": _extract_docx,
        ".txt": _extract_txt,
    }
    extractor = extractors.get(ext)
    if not extractor:
        raise ValueError(f"Unsupported file type: {ext}")
    return extractor(file_path)

def _extract_pdf(path: str) -> list:
    reader = PdfReader(path)
    pages = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text()
        if text:
            pages.append({"content": text, "page": i + 1})
    return pages if pages else [{"content": "", "page": 1}]

def _extract_docx(path: str) -> list:
    doc = Document(path)
    text = "\n".join(para.text for para in doc.paragraphs)
    return [{"content": text, "page": 1}]

def _extract_txt(path: str) -> list:
    with open(path, "r", encoding="utf-8") as f:
        return [{"content": f.read(), "page": 1}]
