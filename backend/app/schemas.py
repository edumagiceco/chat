"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID
from typing import Literal, Optional


class MessageCreate(BaseModel):
    """Schema for creating a new message"""
    content: str = Field(..., min_length=1, max_length=5000)


class MessageResponse(BaseModel):
    """Schema for message response"""
    id: UUID
    content: str
    sender: Literal['user', 'ai']
    timestamp: datetime
    status: Literal['sending', 'sent', 'error']

    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    """Schema for chat request"""
    conversation_id: Optional[UUID] = None
    content: str = Field(..., min_length=1, max_length=5000)


class ChatResponse(BaseModel):
    """Schema for chat response"""
    conversation_id: UUID
    user_message: MessageResponse
    ai_message: MessageResponse


class ConversationResponse(BaseModel):
    """Schema for conversation metadata"""
    id: UUID
    created_at: datetime
    updated_at: datetime
    message_count: int

    class Config:
        from_attributes = True


class MessagesListResponse(BaseModel):
    """Schema for list of messages"""
    conversation_id: UUID
    messages: list[MessageResponse]
    total: int
