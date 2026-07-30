"""Chat/Message repository - persistence for conversation history."""
from sqlalchemy.orm import Session

from app.models.chat import Chat, Message


class ChatRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_chat(self, user_id: str, title: str = "New Conversation") -> Chat:
        chat = Chat(user_id=user_id, title=title)
        self.db.add(chat)
        self.db.commit()
        self.db.refresh(chat)
        return chat

    def get_chat(self, chat_id: str, user_id: str) -> Chat | None:
        return self.db.query(Chat).filter(Chat.id == chat_id, Chat.user_id == user_id).first()

    def add_message(self, chat_id: str, role: str, content: str, sources: dict | None = None) -> Message:
        message = Message(chat_id=chat_id, role=role, content=content, sources=sources or {})
        self.db.add(message)
        self.db.commit()
        self.db.refresh(message)
        return message

    def get_recent_messages(self, chat_id: str, limit: int = 8) -> list[Message]:
        return (
            self.db.query(Message)
            .filter(Message.chat_id == chat_id)
            .order_by(Message.created_at.desc())
            .limit(limit)
            .all()[::-1]
        )

    def list_chats_for_user(self, user_id: str) -> list[Chat]:
        return self.db.query(Chat).filter(Chat.user_id == user_id).order_by(Chat.created_at.desc()).all()
