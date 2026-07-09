"""Text chunking utility — section-aware splitting for better RAG citations."""

import re
from langchain_text_splitters import RecursiveCharacterTextSplitter
from config import settings

# Common section header patterns (numbered sections, ALL-CAPS headers, markdown-style)
_SECTION_PATTERN = re.compile(
    r"(?:^|\n)"                           # start of line
    r"(?:"
    r"(?:Section\s+)?\d+(?:\.\d+)*\s*[.:\-—]\s*.+"   # "1.2 Title" or "Section 3: Title"
    r"|[A-Z][A-Z\s&/]{4,}"                            # ALL-CAPS HEADER (5+ chars)
    r"|#{1,4}\s+.+"                                    # Markdown headers
    r")"
)


def _detect_sections(text: str) -> list:
    """Split text into (section_name, section_body) pairs.

    Returns at least one entry.  If no headers are detected the entire
    text is returned under the section name "General".
    """
    matches = list(_SECTION_PATTERN.finditer(text))

    if not matches:
        return [("General", text)]

    sections = []
    for i, match in enumerate(matches):
        header = match.group().strip().lstrip("#").strip()
        # Clean up header — remove leading numbers/punctuation noise
        header = re.sub(r"^[\d.]+\s*[:\-—]\s*", "", header).strip()
        if not header:
            header = "General"

        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[start:end].strip()
        if body:
            sections.append((header, body))

    # Capture any text before the first header
    if matches and matches[0].start() > 0:
        preamble = text[: matches[0].start()].strip()
        if preamble:
            sections.insert(0, ("General", preamble))

    return sections if sections else [("General", text)]


def chunk_text(pages: list) -> list:
    """Split text into overlapping chunks, each tagged with its source section and page number.

    Args:
        pages: list of dicts with 'content' and 'page'

    Returns:
        list[dict]: Each item has keys ``content``, ``section``, and ``page_no``.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks = []
    for page_data in pages:
        page_num = page_data.get("page", 1)
        page_text = page_data.get("content", "")
        # Detect sections for this page specifically
        for section_name, section_body in _detect_sections(page_text):
            for piece in splitter.split_text(section_body):
                chunks.append({"content": piece, "section": section_name, "page_no": page_num})

    return chunks
