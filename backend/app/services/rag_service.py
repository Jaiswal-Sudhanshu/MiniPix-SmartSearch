"""
RAG service.

Business-logic layer between the API and the RAG pipeline (app/rag/). Adds
Redis caching for repeated queries. This is the layer the architecture
diagram calls "RAG Service", sitting between Business Logic and Retriever.
"""
from app.core.logging_config import logger
from app.rag.pipeline import RagAnswer, run_rag_pipeline
from app.services.cache_service import get_cached_answer, set_cached_answer


class RagService:
    def answer_question(
        self,
        question: str,
        chat_history: list[tuple[str, str]] | None = None,
        top_k: int | None = None,
        filters: dict | None = None,
        use_cache: bool = True,
    ) -> RagAnswer:
        if use_cache and not chat_history:
            # Only cache stateless, single-turn queries - conversational
            # context makes caching by question text alone incorrect.
            cached = get_cached_answer(question, filters)
            if cached:
                logger.info("Cache hit for RAG query")
                return RagAnswer(
                    answer=cached["answer"],
                    sources=[],  # sources are re-derived server-side when needed for citation display
                    grounded=cached["grounded"],
                )

        result = run_rag_pipeline(question, chat_history=chat_history, top_k=top_k, filters=filters)

        if use_cache and not chat_history and result.grounded:
            set_cached_answer(
                question,
                {"answer": result.answer, "grounded": result.grounded},
                filters,
            )

        return result


rag_service = RagService()
