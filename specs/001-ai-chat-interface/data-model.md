# Data Model: AI Chat Interface (UPDATED: PostgreSQL Schema)

**Date**: 2025-10-19 (Updated for full-stack architecture)
**Feature**: AI Chat Interface
**Input**: Entities from spec.md + research decisions

## Overview

This document defines the data structures for the AI Chat Interface using PostgreSQL as the persistence layer. The model maintains simplicity with two main entities (Message and Conversation) while supporting production-ready features like multi-device access and future user accounts.

## Entities

### Message

Represents a single message in the conversation (either from user or AI).

**Attributes**:
| Attribute | Type | Required | Validation | Description |
|-----------|------|----------|------------|-------------|
| `id` | string | Yes | UUID v4 | Unique identifier for the message |
| `content` | string | Yes | 1-5000 chars | Message text content |
| `sender` | string | Yes | enum: "user" \| "ai" | Who sent the message |
| `timestamp` | number | Yes | Unix timestamp (ms) | When the message was created |
| `status` | string | No | enum: "sending" \| "sent" \| "error" | Message delivery status (for user messages with AI responses) |

**Validation Rules**:
- `content`: Must not be empty (FR-010), max 5000 characters (per assumptions)
- `sender`: Only "user" or "ai" allowed
- `timestamp`: Must be valid Unix timestamp in milliseconds
- `status`: Optional, defaults to "sent" for user messages, "sending" while waiting for AI response

**State Transitions**:
```
User message: (none) → sent
AI response: sending → sent | error
```

**Example**:
```javascript
{
  id: "550e8400-e29b-41d4-a716-446655440000",
  content: "What is photosynthesis?",
  sender: "user",
  timestamp: 1697712000000,
  status: "sent"
}
```

---

### Conversation

Represents a chat session containing an ordered list of messages.

**Attributes**:
| Attribute | Type | Required | Validation | Description |
|-----------|------|----------|------------|-------------|
| `id` | string | Yes | UUID v4 | Unique identifier for the conversation |
| `messages` | Message[] | Yes | Array length ≥ 0 | Ordered list of messages (chronological) |
| `createdAt` | number | Yes | Unix timestamp (ms) | When conversation started |
| `updatedAt` | number | Yes | Unix timestamp (ms) | Last message timestamp |

**Validation Rules**:
- `messages`: Array of Message objects, maintained in chronological order
- `updatedAt`: Must be ≥ `createdAt`
- Messages array can be empty (new conversation before first message)

**Derived Properties** (computed, not stored):
- `messageCount`: `messages.length`
- `lastMessage`: `messages[messages.length - 1]` or `null`

**Example**:
```javascript
{
  id: "conv-550e8400-e29b-41d4-a716-446655440001",
  messages: [
    {
      id: "msg-1",
      content: "What is photosynthesis?",
      sender: "user",
      timestamp: 1697712000000,
      status: "sent"
    },
    {
      id: "msg-2",
      content: "Photosynthesis is the process by which plants...",
      sender: "ai",
      timestamp: 1697712005000,
      status: "sent"
    }
  ],
  createdAt: 1697712000000,
  updatedAt: 1697712005000
}
```

---

## Relationships

```
Conversation (1) ──< has many >── (N) Message
```

- One conversation contains zero or more messages
- Messages are owned by exactly one conversation
- Deletion: When conversation is cleared, all messages are removed

---

## Storage Schema (PostgreSQL)

### Database Schema

```sql
-- Conversations table
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID,  -- Nullable for anonymous users, future-proofing for auth
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Messages table
CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    content TEXT NOT NULL CHECK (char_length(content) >= 1 AND char_length(content) <= 5000),
    sender VARCHAR(10) NOT NULL CHECK (sender IN ('user', 'ai')),
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    status VARCHAR(20) DEFAULT 'sent' CHECK (status IN ('sending', 'sent', 'error')),
    metadata JSONB DEFAULT '{}'::jsonb  -- For future extensibility (e.g., model version, tokens used)
);

-- Indexes for performance
CREATE INDEX idx_messages_conversation ON messages(conversation_id, timestamp);
CREATE INDEX idx_conversations_updated ON conversations(updated_at DESC);

-- Trigger to update conversation.updated_at on message insert
CREATE OR REPLACE FUNCTION update_conversation_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE conversations
    SET updated_at = NOW()
    WHERE id = NEW.conversation_id;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_update_conversation_timestamp
AFTER INSERT ON messages
FOR EACH ROW
EXECUTE FUNCTION update_conversation_timestamp();
```

### SQLAlchemy Models

```python
# backend/app/models.py
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, CheckConstraint, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import uuid

Base = declarative_base()

class Conversation(Base):
    __tablename__ = 'conversations'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=True)  # Future: user accounts
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)

    messages = relationship('Message', back_populates='conversation', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': str(self.id),
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'message_count': len(self.messages)
        }

class Message(Base):
    __tablename__ = 'messages'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    conversation_id = Column(UUID(as_uuid=True), ForeignKey('conversations.id', ondelete='CASCADE'), nullable=False)
    content = Column(Text, nullable=False)
    sender = Column(String(10), nullable=False)
    timestamp = Column(DateTime(timezone=True), default=datetime.utcnow)
    status = Column(String(20), default='sent')
    metadata = Column(JSONB, default={})

    conversation = relationship('Conversation', back_populates='messages')

    __table_args__ = (
        CheckConstraint("char_length(content) >= 1 AND char_length(content) <= 5000", name='content_length_check'),
        CheckConstraint("sender IN ('user', 'ai')", name='sender_check'),
        CheckConstraint("status IN ('sending', 'sent', 'error')", name='status_check'),
        Index('idx_messages_conversation', 'conversation_id', 'timestamp'),
    )

    def to_dict(self):
        return {
            'id': str(self.id),
            'content': self.content,
            'sender': self.sender,
            'timestamp': self.timestamp.isoformat(),
            'status': self.status
        }
```

### Pydantic Schemas

```python
# backend/app/schemas.py
from pydantic import BaseModel, Field, validator
from datetime import datetime
from uuid import UUID
from typing import Literal

class MessageCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=5000)

class MessageResponse(BaseModel):
    id: UUID
    content: str
    sender: Literal['user', 'ai']
    timestamp: datetime
    status: Literal['sending', 'sent', 'error']

    class Config:
        from_attributes = True

class ConversationResponse(BaseModel):
    id: UUID
    created_at: datetime
    updated_at: datetime
    message_count: int

    class Config:
        from_attributes = True
```

**Persistence Rules**:
- Write to database after every message addition (user message, AI response)
- Database triggers automatically update `conversations.updated_at`
- Cascade delete: Deleting conversation removes all associated messages
- Transaction isolation ensures consistency for concurrent requests

---

## Data Flow

### 1. User Sends Message (Full-Stack)

```
Frontend:
User Input → Validation → Optimistic UI Update
→ POST /api/chat { conversation_id, content }

Backend:
Receive Request → Validate Pydantic schema
→ Get/Create Conversation in DB
→ Insert Message(sender="user") → Commit Transaction
→ Get recent 20 messages → LangChain query
→ Insert Message(sender="ai") → Commit Transaction
→ Return JSON { conversation_id, user_message, ai_message }

Frontend:
Receive Response → Update UI with server data
→ Display AI message
```

### 2. Load Conversation (Page Refresh)

```
Frontend:
Page Load → Check localStorage for conversation_id

If conversation_id exists:
  GET /api/conversations/{id}/messages
  → Receive messages array → Render in UI

If no conversation_id:
  Start with empty conversation
  → First message will create new conversation
```

### 3. Clear Conversation

```
Frontend:
User Action → DELETE /api/conversations/{id}

Backend:
Receive Request → Find Conversation in DB
→ CASCADE DELETE removes all messages
→ Return 204 No Content

Frontend:
Clear localStorage → Reset conversation_id to null
→ Clear UI messages
```

### 4. Context Window Management

```
Backend (on every AI request):
Query: SELECT * FROM messages
       WHERE conversation_id = ?
       ORDER BY timestamp DESC
       LIMIT 20

Transform to LangChain format:
[{role: 'user', content: '...'}, {role: 'assistant', content: '...'}]
→ Pass to LangChain ConversationChain
```

---

## Implementation Notes

### Database Migrations (Alembic)

```python
# migrations/versions/001_create_conversations_messages.py
def upgrade():
    op.create_table(
        'conversations',
        sa.Column('id', UUID(), server_default=sa.text('gen_random_uuid()'), primary_key=True),
        sa.Column('user_id', UUID(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('NOW()'))
    )

    op.create_table(
        'messages',
        sa.Column('id', UUID(), server_default=sa.text('gen_random_uuid()'), primary_key=True),
        sa.Column('conversation_id', UUID(), sa.ForeignKey('conversations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('sender', sa.String(10), nullable=False),
        sa.Column('timestamp', sa.DateTime(timezone=True), server_default=sa.text('NOW()')),
        sa.Column('status', sa.String(20), server_default='sent'),
        sa.Column('metadata', JSONB(), server_default='{}'),
        sa.CheckConstraint("char_length(content) >= 1 AND char_length(content) <= 5000"),
        sa.CheckConstraint("sender IN ('user', 'ai')"),
        sa.CheckConstraint("status IN ('sending', 'sent', 'error')")
    )

    op.create_index('idx_messages_conversation', 'messages', ['conversation_id', 'timestamp'])
```

### Frontend Timestamp Formatting

```javascript
// frontend/src/utils/formatTimestamp.js
export function formatTimestamp(isoString) {
  return new Intl.DateTimeFormat('en-US', {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  }).format(new Date(isoString));
}
```

### Backend Context Window Query

```python
# backend/app/services/conversation_service.py
def get_context_messages(db: Session, conversation_id: UUID, window_size: int = 20):
    """Fetch recent messages for AI context window"""
    messages = db.query(Message)\
        .filter_by(conversation_id=conversation_id)\
        .order_by(Message.timestamp.desc())\
        .limit(window_size)\
        .all()

    # Reverse to chronological order for LangChain
    return [
        {'role': 'user' if m.sender == 'user' else 'assistant', 'content': m.content}
        for m in reversed(messages)
    ]
```

---

## Edge Cases Handled

| Edge Case | Handling Strategy |
|-----------|-------------------|
| Empty message submission | Database CHECK constraint + Pydantic validation (FR-010) |
| Message exceeds 5000 chars | Database CHECK constraint + Pydantic Field validation |
| Database connection failure | FastAPI exception handlers return 503 Service Unavailable |
| Concurrent requests | PostgreSQL transaction isolation prevents race conditions |
| Invalid conversation_id | 404 Not Found if conversation doesn't exist |
| Message ordering | Database timestamp + index ensures chronological order |
| Orphaned messages | CASCADE DELETE ensures cleanup when conversation deleted |
| AI service timeout | 30-second timeout in LangChain config (FR-009) |

---

## Future Considerations (Deferred)

- **User accounts**: `user_id` column already present, add users table and auth
- **Message editing**: Add `edited_at TIMESTAMP`, track edit history in metadata JSONB
- **Message deletion**: Soft delete with `deleted_at` timestamp
- **Conversation metadata**: Use existing metadata JSONB for tags, titles, summaries
- **Rich content**: Add `content_type` field ('text', 'markdown', 'code')
- **Reactions/feedback**: New `message_reactions` table with user_id, reaction_type
- **Vector search**: Enable `pgvector` extension for semantic search
- **Multi-model support**: Store model version in message.metadata JSONB

---

## Summary

This data model provides:
- ✅ Production-ready PostgreSQL schema with constraints and indexes
- ✅ SQLAlchemy ORM models with relationships
- ✅ Pydantic schemas for API validation
- ✅ Support for all functional requirements (FR-001 through FR-013)
- ✅ Handles edge cases with database constraints
- ✅ Future-proofed with user_id and metadata fields
- ✅ Testable (separate models, schemas, and business logic)
- ✅ Type-safe (Pydantic enforces types at runtime)

**Next**: Define FastAPI REST API contracts in contracts/
