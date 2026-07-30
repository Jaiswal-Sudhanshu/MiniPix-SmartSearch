"""FAQ browsing endpoint - serves the raw FAQ dataset for a static help page (no LLM)."""
import json
import os

from fastapi import APIRouter, Query

from app.schemas.common import FAQItem, FAQListResponse

router = APIRouter(prefix="/faq", tags=["FAQ"])

_DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "data", "faqs.json")


@router.get("", response_model=FAQListResponse)
def list_faqs(category: str | None = Query(default=None)):
    """List all FAQs, optionally filtered by category."""
    with open(_DATA_PATH, "r", encoding="utf-8") as f:
        faqs = json.load(f)

    if category:
        faqs = [f for f in faqs if f.get("category", "").lower() == category.lower()]

    return FAQListResponse(items=[FAQItem(**f) for f in faqs])
