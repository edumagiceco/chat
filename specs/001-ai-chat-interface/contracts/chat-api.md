# Chat API Contract (FastAPI Backend)

**Feature**: AI Chat Interface
**Date**: 2025-10-19 (Updated for full-stack architecture)
**Version**: 2.0.0
**Protocol**: HTTP/REST
**Format**: JSON
**Backend**: FastAPI with LangChain integration

## Overview

This contract defines the REST API between the React frontend and FastAPI backend. The backend manages conversation persistence in PostgreSQL and AI integration via LangChain.

**Key Changes from v1.0.0**:
- Conversation management endpoints (create, get, delete)
- Message persistence with conversation_id
- LangChain handles AI integration server-side
- Database-backed storage replaces localStorage

---

## Base URL

```
Development: http://localhost:8000
Production: https://api.your-domain.com
```

---

## Endpoints

### 1. POST /api/chat

Send a user message and receive AI response.

**Request**:

```http
POST /api/chat
Content-Type: application/json
```

**Request Body**:
```json
{
  "conversation_id": "550e8400-e29b-41d4-a716-446655440000",  // Optional: null for new conversation
  "content": "What is photosynthesis?"
}
```

**Request Schema (Pydantic)**:
```python
class ChatRequest(BaseModel):
    conversation_id: UUID | None = None
    content: str = Field(..., min_length=1, max_length=5000)
```

**Response (Success)**:

```http
HTTP/1.1 200 OK
Content-Type: application/json
```

```json
{
  "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_message": {
    "id": "msg-uuid-1",
    "content": "What is photosynthesis?",
    "sender": "user",
    "timestamp": "2025-10-19T10:30:00Z",
    "status": "sent"
  },
  "ai_message": {
    "id": "msg-uuid-2",
    "content": "Photosynthesis is the process by which plants...",
    "sender": "ai",
    "timestamp": "2025-10-19T10:30:05Z",
    "status": "sent"
  }
}
```

**Response Schema (Pydantic)**:
```python
class ChatResponse(BaseModel):
    conversation_id: UUID
    user_message: MessageResponse
    ai_message: MessageResponse

class MessageResponse(BaseModel):
    id: UUID
    content: str
    sender: Literal['user', 'ai']
    timestamp: datetime
    status: Literal['sending', 'sent', 'error']

    class Config:
        from_attributes = True
```

**Error Responses**:

| Status | Error Code | Retryable | Description |
|--------|------------|-----------|-------------|
| 400 | `INVALID_REQUEST` | No | Empty content or validation failure |
| 404 | `CONVERSATION_NOT_FOUND` | No | conversation_id doesn't exist |
| 429 | `RATE_LIMIT_EXCEEDED` | Yes | Too many requests |
| 500 | `AI_SERVICE_ERROR` | Yes | LangChain/AI service failure |
| 503 | `DATABASE_UNAVAILABLE` | Yes | PostgreSQL connection failure |
| 504 | `AI_TIMEOUT` | Yes | AI response exceeded 30 seconds |

**Example Error Response**:
```json
{
  "detail": {
    "code": "AI_SERVICE_ERROR",
    "message": "Failed to generate AI response after 1 retry",
    "retryable": true
  }
}
```

---

### 2. GET /api/conversations/{conversation_id}/messages

Retrieve all messages for a conversation.

**Request**:

```http
GET /api/conversations/550e8400-e29b-41d4-a716-446655440000/messages
```

**Query Parameters**:
| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `limit` | int | No | 100 | Max messages to return |
| `offset` | int | No | 0 | Pagination offset |

**Response (Success)**:

```http
HTTP/1.1 200 OK
Content-Type: application/json
```

```json
{
  "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
  "messages": [
    {
      "id": "msg-uuid-1",
      "content": "What is photosynthesis?",
      "sender": "user",
      "timestamp": "2025-10-19T10:30:00Z",
      "status": "sent"
    },
    {
      "id": "msg-uuid-2",
      "content": "Photosynthesis is...",
      "sender": "ai",
      "timestamp": "2025-10-19T10:30:05Z",
      "status": "sent"
    }
  ],
  "total": 2
}
```

**Response Schema**:
```python
class MessagesListResponse(BaseModel):
    conversation_id: UUID
    messages: list[MessageResponse]
    total: int
```

**Error Responses**:
| Status | Error Code | Description |
|--------|------------|-------------|
| 404 | `CONVERSATION_NOT_FOUND` | conversation_id doesn't exist |

---

### 3. GET /api/conversations/{conversation_id}

Get conversation metadata.

**Request**:

```http
GET /api/conversations/550e8400-e29b-41d4-a716-446655440000
```

**Response (Success)**:

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "created_at": "2025-10-19T10:30:00Z",
  "updated_at": "2025-10-19T10:35:00Z",
  "message_count": 6
}
```

**Response Schema**:
```python
class ConversationResponse(BaseModel):
    id: UUID
    created_at: datetime
    updated_at: datetime
    message_count: int
```

---

### 4. DELETE /api/conversations/{conversation_id}

Delete a conversation and all its messages (FR-008: New Conversation).

**Request**:

```http
DELETE /api/conversations/550e8400-e29b-41d4-a716-446655440000
```

**Response (Success)**:

```http
HTTP/1.1 204 No Content
```

**Error Responses**:
| Status | Error Code | Description |
|--------|------------|-------------|
| 404 | `CONVERSATION_NOT_FOUND` | conversation_id doesn't exist |

---

### 5. POST /api/conversations

Explicitly create a new conversation (optional - POST /api/chat creates implicitly).

**Request**:

```http
POST /api/conversations
Content-Type: application/json
```

**Request Body**:
```json
{}
```

**Response (Success)**:

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "created_at": "2025-10-19T10:30:00Z",
  "updated_at": "2025-10-19T10:30:00Z",
  "message_count": 0
}
```

---

## Backend Implementation Notes

### LangChain Integration

```python
# backend/app/services/ai_service.py
from langchain.chat_models import ChatOpenAI
from langchain.memory import ConversationBufferWindowMemory
from langchain.chains import ConversationChain

class AIService:
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4",
            temperature=0.7,
            request_timeout=30  # 30-second timeout per FR-009
        )

    async def get_response(self, messages: list[dict]) -> str:
        """
        Generate AI response given conversation context

        Args:
            messages: List of dicts with 'role' and 'content' keys
                     (last 20 messages from database)

        Returns:
            AI-generated response string

        Raises:
            TimeoutError: If request exceeds 30 seconds
            Exception: If LangChain/OpenAI fails
        """
        # Build context from messages (already sliced to 20 by service)
        context = "\n".join([
            f"{msg['role']}: {msg['content']}"
            for msg in messages
        ])

        try:
            response = await self.llm.ainvoke(context)
            return response.content
        except Exception as e:
            # Log error, implement retry logic
            raise
```

### Context Window Management

```python
# backend/app/services/conversation_service.py
from sqlalchemy.orm import Session
from app.models import Message

def get_recent_messages(db: Session, conversation_id: UUID, limit: int = 20):
    """Fetch last N messages for AI context window (FR-003)"""
    messages = db.query(Message)\
        .filter_by(conversation_id=conversation_id)\
        .order_by(Message.timestamp.desc())\
        .limit(limit)\
        .all()

    # Reverse to chronological order
    return [
        {
            'role': 'user' if m.sender == 'user' else 'assistant',
            'content': m.content
        }
        for m in reversed(messages)
    ]
```

### Retry Logic (FR-009)

```python
# backend/app/services/ai_service.py
import asyncio

async def get_response_with_retry(self, messages: list[dict], retries: int = 1) -> str:
    """
    Get AI response with automatic retry on failure

    Per FR-009: Retry once automatically on failure
    """
    for attempt in range(retries + 1):
        try:
            return await self.get_response(messages)
        except Exception as e:
            if attempt < retries:
                await asyncio.sleep(1)  # 1-second backoff
                continue
            raise  # Re-raise after all retries exhausted
```

---

## Frontend Implementation Notes

### API Client

```javascript
// frontend/src/services/apiClient.js
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export async function sendMessage(conversationId, content) {
  const response = await fetch(`${API_BASE_URL}/api/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      conversation_id: conversationId,
      content
    })
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail?.message || 'Failed to send message');
  }

  return await response.json();
}

export async function getMessages(conversationId) {
  const response = await fetch(
    `${API_BASE_URL}/api/conversations/${conversationId}/messages`
  );

  if (!response.ok) {
    if (response.status === 404) return { messages: [], total: 0 };
    throw new Error('Failed to fetch messages');
  }

  return await response.json();
}

export async function deleteConversation(conversationId) {
  const response = await fetch(
    `${API_BASE_URL}/api/conversations/${conversationId}`,
    { method: 'DELETE' }
  );

  if (!response.ok && response.status !== 404) {
    throw new Error('Failed to delete conversation');
  }
}
```

---

## CORS Configuration

```python
# backend/app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## Security Considerations

1. **API Key Management**: OpenAI/Anthropic API keys stored in `.env`, never exposed to frontend
2. **Rate Limiting**: Implement per-IP rate limiting (e.g., 60 requests/minute)
3. **Input Validation**: Pydantic models enforce constraints before database write
4. **SQL Injection**: SQLAlchemy ORM prevents injection attacks
5. **CORS**: Restrict `allow_origins` to production frontend domain
6. **Content Filtering**: Consider implementing content moderation before AI queries

---

## Performance Targets

| Metric | Target | Requirement |
|--------|--------|-------------|
| **POST /api/chat (p50)** | < 5 seconds | SC-002 |
| **POST /api/chat (p95)** | < 10 seconds | SC-002 |
| **GET /api/conversations/{id}/messages** | < 500ms | - |
| **DELETE /api/conversations/{id}** | < 200ms | - |
| **Database query time** | < 100ms | - |
| **AI timeout** | 30 seconds | FR-009 |

---

## Testing Contract

### Example Integration Tests

```python
# backend/tests/test_chat_api.py
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_send_message_creates_conversation():
    """Test POST /api/chat creates new conversation when conversation_id is None"""
    response = client.post("/api/chat", json={
        "conversation_id": None,
        "content": "Hello, AI!"
    })

    assert response.status_code == 200
    data = response.json()
    assert "conversation_id" in data
    assert data["user_message"]["content"] == "Hello, AI!"
    assert data["ai_message"]["sender"] == "ai"

def test_get_messages():
    """Test GET /api/conversations/{id}/messages retrieves all messages"""
    # Create conversation first
    chat_response = client.post("/api/chat", json={
        "content": "Test message"
    })
    conversation_id = chat_response.json()["conversation_id"]

    # Fetch messages
    response = client.get(f"/api/conversations/{conversation_id}/messages")
    assert response.status_code == 200
    data = response.json()
    assert len(data["messages"]) == 2  # user + ai message
```

---

## Change Log

| Version | Date | Changes |
|---------|------|---------|
| 2.0.0 | 2025-10-19 | Full-stack architecture: Added conversation endpoints, PostgreSQL persistence, LangChain integration |
| 1.0.0 | 2025-10-19 | Initial contract (frontend-only vanilla JS) |

---

## Summary

This contract provides:
- ✅ RESTful API design with clear endpoints
- ✅ Conversation persistence with PostgreSQL
- ✅ LangChain integration for AI responses
- ✅ Pydantic schemas for type safety
- ✅ Error handling with retryable codes
- ✅ Context window management (20 messages per FR-003)
- ✅ Retry logic (FR-009)
- ✅ Performance targets aligned with success criteria
- ✅ Security best practices
- ✅ CORS configuration for frontend/backend separation

**Next**: Update quickstart.md with React + FastAPI setup instructions.
