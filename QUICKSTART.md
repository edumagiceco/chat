# Quick Start Guide - AI Chat Interface

This guide will help you get the AI Chat Interface up and running locally.

## Prerequisites

- **Docker Desktop** installed and running
- **Ollama** installed with gpt-oss:20b model

**That's it!** Docker Compose handles all other dependencies.

## Quick Start (Recommended - Docker Compose)

### Step 1: Start Ollama

**Ollama runs on your host machine for optimal performance.**

```bash
# Terminal 1: Start Ollama service
ollama serve

# Terminal 2: Pull the gpt-oss:20b model (if not already downloaded)
ollama pull gpt-oss:20b

# Verify the model is available
ollama list
# Should show: gpt-oss:20b

# Optional: Test the model
ollama run gpt-oss:20b "Hello, how are you?"
```

**Keep Ollama running in Terminal 1**

### Step 2: Start All Services with Docker Compose

```bash
# Terminal 2: From project root
docker-compose up --build

# Or run in background
docker-compose up -d --build
```

**First build takes 10-15 minutes** (downloads dependencies).

You'll see:
```
✅ PostgreSQL started
✅ Backend migrations running...
✅ Backend API started on port 8000
✅ Frontend dev server started on port 5173
```

### Step 3: Access the Application

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

### Step 4: Test the Application

1. Open http://localhost:5173 in your browser
2. Type a question like "What is photosynthesis?"
3. Press Enter or click Send
4. Wait for AI response (10-60 seconds for first request)

---

## Alternative: Manual Setup (Advanced)

For development without Docker Compose:

### Prerequisites for Manual Setup
- Docker (for PostgreSQL only)
- Node.js 18+
- Python 3.11+
- **UV** installed (`curl -LsSf https://astral.sh/uv/install.sh | sh`)
- **Ollama** with gpt-oss:20b

### 1. Start Ollama (Same as Above)

```bash
ollama serve
```

### 2. Start PostgreSQL Only

```bash
docker-compose up -d postgres

# Verify PostgreSQL is running
docker-compose ps
```

### 3. Setup Backend (Terminal 2)

```bash
cd backend

# Run setup script
./setup_uv.sh

# Copy environment
cp .env.example .env

# Activate venv
source .venv/bin/activate

# Run migrations
uv run alembic upgrade head

# Start server
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Setup Frontend (Terminal 3)

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

### 4. Test the Application

1. Open http://localhost:5173 in your browser
2. You should see the AI Chat Interface
3. Type a question like "What is photosynthesis?"
4. Press Enter or click Send
5. Wait for the AI response (should appear within 10 seconds)

## Verification Checklist

### Docker Compose Setup
- [ ] Docker Desktop is running
- [ ] Ollama is running (`ollama list` shows gpt-oss:20b)
- [ ] All containers are running (`docker-compose ps`)
- [ ] Can access http://localhost:8000/docs (API documentation)
- [ ] Can access http://localhost:5173 (Chat interface)
- [ ] Can send a message and receive AI response

### Manual Setup (if not using Docker Compose)
- [ ] Ollama is running (`ollama list` shows gpt-oss:20b)
- [ ] PostgreSQL container is running (`docker-compose ps postgres`)
- [ ] Backend server is running on port 8000
- [ ] Frontend server is running on port 5173
- [ ] Can access http://localhost:8000/docs
- [ ] Can access http://localhost:5173
- [ ] Can send a message and receive AI response

## Troubleshooting

### Docker Compose Issues

**Containers not starting:**
```bash
# Check container status
docker-compose ps

# View all logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f postgres

# Rebuild and restart
docker-compose down
docker-compose up --build
```

**Port already in use:**
```bash
# Check what's using the ports
lsof -i :5173
lsof -i :8000
lsof -i :5432

# Kill the process or stop existing containers
docker-compose down
```

**Slow first build:**
- First build takes 10-15 minutes (normal)
- Downloads Python/Node dependencies
- Subsequent builds are much faster

### Database Connection Error

```bash
# With Docker Compose
docker-compose ps postgres
docker-compose logs postgres
docker-compose restart postgres

# Reset database completely
docker-compose down -v
docker-compose up -d
```

### Ollama Not Working

**Error: "Cannot connect to Ollama"**

1. Check if Ollama is running:
   ```bash
   curl http://localhost:11434/api/tags
   ```

2. Start Ollama if not running:
   ```bash
   ollama serve
   ```

3. Verify gpt-oss:20b model is installed:
   ```bash
   ollama list
   ```

4. Pull the model if missing:
   ```bash
   ollama pull gpt-oss:20b
   ```

**Docker Backend can't reach Ollama:**
- Backend uses `host.docker.internal:11434` to reach host Ollama
- Check `docker-compose.yml` has `OLLAMA_BASE_URL: http://host.docker.internal:11434`
- Verify Ollama is running on host: `ollama list`

**Slow Response Times:**
- Local LLM models can take 10-60 seconds depending on hardware
- Timeout is set to 60 seconds in docker-compose.yml
- For faster responses, try a smaller model like `llama2:7b`

### Backend Import Errors (Manual Setup)

```bash
cd backend
./setup_uv.sh
source .venv/bin/activate
python --version  # Should be 3.11+
```

### Frontend Build Errors (Manual Setup)

```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Hot Reload Not Working

**Backend code changes not reflected:**
```bash
# Check volume mount in docker-compose.yml
# Should have: ./backend/app:/app/app

# Restart backend
docker-compose restart backend
```

**Frontend HMR not working:**
```bash
# Check volume mount in docker-compose.yml
# Should have: ./frontend/src:/app/src

# Restart frontend
docker-compose restart frontend
```

## Development Workflow

### Running Tests

```bash
# With Docker Compose
docker-compose exec backend uv run pytest
docker-compose exec frontend npm test

# Manual setup
cd backend && source .venv/bin/activate && uv run pytest
cd frontend && npm test
```

### Database Migrations

```bash
# With Docker Compose
docker-compose exec backend uv run alembic revision --autogenerate -m "description"
docker-compose exec backend uv run alembic upgrade head
docker-compose exec backend uv run alembic downgrade -1

# Manual setup
cd backend
source .venv/bin/activate
uv run alembic revision --autogenerate -m "description"
uv run alembic upgrade head
uv run alembic downgrade -1
```

### Stopping Services

```bash
# Docker Compose
docker-compose stop              # Stop (keeps containers)
docker-compose down              # Stop and remove containers
docker-compose down -v           # Stop, remove containers, and delete data

# Manual setup
# Ctrl+C in backend terminal
# Ctrl+C in frontend terminal
docker-compose down postgres     # Stop PostgreSQL
```

### Viewing Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Code Changes and Hot Reload

- **Backend (Python)**: Auto-reloads on save (volume mount enabled)
- **Frontend (React)**: HMR updates instantly (volume mount enabled)
- **Dependencies changed**: Rebuild with `docker-compose build <service>`

For more details, see [DOCKER_SETUP.md](DOCKER_SETUP.md).

## Next Steps

After successful setup, you can:

1. Test User Story 1 (Ask Question and Get Answer) ✅
2. Implement User Story 2 (View Conversation History)
3. Implement User Story 3 (Start New Conversation)
4. Add additional features from the roadmap

## Support

For issues or questions:
- Check the main README.md
- Review API documentation at http://localhost:8000/docs
- Check backend logs in Terminal 1
- Check frontend console in browser DevTools
