"""Text cleaning utility — strips noise before chunking."""

import re


def clean_text(text: str) -> str:
    """Normalize whitespace, strip non-ASCII, and trim."""
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^\x00-\x7F]+", " ", text)
    return text.strip()
