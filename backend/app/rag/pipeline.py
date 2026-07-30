"""
RAG pipeline orchestration.

This is the single place that wires: retriever -> prompt -> LLM -> grounded
answer. `RagService` (app/services/rag_service.py) calls into this; nothing
above the service layer should import from `app.rag` directly.
"""
from dataclasses import dataclass

from app.core.config import settings
from app.core.logging_config import logger
from app.rag.llm.llm_client import get_llm
from app.rag.prompts.prompt_templates import RAG_PROMPT, format_chat_history, format_context
from app.rag.retriever.retriever_service import RetrievedChunk, retrieve


@dataclass
class RagAnswer:
    answer: str
    sources: list[RetrievedChunk]
    grounded: bool


def run_rag_pipeline(
    question: str,
    chat_history: list[tuple[str, str]] | None = None,
    top_k: int | None = None,
    filters: dict | None = None,
) -> RagAnswer:
    """
    Execute the full RAG workflow for a single user question:
    retrieve -> construct prompt -> call LLM -> return a grounded answer
    with source citations.
    """
    chunks: list[RetrievedChunk] = retrieve(question, top_k=top_k, filters=filters)

    if not chunks:
        logger.warning(f"No context found above threshold for query: '{question[:80]}'")
        return RagAnswer(
            answer=(
                "I couldn't find anything relevant to that in the MiniPIX knowledge base yet. "
                "Could you rephrase your question, or ask about movies, subscription plans, "
                "or platform help topics?"
            ),
            sources=[],
            grounded=False,
        )

    context_text = format_context(chunks)
    history_text = format_chat_history(chat_history or [])

    prompt_messages = RAG_PROMPT.format_messages(
        context=context_text, chat_history=history_text, question=question
    )

    llm = get_llm()
    response = llm.invoke(prompt_messages)

    logger.info(f"RAG pipeline answered query using {len(chunks)} context chunks")
    return RagAnswer(answer=response.content, sources=chunks, grounded=True)
