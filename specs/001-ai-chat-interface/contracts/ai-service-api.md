# AI Service API Contract

**Feature**: AI Chat Interface
**Date**: 2025-10-19
**Version**: 1.0.0
**Protocol**: HTTP/REST
**Format**: JSON

## Overview

This contract defines the interface between the AI Chat frontend and the AI service backend. The frontend sends conversation context and receives AI-generated responses.

**Key Requirements** (from spec.md):
- FR-003: Send user questions with conversation history (max 20 messages)
- FR-009: Automatic retry once on failure
- Timeout: 30 seconds
- Context window: Most recent 20 messages

---

## Endpoint

### POST /api/chat

Generate an AI response given conversation context.

**Request**:

```http
POST /api/chat
Content-Type: application/json
```

**Request Body**:
```json
{
  "messages": [
    {
      "role": "user",
      "content": "What is photosynthesis?"
    },
    {
      "role": "assistant",
      "content": "Photosynthesis is the process..."
    },
    {
      "role": "user",
      "content": "Can you explain it in simpler terms?"
    }
  ],
  "options": {
    "temperature": 0.7,
    "max_tokens": 500
  }
}
```

**Request Schema**:
| Field | Type | Required | Constraints | Description |
|-------|------|----------|-------------|-------------|
| `messages` | array | Yes | 1-20 items | Conversation context |
| `messages[].role` | string | Yes | "user" \| "assistant" | Message sender |
| `messages[].content` | string | Yes | 1-5000 chars | Message text |
| `options` | object | No | - | AI generation parameters |
| `options.temperature` | number | No | 0.0-1.0 | Creativity (default: 0.7) |
| `options.max_tokens` | number | No | 1-2000 | Max response length (default: 500) |

**Validation**:
- `messages` array must not be empty
- Last message should be from `role: "user"` (the question being answered)
- `content` must not exceed 5000 characters (per spec assumption)
- If more than 20 messages provided, backend should use only the most recent 20

---

**Response (Success)**:

```http
HTTP/1.1 200 OK
Content-Type: application/json
```

```json
{
  "response": {
    "content": "Photosynthesis in simple terms: plants use sunlight to make food from air and water.",
    "role": "assistant",
    "timestamp": 1697712005000
  },
  "metadata": {
    "model": "gpt-4",
    "tokens_used": 42,
    "processing_time_ms": 1234
  }
}
```

**Response Schema (Success)**:
| Field | Type | Description |
|-------|------|-------------|
| `response.content` | string | AI-generated answer |
| `response.role` | string | Always "assistant" |
| `response.timestamp` | number | Unix timestamp (ms) when response was generated |
| `metadata.model` | string | AI model used (informational) |
| `metadata.tokens_used` | number | Token count (for billing/monitoring) |
| `metadata.processing_time_ms` | number | Server processing time |

---

**Response (Error)**:

```http
HTTP/1.1 503 Service Unavailable
Content-Type: application/json
```

```json
{
  "error": {
    "code": "AI_SERVICE_UNAVAILABLE",
    "message": "AI service is temporarily unavailable. Please try again.",
    "retryable": true
  }
}
```

**Response Schema (Error)**:
| Field | Type | Description |
|-------|------|-------------|
| `error.code` | string | Machine-readable error code |
| `error.message` | string | Human-readable error message |
| `error.retryable` | boolean | Whether client should retry |

**Error Codes**:
| Code | HTTP Status | Retryable | Description |
|------|-------------|-----------|-------------|
| `INVALID_REQUEST` | 400 | No | Malformed request body or validation failure |
| `RATE_LIMIT_EXCEEDED` | 429 | Yes | Too many requests, retry after backoff |
| `AI_SERVICE_UNAVAILABLE` | 503 | Yes | Upstream AI service down or timeout |
| `INTERNAL_SERVER_ERROR` | 500 | Yes | Unexpected server error |
| `CONTEXT_TOO_LARGE` | 413 | No | Messages exceed token limit |

---

## Client Implementation Notes

### Timeout Handling
```javascript
const controller = new AbortController();
const timeoutId = setTimeout(() => controller.abort(), 30000); // 30s timeout

try {
  const response = await fetch('/api/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ messages: contextMessages }),
    signal: controller.signal
  });

  clearTimeout(timeoutId);

  if (!response.ok) {
    throw new Error(`HTTP ${response.status}`);
  }

  return await response.json();
} catch (error) {
  if (error.name === 'AbortError') {
    // Handle timeout (show user "Request timed out" message)
  }
  throw error;
} finally {
  clearTimeout(timeoutId);
}
```

### Retry Logic (FR-009: Automatic retry once)
```javascript
async function queryAI(messages, retries = 1) {
  try {
    const response = await fetchWithTimeout('/api/chat', {
      method: 'POST',
      body: JSON.stringify({ messages })
    });

    if (!response.ok) {
      const error = await response.json();
      if (error.error?.retryable && retries > 0) {
        // Wait 1 second before retry
        await new Promise(resolve => setTimeout(resolve, 1000));
        return queryAI(messages, retries - 1);
      }
      throw new Error(error.error?.message || 'AI service error');
    }

    return await response.json();
  } catch (error) {
    if (retries > 0 && error.name !== 'AbortError') {
      await new Promise(resolve => setTimeout(resolve, 1000));
      return queryAI(messages, retries - 1);
    }
    throw error;
  }
}
```

### Context Window Slicing
```javascript
function prepareContext(conversation) {
  // Take last 20 messages, convert to API format
  return conversation.messages
    .slice(-20)
    .map(msg => ({
      role: msg.sender === 'user' ? 'user' : 'assistant',
      content: msg.content
    }));
}
```

---

## Security Considerations

1. **Input Validation**: Backend MUST validate all inputs (message length, array size, role values)
2. **Rate Limiting**: Implement per-IP or per-session rate limits to prevent abuse
3. **Content Filtering**: Backend SHOULD filter harmful/inappropriate content before passing to AI
4. **API Keys**: AI service API keys MUST NOT be exposed to frontend (backend-only)
5. **CORS**: Configure appropriate CORS headers if frontend/backend on different domains

---

## Performance Expectations

| Metric | Target | Measured By |
|--------|--------|-------------|
| **Response Time (p50)** | < 5 seconds | `metadata.processing_time_ms` |
| **Response Time (p95)** | < 10 seconds | Per SC-002 in spec |
| **Timeout** | 30 seconds | Client-side `AbortController` |
| **Availability** | > 95% | Per SC-001 (95% success rate) |
| **Error Display** | < 2 seconds | Per SC-004 |

---

## Testing Contract

### Example Test Cases

**Test 1: Simple Question**
```javascript
Request:
{
  "messages": [
    { "role": "user", "content": "What is 2+2?" }
  ]
}

Expected Response:
{
  "response": {
    "content": "2+2 equals 4.",
    "role": "assistant",
    "timestamp": <number>
  },
  "metadata": { ... }
}
```

**Test 2: Context Awareness**
```javascript
Request:
{
  "messages": [
    { "role": "user", "content": "What is photosynthesis?" },
    { "role": "assistant", "content": "Photosynthesis is..." },
    { "role": "user", "content": "What about it?" }  // Should reference photosynthesis
  ]
}

Expected: Response should demonstrate understanding of "it" = photosynthesis
```

**Test 3: Error Handling**
```javascript
Request:
{
  "messages": [
    { "role": "user", "content": "" }  // Empty content
  ]
}

Expected Response:
HTTP 400 Bad Request
{
  "error": {
    "code": "INVALID_REQUEST",
    "message": "Message content cannot be empty",
    "retryable": false
  }
}
```

**Test 4: Timeout**
```javascript
// Simulate slow backend (> 30 seconds)
Expected: Client aborts request, shows timeout error to user
```

---

## Future Enhancements (Deferred)

- **Streaming**: Server-Sent Events (SSE) for real-time token streaming
- **Multimodal**: Support for image inputs in messages
- **Function calling**: Allow AI to trigger app functions
- **Conversation IDs**: Track conversations server-side for analytics
- **Model selection**: Let user choose AI model (GPT-3.5, GPT-4, etc.)

---

## Change Log

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2025-10-19 | Initial contract definition |

---

## Summary

This contract provides:
- ✅ Clear request/response schema
- ✅ Error handling with retryable codes
- ✅ Timeout and retry specifications (per FR-009)
- ✅ Context window slicing (20 messages per FR-003)
- ✅ Performance targets aligned with success criteria
- ✅ Security considerations
- ✅ Test cases for validation

**Next**: Create quickstart.md guide for developers.
