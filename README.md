# AI Chat Interface

A full-stack chat application where users can ask questions and receive AI-generated answers with conversation context.

## Architecture

- **Frontend**: React 18+ with Vite
- **Backend**: FastAPI with Python 3.11+
- **Database**: PostgreSQL 15+
- **AI**: Ollama (Local LLM - gpt-oss:20b)
- **Containerization**: Docker Compose for unified development environment

## Prerequisites

- **Docker Desktop** installed and running
- **Ollama** installed and running with gpt-oss:20b model

**That's it!** Docker Compose handles all other dependencies (Node.js, Python, PostgreSQL, UV).

## Quick Start (Docker Compose - Recommended)

### 1. Start Ollama (Required!)

Ollama runs on your host machine (not in Docker) for optimal performance.

```bash
# Install Ollama if not already installed
# Download from: https://ollama.ai

# Start Ollama service (keep running)
ollama serve

# In another terminal, pull the gpt-oss:20b model
ollama pull gpt-oss:20b

# Verify model is available
ollama list
```

### 2. Start All Services with Docker Compose

```bash
# From project root - starts PostgreSQL, Backend, and Frontend
docker-compose up --build

# Or run in background
docker-compose up -d --build
```

**First build takes 10-15 minutes** (downloads dependencies).

### 3. Access the Application

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **PostgreSQL**: localhost:5432

**That's it!** The entire development environment is running.

### 4. Stop Services

```bash
# Stop containers (keeps data)
docker-compose stop

# Stop and remove containers
docker-compose down

# Stop and remove all data (reset database)
docker-compose down -v
```

For detailed Docker Compose usage, see [DOCKER_SETUP.md](DOCKER_SETUP.md).

---

## Alternative: Manual Setup (Advanced)

If you prefer to run services manually without Docker:

### Prerequisites for Manual Setup
- Node.js 18+
- Python 3.11+
- **UV** package manager - `curl -LsSf https://astral.sh/uv/install.sh | sh`
- PostgreSQL 15+ (or Docker for DB only)
- Ollama with gpt-oss:20b

### 1. Start PostgreSQL Only

```bash
docker-compose up -d postgres
```

### 2. Setup Backend Manually

```bash
cd backend

# Run setup script (creates venv and installs dependencies)
./setup_uv.sh

# Copy environment variables
cp .env.example .env

# Activate virtual environment
source .venv/bin/activate

# Run database migrations
uv run alembic upgrade head

# Start FastAPI server
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Setup Frontend Manually

```bash
cd frontend

# Install dependencies
npm install

# Start Vite dev server
npm run dev
```

## Project Structure

```
.
├── frontend/           # React + Vite frontend
│   ├── src/
│   │   ├── components/ # React components
│   │   ├── contexts/   # React Context providers
│   │   ├── hooks/      # Custom React hooks
│   │   └── services/   # API client
│   ├── public/
│   └── package.json
├── backend/            # FastAPI backend
│   ├── app/
│   │   ├── routers/    # API endpoints
│   │   ├── services/   # Business logic
│   │   ├── models.py   # SQLAlchemy models
│   │   └── schemas.py  # Pydantic schemas
│   ├── migrations/     # Alembic migrations
│   └── pyproject.toml
└── docker-compose.yml  # PostgreSQL service
```

## Features

- 💬 Ask questions and receive AI-generated answers
- 📝 View conversation history (persisted in PostgreSQL)
- 🔄 Start new conversations
- ⌨️ Keyboard navigation (Enter to send, Tab, Esc)
- 🎨 Visual distinction between user and AI messages
- ⏱️ Loading indicators and timestamps
- 🔁 Automatic retry on AI service failures
- 📱 Responsive design for mobile and tablet

## Development

### Docker Compose Development Workflow

All development can be done with Docker Compose - code changes are automatically reflected:

```bash
# View logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Restart a service
docker-compose restart backend

# Rebuild after dependency changes
docker-compose build backend
docker-compose up -d backend
```

### Running Tests

```bash
# Backend tests (in container)
docker-compose exec backend uv run pytest

# Frontend tests (in container)
docker-compose exec frontend npm test

# Or manually if not using Docker Compose
cd backend && source .venv/bin/activate && uv run pytest
cd frontend && npm test
```

### Database Migrations

```bash
# With Docker Compose
docker-compose exec backend uv run alembic revision --autogenerate -m "description"
docker-compose exec backend uv run alembic upgrade head
docker-compose exec backend uv run alembic downgrade -1

# Or manually
cd backend
source .venv/bin/activate
uv run alembic revision --autogenerate -m "description"
uv run alembic upgrade head
uv run alembic downgrade -1
```

### Hot Reload

- **Backend**: FastAPI auto-reloads on code changes (volume mount: `./backend/app`)
- **Frontend**: Vite HMR instantly reflects changes (volume mount: `./frontend/src`)
- **Dependencies**: Require rebuild (`docker-compose build <service>`)

## Environment Variables

### Backend (.env)

```
DATABASE_URL=postgresql://chat_user:chat_password@localhost:5432/chat_db
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=gpt-oss:20b
AI_TEMPERATURE=0.7
AI_TIMEOUT=60
CONTEXT_WINDOW_SIZE=20
```

**Note**: No API key required! Ollama runs completely locally on your Mac.

## API Endpoints

- `POST /api/chat` - Send message and receive AI response
- `GET /api/conversations/{id}/messages` - Get conversation messages
- `GET /api/conversations/{id}` - Get conversation metadata
- `DELETE /api/conversations/{id}` - Delete conversation
- `POST /api/conversations` - Create new conversation

See API documentation at http://localhost:8000/docs

## License

MIT
