"""Chat endpoints - the primary RAG chatbot interface, with conversation history."""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.middleware.auth_dependency import get_current_user
from app.middleware.rate_limiter import limiter
from app.models.user import User
from app.repositories.chat_repository import ChatRepository
from app.schemas.chat import ChatHistoryResponse, ChatRequest, ChatResponse, MessageResponse
from app.services.chat_service import ChatService

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("", response_model=ChatResponse)
@limiter.limit("30/minute")
def chat(
    request: Request,
    payload: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Ask the MiniPIX SmartSearch assistant a question. Answers are grounded
    strictly in retrieved context (RAG) - see `grounded` in the response to
    know whether the knowledge base actually had relevant information.
    """
    service = ChatService(db)
    return service.handle_message(
        user_id=str(current_user.id),
        message=payload.message,
        chat_id=payload.chat_id,
        top_k=payload.top_k,
        filters=payload.filters,
    )


@router.get("/{chat_id}/history", response_model=ChatHistoryResponse)
def get_chat_history(
    chat_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve the full message history for a conversation."""
    repo = ChatRepository(db)
    chat_obj = repo.get_chat(chat_id, str(current_user.id))
    if not chat_obj:
        raise HTTPException(status_code=404, detail="Chat not found")

    return ChatHistoryResponse(
        chat_id=str(chat_obj.id),
        title=chat_obj.title,
        messages=[MessageResponse.model_validate(m) for m in chat_obj.messages],
    )
