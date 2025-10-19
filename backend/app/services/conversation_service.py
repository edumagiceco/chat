"""
Conversation service for database operations
"""
from sqlalchemy.orm import Session
from uuid import UUID
from typing import List, Dict
from app.models import Conversation, Message


def get_recent_messages(db: Session, conversation_id: UUID, limit: int = 20) -> List[Dict[str, str]]:
    """
    Fetch last N messages for AI context window (FR-003)

    Args:
        db: Database session
        conversation_id: Conversation UUID
        limit: Number of recent messages (default: 20)

    Returns:
        List of dicts with 'role' and 'content' keys in chronological order
    """
    messages = db.query(Message)\
        .filter_by(conversation_id=conversation_id)\
        .order_by(Message.timestamp.desc())\
        .limit(limit)\
        .all()

    # Reverse to chronological order for LangChain
    return [
        {
            'role': 'user' if m.sender == 'user' else 'assistant',
            'content': m.content
        }
        for m in reversed(messages)
    ]


def get_or_create_conversation(db: Session, conversation_id: UUID | None) -> Conversation:
    """
    Get existing conversation or create new one

    Args:
        db: Database session
        conversation_id: Optional conversation UUID

    Returns:
        Conversation instance
    """
    if conversation_id:
        conversation = db.query(Conversation).filter_by(id=conversation_id).first()
        if not conversation:
            raise ValueError(f"Conversation {conversation_id} not found")
        return conversation
    else:
        # Create new conversation
        conversation = Conversation()
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        return conversation
