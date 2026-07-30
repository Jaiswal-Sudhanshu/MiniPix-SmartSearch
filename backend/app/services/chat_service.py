"""
Chat service.

Orchestrates: load/create a Chat, load recent history for short-term
memory, call RagService, persist both the user's message and the grounded
assistant reply (with source citations) back to PostgreSQL.
"""
from sqlalchemy.orm import Session

from app.repositories.chat_repository import ChatRepository
from app.schemas.chat import ChatResponse, SourceCitation
from app.services.rag_service import rag_service


class ChatService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = ChatRepository(db)

    def handle_message(
        self,
        user_id: str,
        message: str,
        chat_id: str | None = None,
        top_k: int | None = None,
        filters: dict | None = None,
    ) -> ChatResponse:
        chat = self.repo.get_chat(chat_id, user_id) if chat_id else None
        if not chat:
            title = message[:60] + ("..." if len(message) > 60 else "")
            chat = self.repo.create_chat(user_id=user_id, title=title)

        history_messages = self.repo.get_recent_messages(str(chat.id))
        history_tuples = [(m.role, m.content) for m in history_messages]

        self.repo.add_message(str(chat.id), role="user", content=message)

        result = rag_service.answer_question(
            question=message,
            chat_history=history_tuples,
            top_k=top_k,
            filters=filters,
            use_cache=not history_tuples,  # only cache the first turn of a conversation
        )

        sources = [
            SourceCitation(
                source=c.metadata.get("source", "unknown"),
                doc_type=c.metadata.get("doc_type", "unknown"),
                excerpt=c.content[:200],
                score=round(c.score, 4),
            )
            for c in result.sources
        ]

        self.repo.add_message(
            str(chat.id),
            role="assistant",
            content=result.answer,
            sources={"citations": [s.model_dump() for s in sources]},
        )

        return ChatResponse(chat_id=str(chat.id), answer=result.answer, sources=sources, grounded=result.grounded)
