"""
Conversations router for managing conversation history and metadata
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from uuid import UUID
from typing import Optional

from app.database import get_db
from app.models import Conversation, Message
from app.schemas import MessagesListResponse, MessageResponse, ConversationResponse

router = APIRouter(prefix="/api/conversations", tags=["conversations"])


@router.get("/{conversation_id}/messages", response_model=MessagesListResponse)
async def get_messages(
    conversation_id: UUID,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):
    """
    Retrieve all messages for a conversation with pagination

    Args:
        conversation_id: UUID of the conversation
        limit: Maximum number of messages to return (default: 100, max: 500)
        offset: Number of messages to skip for pagination (default: 0)
        db: Database session

    Returns:
        MessagesListResponse with conversation_id, messages list, and total count

    Raises:
        HTTPException 404: If conversation doesn't exist
    """
    # Check if conversation exists
    conversation = db.query(Conversation).filter_by(id=conversation_id).first()
    if not conversation:
        raise HTTPException(
            status_code=404,
            detail={
                "code": "CONVERSATION_NOT_FOUND",
                "message": f"Conversation {conversation_id} not found"
            }
        )

    # Get total count of messages
    total = db.query(Message).filter_by(conversation_id=conversation_id).count()

    # Fetch messages with pagination, ordered by timestamp
    messages = db.query(Message)\
        .filter_by(conversation_id=conversation_id)\
        .order_by(Message.timestamp.asc())\
        .offset(offset)\
        .limit(limit)\
        .all()

    return MessagesListResponse(
        conversation_id=conversation_id,
        messages=[MessageResponse.model_validate(msg) for msg in messages],
        total=total
    )


@router.get("/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(
    conversation_id: UUID,
    db: Session = Depends(get_db)
):
    """
    Get conversation metadata

    Args:
        conversation_id: UUID of the conversation
        db: Database session

    Returns:
        ConversationResponse with id, created_at, updated_at, and message_count

    Raises:
        HTTPException 404: If conversation doesn't exist
    """
    conversation = db.query(Conversation).filter_by(id=conversation_id).first()
    if not conversation:
        raise HTTPException(
            status_code=404,
            detail={
                "code": "CONVERSATION_NOT_FOUND",
                "message": f"Conversation {conversation_id} not found"
            }
        )

    # Count messages for this conversation
    message_count = db.query(Message).filter_by(conversation_id=conversation_id).count()

    return ConversationResponse(
        id=conversation.id,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        message_count=message_count
    )


@router.delete("/{conversation_id}", status_code=204)
async def delete_conversation(
    conversation_id: UUID,
    db: Session = Depends(get_db)
):
    """
    Delete a conversation and all its messages (CASCADE)

    Args:
        conversation_id: UUID of the conversation to delete
        db: Database session

    Returns:
        204 No Content on success

    Raises:
        HTTPException 404: If conversation doesn't exist
    """
    conversation = db.query(Conversation).filter_by(id=conversation_id).first()
    if not conversation:
        raise HTTPException(
            status_code=404,
            detail={
                "code": "CONVERSATION_NOT_FOUND",
                "message": f"Conversation {conversation_id} not found"
            }
        )

    # Delete conversation (CASCADE will delete all messages automatically)
    db.delete(conversation)
    db.commit()

    return None


@router.post("", response_model=ConversationResponse, status_code=201)
async def create_conversation(db: Session = Depends(get_db)):
    """
    Explicitly create a new conversation

    Note: This is optional - POST /api/chat creates conversations implicitly

    Args:
        db: Database session

    Returns:
        ConversationResponse with new conversation metadata
    """
    from datetime import datetime, timezone

    conversation = Conversation(
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc)
    )
    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return ConversationResponse(
        id=conversation.id,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        message_count=0
    )
