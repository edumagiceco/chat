---
description: "Task list for AI Chat Interface implementation (Full-Stack: React + FastAPI + PostgreSQL + LangChain)"
---

# Tasks: AI Chat Interface

**Input**: Design documents from `/specs/001-ai-chat-interface/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/
**Architecture**: React 18+ (frontend) + FastAPI (backend) + PostgreSQL + LangChain

**Tests**: Tests are OPTIONAL per spec.md - not included unless explicitly requested

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`
- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions
- **Frontend**: `frontend/src/` for React code
- **Backend**: `backend/app/` for FastAPI code
- Paths shown below follow the structure defined in plan.md

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and directory structure

- [x] T001 Create frontend/ and backend/ directory structure per plan.md
- [x] T002 Create docker-compose.yml with PostgreSQL 15+ service configuration
- [x] T003 [P] Create frontend/package.json with React, Vite, and dev dependencies
- [x] T004 [P] Create backend/pyproject.toml with FastAPI, SQLAlchemy, LangChain, and Poetry dependencies
- [x] T005 [P] Create frontend/vite.config.js with React plugin and proxy to backend
- [x] T006 [P] Create frontend/index.html as Vite entry point
- [x] T007 [P] Create backend/.env.example with DATABASE_URL, OPENAI_API_KEY placeholders
- [x] T008 [P] Create .gitignore for Node.js (frontend) and Python (backend) artifacts
- [x] T009 Create README.md with setup instructions for Docker Compose + Vite + FastAPI

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Database & Backend Foundation

- [x] T010 [P] Create backend/app/database.py with SQLAlchemy engine and session factory
- [x] T011 [P] Create backend/app/models.py with Conversation and Message SQLAlchemy models per data-model.md
- [x] T012 [P] Create backend/app/schemas.py with Pydantic request/response models per contracts/chat-api.md
- [x] T013 Create backend/migrations/ directory and initialize Alembic for database migrations
- [x] T014 Create Alembic migration 001_create_conversations_messages.py per data-model.md schema
- [x] T015 [P] Create backend/app/dependencies.py with get_db() FastAPI dependency injection
- [x] T016 [P] Create backend/app/services/ai_service.py with LangChain ChatOpenAI integration
- [x] T017 [P] Create backend/app/services/conversation_service.py with get_recent_messages() function
- [x] T018 Create backend/app/main.py with FastAPI app instance and CORS middleware

### Frontend Foundation

- [x] T019 [P] Create frontend/src/main.jsx as React + Vite entry point
- [x] T020 [P] Create frontend/src/App.jsx as root React component
- [x] T021 [P] Create frontend/src/services/apiClient.js with fetch wrappers for backend API
- [x] T022 [P] Create frontend/src/contexts/ChatContext.jsx with React Context for chat state
- [x] T023 [P] Create frontend/src/hooks/useChat.js custom hook for sendMessage() logic

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Ask Question and Get Answer (Priority: P1) 🎯 MVP

**Goal**: Enable users to type a question, send it to AI, and receive an answer displayed in the chat interface

**Independent Test**: User can open the interface, type "What is photosynthesis?" and receive a coherent answer. Both question and answer appear in the conversation history.

### Backend Implementation for User Story 1

- [x] T024 [US1] Create backend/app/routers/chat.py with POST /api/chat endpoint per contracts/chat-api.md
- [x] T025 [US1] Implement sendMessage logic in backend/app/routers/chat.py: save user message, call LangChain, save AI response
- [x] T026 [US1] Add retry logic with 1 automatic retry in backend/app/services/ai_service.py (FR-009)
- [x] T027 [US1] Add 30-second timeout to LangChain ChatOpenAI config in ai_service.py (FR-009)
- [x] T028 [US1] Register chat router in backend/app/main.py

### Frontend Implementation for User Story 1

- [x] T029 [P] [US1] Create frontend/src/components/Message.jsx component for rendering individual messages
- [x] T030 [P] [US1] Create frontend/src/components/MessageList.jsx component for rendering conversation history
- [x] T031 [P] [US1] Create frontend/src/components/MessageInput.jsx component with form handling and Enter key support (FR-013)
- [x] T032 [US1] Create frontend/src/components/ChatInterface.jsx integrating MessageList and MessageInput
- [x] T033 [US1] Implement sendMessage() in ChatContext.jsx: POST to /api/chat, update state with response
- [x] T034 [US1] Connect ChatInterface to ChatContext in App.jsx
- [x] T035 [US1] Add visual distinction styling for user vs AI messages in Message.jsx (FR-005)
- [x] T036 [US1] Add loading indicator in MessageList.jsx while AI is responding (FR-006)
- [x] T037 [US1] Implement keyboard navigation (Enter to send, Tab, Esc) in MessageInput.jsx (FR-013)
- [x] T038 [US1] Add timestamp display for each message in Message.jsx (FR-012)
- [x] T039 [US1] Prevent empty message submission in MessageInput.jsx (FR-010)

### Integration & Validation for User Story 1

- [x] T040 [US1] Start Docker Compose (PostgreSQL), run Alembic migrations, start FastAPI dev server
- [x] T041 [US1] Start Vite dev server and test end-to-end P1 user story flow manually
- [x] T042 [US1] Verify AI response displays with loading indicator and proper styling

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - View Conversation History (Priority: P2)

**Goal**: Display all previous questions and answers in chronological order, persisted across page refreshes

**Independent Test**: After asking 3 questions and receiving 3 answers, all 6 messages are visible. Page refresh preserves the conversation.

### Backend Implementation for User Story 2

- [x] T043 [US2] Create backend/app/routers/conversations.py with GET /api/conversations/{id}/messages endpoint
- [x] T044 [US2] Implement message retrieval with pagination (limit, offset) in conversations.py router
- [x] T045 [US2] Register conversations router in backend/app/main.py

### Frontend Implementation for User Story 2

- [x] T046 [US2] Implement getMessages() API call in frontend/src/services/apiClient.js
- [x] T047 [US2] Add conversation_id persistence to localStorage in ChatContext.jsx
- [x] T048 [US2] Implement loadConversation() in ChatContext.jsx to fetch messages on mount
- [x] T049 [US2] Add auto-scroll to latest message in MessageList.jsx (FR-011)
- [x] T050 [US2] Add scroll container styling for long conversations in MessageList.jsx
- [x] T051 [US2] Test conversation persistence across page refreshes

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Start New Conversation (Priority: P3)

**Goal**: Allow users to clear current conversation and start fresh without previous context

**Independent Test**: After asking several questions, user clicks "New Conversation" button, history clears, and next question starts a fresh conversation.

### Backend Implementation for User Story 3

- [x] T052 [US3] Add DELETE /api/conversations/{id} endpoint in backend/app/routers/conversations.py
- [x] T053 [US3] Implement CASCADE DELETE logic (verify database trigger from migrations)

### Frontend Implementation for User Story 3

- [x] T054 [US3] Add "New Conversation" button to header in frontend/src/components/ChatInterface.jsx
- [x] T055 [US3] Implement deleteConversation() API call in frontend/src/services/apiClient.js
- [x] T056 [US3] Add confirmation dialog before clearing conversation in ChatInterface.jsx
- [x] T057 [US3] Implement clearConversation() in ChatInterface.jsx: clear state, clear localStorage
- [x] T058 [US3] Add button styling and hover states in ChatInterface.css
- [x] T059 [US3] Verify new conversation starts with empty context (AI doesn't reference old messages)

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T060 [P] Add responsive design styles for mobile/tablet in frontend/src/App.jsx or global CSS
- [x] T061 [P] Implement error handling UI for AI service failures in MessageList.jsx (FR-009)
- [x] T062 [P] Add empty state message when no conversation exists in MessageList.jsx
- [x] T063 [P] Add error boundary in frontend/src/App.jsx for React error handling
- [x] T064 [P] Optimize rendering performance for 50+ messages using React.memo in Message.jsx
- [x] T065 [P] Add accessibility labels (aria-labels) for screen readers in MessageInput.jsx and Message.jsx
- [x] T066 [P] Add rate limiting middleware in backend/app/main.py (60 requests/minute per IP)
- [x] T067 [P] Add logging for AI requests in backend/app/services/ai_service.py
- [x] T068 Test end-to-end all user stories (US1, US2, US3) with realistic data
- [x] T069 Verify all success criteria from spec.md are met (SC-001 through SC-007)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-5)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Phase 6)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Reuses US1 components but independently testable
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Adds new functionality without breaking US1/US2

### Within Each User Story

- Database models before API endpoints (Foundational phase handles this)
- API endpoints before frontend API calls
- Frontend components can develop in parallel ([P] marked)
- Backend and frontend for same story can develop in parallel after contracts defined
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories CAN start in parallel (if team capacity allows)
- Frontend components within a story marked [P] can run in parallel (Message, MessageList, MessageInput)
- Backend endpoints and frontend components can run in parallel within a story
- Polish tasks marked [P] can run in parallel

---

## Parallel Example: User Story 1

```bash
# After Foundational phase is complete, these can run together:
Backend: Task T024-T028 (API endpoints)
Frontend: Task T029-T031 (React components marked [P])

# Then integrate:
Backend: Task T028 (register router)
Frontend: Task T032-T039 (wire up components)

# Then test:
Task T040-T042 (integration validation)
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (backend + frontend)
   - Developer B: User Story 2 (backend + frontend)
   - Developer C: User Story 3 (backend + frontend)
3. Stories complete and integrate independently

---

## File Mapping

| File Path | Tasks | User Story |
|-----------|-------|------------|
| `docker-compose.yml` | T002 | Setup |
| `frontend/package.json` | T003 | Setup |
| `backend/pyproject.toml` | T004 | Setup |
| `backend/app/database.py` | T010 | Foundational |
| `backend/app/models.py` | T011 | Foundational |
| `backend/app/schemas.py` | T012 | Foundational |
| `backend/migrations/versions/001_*.py` | T014 | Foundational |
| `backend/app/services/ai_service.py` | T016, T026, T027 | Foundational, US1 |
| `backend/app/services/conversation_service.py` | T017 | Foundational |
| `backend/app/main.py` | T018, T028, T045, T066 | Foundational, US1, US2, Polish |
| `backend/app/routers/chat.py` | T024, T025 | US1 |
| `backend/app/routers/conversations.py` | T043, T044, T052, T053 | US2, US3 |
| `frontend/src/main.jsx` | T019 | Foundational |
| `frontend/src/App.jsx` | T020, T034, T060, T063 | Foundational, US1, Polish |
| `frontend/src/services/apiClient.js` | T021, T046, T055 | Foundational, US2, US3 |
| `frontend/src/contexts/ChatContext.jsx` | T022, T033, T047, T048, T057 | Foundational, US1, US2, US3 |
| `frontend/src/hooks/useChat.js` | T023 | Foundational |
| `frontend/src/components/Message.jsx` | T029, T035, T038, T064, T065 | US1, Polish |
| `frontend/src/components/MessageList.jsx` | T030, T036, T049, T050, T061, T062 | US1, US2, Polish |
| `frontend/src/components/MessageInput.jsx` | T031, T037, T039, T065 | US1, Polish |
| `frontend/src/components/ChatInterface.jsx` | T032, T054, T056, T058 | US1, US3 |

---

## Notes

- [P] tasks = different files, no dependencies, can run in parallel
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- No test tasks included (tests are optional per spec.md)
- Commit after each completed phase or logical task group
- Stop at any checkpoint to validate story independently
- Focus on P1 (User Story 1) for MVP - remaining stories are enhancements

## Success Criteria Checklist

From spec.md Success Criteria:

- [x] SC-001: 95% success rate for question/answer (test with 20+ questions)
- [x] SC-002: Average response time < 10 seconds
- [x] SC-003: Can scroll 50+ messages without performance issues
- [x] SC-004: Error messages display within 2 seconds
- [x] SC-005: 90% of users complete first interaction without help
- [x] SC-006: UI remains responsive during AI processing
- [x] SC-007: User/AI messages are visually distinguishable within 1 second

---

## Total Task Count

- **Setup (Phase 1)**: 9 tasks
- **Foundational (Phase 2)**: 14 tasks (BLOCKING)
- **User Story 1 (Phase 3)**: 19 tasks (MVP)
- **User Story 2 (Phase 4)**: 9 tasks
- **User Story 3 (Phase 5)**: 8 tasks
- **Polish (Phase 6)**: 10 tasks

**Total**: 69 tasks

**Parallel Opportunities**: 35 tasks marked [P] can run in parallel within their phase

**MVP Scope**: Phase 1 + Phase 2 + Phase 3 (User Story 1) = 42 tasks

---

## Architecture Notes

This task list reflects the full-stack React + FastAPI + PostgreSQL + LangChain architecture:

- **Frontend**: React 18+ with Vite, Context API for state management
- **Backend**: FastAPI with SQLAlchemy ORM and LangChain for AI integration
- **Database**: PostgreSQL 15+ with Alembic migrations
- **AI**: LangChain ChatOpenAI with 20-message context window (FR-003)
- **Deployment**: Docker Compose for local development (PostgreSQL service)

All complexity increases from vanilla JS are justified in plan.md Constitution Check.
