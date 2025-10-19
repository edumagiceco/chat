# Research: AI Chat Interface (UPDATED: Full-Stack Architecture)

**Date**: 2025-10-19 (Updated with new tech stack)
**Feature**: AI Chat Interface
**Purpose**: Resolve technical unknowns and select appropriate technologies for production-ready system

## Architecture Change Rationale

**Previous Decision**: Vanilla JavaScript (client-only)
**New Decision**: React + FastAPI + PostgreSQL + LangChain

**Reasons for Change**:
- **Scalability**: Need persistent storage beyond localStorage (multi-device, user accounts potential)
- **AI Integration**: LangChain provides robust tooling for context management, memory, and prompt engineering
- **Production Requirements**: PostgreSQL enables proper data persistence, multi-user support, conversation history
- **Developer Experience**: React's component model scales better than vanilla JS as features grow
- **Backend Logic**: FastAPI needed for secure API key management, rate limiting, and business logic

## Research Questions

### 1. Frontend Framework Selection

**Question**: Which frontend framework best balances productivity and complexity?

**Decision**: React 18+ with Vite

**Rationale**:
- **Component reusability**: Message, MessageList naturally map to React components
- **State management**: Built-in hooks (useState, useContext) sufficient for chat state
- **Ecosystem**: Rich library ecosystem for UI components, form handling, routing
- **Developer familiarity**: Most widely adopted framework, easier to hire/onboard
- **Vite**: Fast HMR, modern build tool, TypeScript support out-of-box

**Alternatives Considered**:
- **Vanilla JS**: Rejected - doesn't scale well beyond MVP, manual DOM management error-prone
- **Vue**: Viable alternative but smaller ecosystem for enterprise tooling
- **Svelte**: Excellent performance but less mature ecosystem
- **Next.js**: Deferred - SSR not needed for chat interface, adds complexity

**Implementation Notes**:
- Use ES6 modules (`import`/`export`) for code organization
- Leverage modern APIs: `fetch()`, `localStorage`, `async/await`
- Consider adding build tooling later if complexity grows beyond ~1000 LOC

---

### 2. Backend Framework Selection

**Question**: Which Python web framework for AI chat backend?

**Decision**: FastAPI 0.104+

**Rationale**:
- **Async support**: Native async/await for concurrent AI requests
- **Auto documentation**: OpenAPI (Swagger) docs generated automatically
- **Type safety**: Pydantic models for request/response validation
- **Performance**: One of the fastest Python frameworks (Starlette + uvicorn)
- **WebSocket support**: Built-in for potential real-time streaming later
- **LangChain integration**: Well-documented FastAPI + LangChain patterns

**Alternatives Considered**:
- **Flask**: Rejected - lacks native async, slower performance, less modern
- **Django**: Rejected - too heavy for API-only service, ORM overkill
- **Sanic**: Viable but smaller ecosystem than FastAPI

### 3. Database Selection

**Question**: Which database for conversation persistence?

**Decision**: PostgreSQL 15+ with SQLAlchemy 2.0

**Rationale**:
- **Relational model**: Conversations → Messages natural one-to-many relationship
- **ACID compliance**: Ensures data consistency for message ordering
- **JSON support**: `JSONB` columns for flexible metadata/context storage
- **Full-text search**: Built-in for future message search feature
- **Scalability**: Proven at scale, mature ecosystem
- **pgvector extension**: Vector similarity search for RAG/embeddings later

**Schema Design**:
```sql
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID,  -- nullable for anonymous users
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID REFERENCES conversations(id) ON DELETE CASCADE,
    content TEXT NOT NULL CHECK (length(content) <= 5000),
    sender VARCHAR(10) NOT NULL CHECK (sender IN ('user', 'ai')),
    timestamp TIMESTAMP DEFAULT NOW(),
    status VARCHAR(20) DEFAULT 'sent',
    metadata JSONB DEFAULT '{}'::jsonb
);

CREATE INDEX idx_messages_conversation ON messages(conversation_id, timestamp);
```

**Alternatives Considered**:
- **MongoDB**: Rejected - relational model fits better, PostgreSQL JSON support sufficient
- **SQLite**: Rejected - not production-ready for multi-user concurrent writes
- **MySQL**: Viable but PostgreSQL has better JSON/full-text support

### 4. AI Framework Selection

**Question**: How to manage LLM integration and context?

**Decision**: LangChain with OpenAI/Anthropic models

**Rationale**:
- **Context management**: Built-in ConversationBufferWindowMemory for 20-message window
- **Prompt templates**: Structured prompts with variable injection
- **Model abstraction**: Easy to switch between OpenAI, Anthropic, local models
- **Streaming support**: Token-by-token streaming for better UX
- **Callbacks**: Monitor token usage, latency, errors
- **Production-ready**: Battle-tested in production apps

**Implementation Pattern**:
```python
from langchain.chat_models import ChatOpenAI
from langchain.memory import ConversationBufferWindowMemory
from langchain.chains import ConversationChain

# 20-message context window (FR-003)
memory = ConversationBufferWindowMemory(k=20, return_messages=True)

llm = ChatOpenAI(
    model="gpt-4",
    temperature=0.7,
    request_timeout=30  # 30-second timeout per spec
)

chain = ConversationChain(llm=llm, memory=memory)
```

**Alternatives Considered**:
- **Direct OpenAI SDK**: Rejected - manual context management, no abstraction
- **Haystack**: Good for RAG but overkill for simple chat
- **LlamaIndex**: Better for document Q&A than conversational AI

### 5. Dependency Management

**Question**: How do we manage dependencies in the new full-stack architecture?

**Decision**: npm for frontend, pip with Poetry for backend

**Frontend Dependencies (React Stack)**:
```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.0.0",
    "vite": "^4.4.0",
    "eslint": "^8.45.0",
    "prettier": "^3.0.0"
  }
}
```

**Backend Dependencies (Python Stack)**:
```toml
[tool.poetry.dependencies]
python = "^3.11"
fastapi = "^0.104.0"
uvicorn = {extras = ["standard"], version = "^0.24.0"}
sqlalchemy = "^2.0.0"
psycopg2-binary = "^2.9.9"
langchain = "^0.1.0"
openai = "^1.3.0"
anthropic = "^0.7.0"
pydantic = "^2.5.0"
python-dotenv = "^1.0.0"

[tool.poetry.group.dev.dependencies]
pytest = "^7.4.0"
black = "^23.12.0"
ruff = "^0.1.0"
```

**Justification Against YAGNI Principle**:
- **Production Requirements**: Database persistence, API security, multi-user support justify full-stack approach
- **AI Integration Complexity**: LangChain reduces boilerplate for context management vs. manual implementation
- **Developer Productivity**: React component model + FastAPI auto-docs faster than vanilla alternatives at scale
- **Maintainability**: TypeScript + Pydantic provide type safety reducing runtime errors

---

### 6. Testing Framework

**Question**: Which testing tools for React + FastAPI stack?

**Decision**: Vitest + React Testing Library for frontend, pytest for backend

**Frontend Testing**:
```javascript
// Vitest + React Testing Library
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { ChatInterface } from './ChatInterface';

test('user can send message and receive AI response', async () => {
  render(<ChatInterface />);
  const input = screen.getByPlaceholderText(/ask a question/i);
  await userEvent.type(input, 'What is photosynthesis?');
  await userEvent.keyboard('{Enter}');

  expect(await screen.findByText(/photosynthesis/i)).toBeInTheDocument();
});
```

**Backend Testing**:
```python
# pytest with FastAPI TestClient
from fastapi.testclient import TestClient
from app.main import app

def test_chat_endpoint():
    client = TestClient(app)
    response = client.post("/api/chat", json={
        "messages": [{"role": "user", "content": "Hello"}]
    })
    assert response.status_code == 200
    assert "content" in response.json()
```

**Rationale**:
- **Vitest**: Vite-native, fast, similar API to Jest
- **React Testing Library**: Encourages testing user behavior vs. implementation details
- **pytest**: Python standard, excellent fixture system for database setup/teardown
- **Integration Tests**: End-to-end with Playwright for critical user journeys

---

### 7. State Management Approach

**Question**: How do we manage state in React + FastAPI architecture?

**Decision**: React Context + Hooks for frontend, PostgreSQL for backend persistence

**Frontend State Management**:
```javascript
// contexts/ChatContext.jsx
import { createContext, useContext, useState, useEffect } from 'react';

const ChatContext = createContext();

export function ChatProvider({ children }) {
  const [messages, setMessages] = useState([]);
  const [conversationId, setConversationId] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  const sendMessage = async (content) => {
    setIsLoading(true);
    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          conversation_id: conversationId,
          content
        })
      });
      const data = await response.json();
      setMessages(prev => [...prev, data.user_message, data.ai_message]);
      setConversationId(data.conversation_id);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <ChatContext.Provider value={{ messages, sendMessage, isLoading }}>
      {children}
    </ChatContext.Provider>
  );
}

export const useChat = () => useContext(ChatContext);
```

**Backend State Management**:
```python
# app/services/conversation_service.py
from sqlalchemy.orm import Session
from app.models import Conversation, Message
from app.services.ai_service import get_ai_response

async def send_message(
    db: Session,
    conversation_id: str | None,
    content: str
) -> dict:
    # Get or create conversation
    if conversation_id:
        conversation = db.query(Conversation).get(conversation_id)
    else:
        conversation = Conversation()
        db.add(conversation)
        db.commit()

    # Save user message
    user_msg = Message(
        conversation_id=conversation.id,
        content=content,
        sender='user'
    )
    db.add(user_msg)
    db.commit()

    # Get AI response with context window
    recent_messages = db.query(Message)\
        .filter_by(conversation_id=conversation.id)\
        .order_by(Message.timestamp.desc())\
        .limit(20)\
        .all()

    ai_content = await get_ai_response(recent_messages)

    # Save AI message
    ai_msg = Message(
        conversation_id=conversation.id,
        content=ai_content,
        sender='ai'
    )
    db.add(ai_msg)
    db.commit()

    return {
        'conversation_id': str(conversation.id),
        'user_message': user_msg.dict(),
        'ai_message': ai_msg.dict()
    }
```

**Rationale**:
- **React Context**: Sufficient for global chat state without Redux complexity
- **Custom Hooks**: Encapsulate API logic (`useChat`, `useConversation`)
- **Server as Source of Truth**: PostgreSQL ensures data consistency across devices/sessions
- **Optimistic Updates**: Add user message to UI immediately, sync with server response

---

## Summary

| Decision Area | Selected Approach | Justification |
|---------------|-------------------|---------------|
| **Frontend** | React 18+ with Vite | Component reusability, rich ecosystem, developer familiarity |
| **Backend** | FastAPI 0.104+ | Async support, auto-docs, type safety, WebSocket-ready |
| **Database** | PostgreSQL 15+ | ACID compliance, JSONB support, pgvector for future RAG |
| **AI Framework** | LangChain | Context management, model abstraction, streaming support |
| **State Management** | React Context + PostgreSQL | Simple frontend state, server as source of truth |
| **Testing** | Vitest + pytest | Vite-native frontend testing, Python standard backend testing |
| **Dependencies** | npm + Poetry | Modern package management, lock files for reproducibility |

**Architecture Justification**:
While the new stack increases complexity compared to vanilla JS, it provides:
1. **Production-ready persistence** (PostgreSQL vs. localStorage)
2. **Scalability** (API backend enables multi-device, future user accounts)
3. **AI framework benefits** (LangChain reduces 200+ LOC of manual context management)
4. **Type safety** (Pydantic models prevent runtime errors)
5. **Developer velocity** (React components + FastAPI auto-docs faster at scale)

**Next Phase**: Update plan.md, data-model.md, contracts/, and regenerate tasks.md for full-stack implementation.
