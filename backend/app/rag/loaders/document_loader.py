"""
Document loaders.

Each OTT data source (movie catalog, FAQs, subscription plans, policy
documents, help center articles) has a different shape, so each gets its
own loader that normalizes it into a list of LangChain `Document` objects
with consistent metadata: {source, doc_type, external_id}.

Adding a new source type means adding one function here and registering it
in `load_all_sources` - no changes needed anywhere else in the pipeline.
"""
import json
import os
from typing import Callable

from langchain_core.documents import Document

from app.core.logging_config import logger
from app.utils.text_cleaning import clean_text

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "..", "data")


def load_movies(path: str = None) -> list[Document]:
    path = path or os.path.join(DATA_DIR, "movies.json")
    with open(path, "r", encoding="utf-8") as f:
        movies = json.load(f)

    documents = []
    for movie in movies:
        content = (
            f"Title: {movie['title']}\n"
            f"Language: {movie['language']}\n"
            f"Genres: {', '.join(movie['genres'])}\n"
            f"Release Year: {movie['release_year']}\n"
            f"Rating: {movie['rating']}\n"
            f"Director: {movie.get('director', 'N/A')}\n"
            f"Cast: {', '.join(movie.get('cast', []))}\n"
            f"Description: {movie['description']}"
        )
        documents.append(
            Document(
                page_content=clean_text(content),
                metadata={
                    "source": "movies.json",
                    "doc_type": "movie",
                    "external_id": movie["external_id"],
                    "title": movie["title"],
                    "genres": ", ".join(movie["genres"]),
                    "language": movie["language"],
                    "release_year": movie["release_year"],
                },
            )
        )
    logger.info(f"Loaded {len(documents)} movie documents")
    return documents


def load_faqs(path: str = None) -> list[Document]:
    path = path or os.path.join(DATA_DIR, "faqs.json")
    with open(path, "r", encoding="utf-8") as f:
        faqs = json.load(f)

    documents = []
    for i, faq in enumerate(faqs):
        content = f"Question: {faq['question']}\nAnswer: {faq['answer']}"
        documents.append(
            Document(
                page_content=clean_text(content),
                metadata={
                    "source": "faqs.json",
                    "doc_type": "faq",
                    "external_id": f"faq_{i:04d}",
                    "category": faq.get("category", "general"),
                },
            )
        )
    logger.info(f"Loaded {len(documents)} FAQ documents")
    return documents


def load_subscription_plans(path: str = None) -> list[Document]:
    path = path or os.path.join(DATA_DIR, "subscription_plans.json")
    with open(path, "r", encoding="utf-8") as f:
        plans = json.load(f)

    documents = []
    for plan in plans:
        content = (
            f"Plan Name: {plan['name']}\n"
            f"Price: {plan['price']}\n"
            f"Billing Cycle: {plan['billing_cycle']}\n"
            f"Video Quality: {plan['video_quality']}\n"
            f"Devices Allowed: {plan['devices_allowed']}\n"
            f"Features: {', '.join(plan['features'])}"
        )
        documents.append(
            Document(
                page_content=clean_text(content),
                metadata={
                    "source": "subscription_plans.json",
                    "doc_type": "plan",
                    "external_id": plan["plan_id"],
                },
            )
        )
    logger.info(f"Loaded {len(documents)} subscription plan documents")
    return documents


def _load_markdown_as_sections(path: str, doc_type: str, source_name: str) -> list[Document]:
    """
    Generic loader for long-form markdown docs (policy, T&C, help center).
    Splits on '## ' headings so each section becomes its own Document with
    a meaningful metadata['section'] tag, giving cleaner retrieval than
    chunking one giant blob blindly.
    """
    with open(path, "r", encoding="utf-8") as f:
        raw = f.read()

    sections = raw.split("\n## ")
    documents = []
    for i, section in enumerate(sections):
        section = section if section.startswith("#") else "## " + section
        title_line = section.strip().split("\n", 1)[0].lstrip("# ").strip()
        documents.append(
            Document(
                page_content=clean_text(section),
                metadata={
                    "source": source_name,
                    "doc_type": doc_type,
                    "external_id": f"{doc_type}_{i:03d}",
                    "section": title_line,
                },
            )
        )
    logger.info(f"Loaded {len(documents)} sections from {source_name}")
    return documents


def load_privacy_policy(path: str = None) -> list[Document]:
    path = path or os.path.join(DATA_DIR, "privacy_policy.md")
    return _load_markdown_as_sections(path, "privacy_policy", "privacy_policy.md")


def load_terms_and_conditions(path: str = None) -> list[Document]:
    path = path or os.path.join(DATA_DIR, "terms_and_conditions.md")
    return _load_markdown_as_sections(path, "terms_and_conditions", "terms_and_conditions.md")


def load_help_center(path: str = None) -> list[Document]:
    path = path or os.path.join(DATA_DIR, "help_center.md")
    return _load_markdown_as_sections(path, "help_center", "help_center.md")


def load_content_descriptions(path: str = None) -> list[Document]:
    path = path or os.path.join(DATA_DIR, "content_descriptions.json")
    with open(path, "r", encoding="utf-8") as f:
        items = json.load(f)

    documents = []
    for item in items:
        content = f"{item['title']}: {item['long_description']}"
        documents.append(
            Document(
                page_content=clean_text(content),
                metadata={
                    "source": "content_descriptions.json",
                    "doc_type": "content_description",
                    "external_id": item["external_id"],
                },
            )
        )
    logger.info(f"Loaded {len(documents)} content description documents")
    return documents


# Registry mapping doc_type -> loader function. `pipeline.py` iterates this
# so ingesting "everything" never needs to be told about new sources by hand
# beyond adding one line here.
SOURCE_LOADERS: dict[str, Callable[[], list[Document]]] = {
    "movie": load_movies,
    "faq": load_faqs,
    "plan": load_subscription_plans,
    "privacy_policy": load_privacy_policy,
    "terms_and_conditions": load_terms_and_conditions,
    "help_center": load_help_center,
    "content_description": load_content_descriptions,
}


def load_all_sources() -> list[Document]:
    """Load every registered data source into a single flat list of Documents."""
    all_docs: list[Document] = []
    for doc_type, loader_fn in SOURCE_LOADERS.items():
        try:
            all_docs.extend(loader_fn())
        except FileNotFoundError:
            logger.warning(f"Skipping '{doc_type}': source file not found")
    return all_docs
