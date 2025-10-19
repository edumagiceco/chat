"""
Chat router - handles message sending and AI responses
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.dependencies import get_db
from app.schemas import ChatRequest, ChatResponse, MessageResponse
from app.models import Message
from app.services.conversation_service import get_or_create_conversation, get_recent_messages
from app.services.ai_service import ai_service
from datetime import datetime, timezone

router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
async def send_message(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    """
    Send a user message and receive AI response

    This endpoint:
    1. Creates or retrieves conversation
    2. Saves user message to database
    3. Gets recent messages for context (FR-003: last 20 messages)
    4. Calls AI service with retry logic (FR-009)
    5. Saves AI response to database
    6. Returns both messages
    """
    try:
        # Get or create conversation
        conversation = get_or_create_conversation(db, request.conversation_id)

        # Save user message
        user_message = Message(
            conversation_id=conversation.id,
            content=request.content,
            sender='user',
            timestamp=datetime.now(timezone.utc),
            status='sent'
        )
        db.add(user_message)
        db.commit()
        db.refresh(user_message)

        # Get recent messages for AI context (last 20 messages per FR-003)
        context_messages = get_recent_messages(db, conversation.id, limit=20)

        # Call AI service with retry logic (FR-009: 1 automatic retry)
        try:
            ai_content = await ai_service.get_response_with_retry(context_messages, retries=1)
            ai_status = 'sent'
        except TimeoutError as e:
            # Timeout - don't retry, return error message
            ai_content = f"Request timed out after 30 seconds. Please try again."
            ai_status = 'error'
        except Exception as e:
            # Other errors - already retried once
            ai_content = f"Error: {str(e)}. Please try again."
            ai_status = 'error'

        # Save AI message
        ai_message = Message(
            conversation_id=conversation.id,
            content=ai_content,
            sender='ai',
            timestamp=datetime.now(timezone.utc),
            status=ai_status
        )
        db.add(ai_message)
        db.commit()
        db.refresh(ai_message)

        # Return response
        return ChatResponse(
            conversation_id=conversation.id,
            user_message=MessageResponse.model_validate(user_message),
            ai_message=MessageResponse.model_validate(ai_message)
        )

    except ValueError as e:
        # Conversation not found
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
