"""Unit tests for text cleaning and chunking - the pipeline's data-prep stages."""
from langchain_core.documents import Document

from app.rag.chunking.text_splitter import chunk_documents
from app.utils.text_cleaning import clean_text, compute_checksum


def test_clean_text_collapses_whitespace_and_blank_lines():
    raw = "Hello   world\n\n\n\nThis is   messy.\t\ttext"
    cleaned = clean_text(raw)
    assert "\n\n\n" not in cleaned
    assert "   " not in cleaned


def test_clean_text_strips_control_characters():
    raw = "Hello\x00World\x07!"
    cleaned = clean_text(raw)
    assert "\x00" not in cleaned
    assert "\x07" not in cleaned


def test_clean_text_handles_empty_input():
    assert clean_text("") == ""
    assert clean_text(None) == ""


def test_checksum_is_deterministic_and_sensitive_to_content():
    a = compute_checksum("hello world")
    b = compute_checksum("hello world")
    c = compute_checksum("hello world!")
    assert a == b
    assert a != c


def test_chunk_documents_splits_long_text():
    long_text = "This is a sentence. " * 200  # ~4000 chars, well over default 500-char chunk size
    docs = [Document(page_content=long_text, metadata={"source": "test"})]
    chunks = chunk_documents(docs)
    assert len(chunks) > 1
    for chunk in chunks:
        assert chunk.metadata["source"] == "test"


def test_chunk_documents_preserves_short_documents():
    short_text = "A short FAQ answer."
    docs = [Document(page_content=short_text, metadata={"source": "faq"})]
    chunks = chunk_documents(docs)
    assert len(chunks) == 1
    assert chunks[0].page_content == short_text
