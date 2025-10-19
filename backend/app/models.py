"""
SQLAlchemy models for Conversation and Message entities
"""
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, CheckConstraint, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
import uuid

from app.database import Base


class Conversation(Base):
    """
    Conversation model - represents a chat session
    """
    __tablename__ = 'conversations'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=True)  # Future: user accounts
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    messages = relationship('Message', back_populates='conversation', cascade='all, delete-orphan')

    def to_dict(self):
        """Convert to dictionary for API response"""
        return {
            'id': str(self.id),
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'message_count': len(self.messages)
        }


class Message(Base):
    """
    Message model - represents a single message in a conversation
    """
    __tablename__ = 'messages'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    conversation_id = Column(UUID(as_uuid=True), ForeignKey('conversations.id', ondelete='CASCADE'), nullable=False)
    content = Column(Text, nullable=False)
    sender = Column(String(10), nullable=False)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    status = Column(String(20), default='sent')
    message_metadata = Column('metadata', JSONB, default=dict)

    # Relationships
    conversation = relationship('Conversation', back_populates='messages')

    # Constraints
    __table_args__ = (
        CheckConstraint("char_length(content) >= 1 AND char_length(content) <= 5000", name='content_length_check'),
        CheckConstraint("sender IN ('user', 'ai')", name='sender_check'),
        CheckConstraint("status IN ('sending', 'sent', 'error')", name='status_check'),
        Index('idx_messages_conversation', 'conversation_id', 'timestamp'),
    )

    def to_dict(self):
        """Convert to dictionary for API response"""
        return {
            'id': str(self.id),
            'content': self.content,
            'sender': self.sender,
            'timestamp': self.timestamp.isoformat(),
            'status': self.status
        }
