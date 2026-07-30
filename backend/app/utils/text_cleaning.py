"""Text normalization utilities applied to raw source documents before chunking."""
import re


def clean_text(raw_text: str) -> str:
    """
    Normalize whitespace, strip control characters, and collapse redundant
    blank lines so chunk boundaries and embeddings aren't skewed by
    formatting noise from the source documents.
    """
    if not raw_text:
        return ""

    text = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    # strip non-printable / control characters (keep newlines and tabs)
    text = re.sub(r"[^\x20-\x7E\n\t]", "", text)
    # collapse 3+ newlines into a double newline (paragraph break)
    text = re.sub(r"\n{3,}", "\n\n", text)
    # collapse repeated spaces/tabs
    text = re.sub(r"[ \t]{2,}", " ", text)
    return text.strip()


def compute_checksum(text: str) -> str:
    """SHA-256 checksum of normalized content, used to detect unchanged source files."""
    import hashlib

    return hashlib.sha256(text.encode("utf-8")).hexdigest()
