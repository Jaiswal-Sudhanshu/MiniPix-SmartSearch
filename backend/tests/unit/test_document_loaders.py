"""Unit tests for document loaders - validate correct parsing of every sample data source."""
from app.rag.loaders.document_loader import (
    load_faqs,
    load_help_center,
    load_movies,
    load_privacy_policy,
    load_subscription_plans,
)


def test_load_movies_returns_documents_with_expected_metadata():
    docs = load_movies()
    assert len(docs) > 0
    for doc in docs:
        assert doc.metadata["doc_type"] == "movie"
        assert doc.metadata["source"] == "movies.json"
        assert "Title:" in doc.page_content


def test_load_movies_includes_bhojpuri_comedy_and_thrillers():
    docs = load_movies()
    languages = {d.metadata["language"] for d in docs}
    assert "Bhojpuri" in languages

    genres_text = " ".join(d.page_content for d in docs)
    assert "Comedy" in genres_text
    assert "Thriller" in genres_text


def test_load_faqs_returns_question_answer_pairs():
    docs = load_faqs()
    assert len(docs) > 0
    for doc in docs:
        assert "Question:" in doc.page_content
        assert "Answer:" in doc.page_content
        assert doc.metadata["doc_type"] == "faq"


def test_load_subscription_plans_returns_pricing_info():
    docs = load_subscription_plans()
    assert len(docs) > 0
    assert any("Price:" in d.page_content for d in docs)


def test_load_privacy_policy_splits_into_sections():
    docs = load_privacy_policy()
    assert len(docs) > 1  # multiple '##' sections
    for doc in docs:
        assert doc.metadata["doc_type"] == "privacy_policy"


def test_load_help_center_sections_have_titles():
    docs = load_help_center()
    for doc in docs:
        assert doc.metadata["section"]
