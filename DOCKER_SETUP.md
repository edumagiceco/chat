# Docker Compose 개발 환경 가이드

**날짜**: 2025-10-19
**아키텍처**: Docker Compose로 PostgreSQL + Backend + Frontend 통합 실행

---

## 📋 개요

이 프로젝트는 Docker Compose를 사용하여 전체 개발 환경을 컨테이너화했습니다.

**구성 요소**:
- **PostgreSQL**: 데이터베이스 (포트 5432)
- **Backend (FastAPI)**: Python 백엔드 API (포트 8000)
- **Frontend (React + Vite)**: 프론트엔드 UI (포트 5173)
- **Ollama**: 로컬에서 실행 (Docker 외부, 포트 11434)

---

## 🚀 빠른 시작

### 1. 사전 준비

#### 필수 설치
```bash
# Docker Desktop 설치
# https://www.docker.com/products/docker-desktop

# Ollama 설치 (Docker 외부에서 실행)
brew install ollama

# gpt-oss:20b 모델 다운로드
ollama pull gpt-oss:20b
```

#### Ollama 시작 (필수!)
```bash
# Terminal 1: Ollama 서버 시작
ollama serve

# 모델 확인
ollama list
```

### 2. Docker Compose로 전체 환경 시작

```bash
# 프로젝트 루트에서
docker-compose up --build

# 또는 백그라운드로 실행
docker-compose up -d --build
```

**처음 빌드 시 10-15분 소요됩니다** (의존성 다운로드)

### 3. 접속

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API 문서**: http://localhost:8000/docs
- **PostgreSQL**: localhost:5432

---

## 🏗️ Docker Compose 구조

```yaml
services:
  postgres:    # PostgreSQL 15
  backend:     # FastAPI + Python 3.11
  frontend:    # React + Vite + Node 18
```

### 서비스 의존성

```
frontend → backend → postgres
                  ↓
            Ollama (로컬)
```

---

## 📦 개별 서비스 관리

### 전체 시작
```bash
docker-compose up
```

### 백그라운드 실행
```bash
docker-compose up -d
```

### 특정 서비스만 시작
```bash
docker-compose up postgres        # DB만
docker-compose up backend         # Backend만 (postgres 자동 시작)
docker-compose up frontend        # Frontend만 (backend, postgres 자동 시작)
```

### 로그 확인
```bash
# 전체 로그
docker-compose logs -f

# 특정 서비스 로그
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f postgres
```

### 서비스 중지
```bash
# 중지 (컨테이너 유지)
docker-compose stop

# 중지 + 컨테이너 삭제
docker-compose down

# 중지 + 컨테이너 삭제 + 볼륨 삭제 (DB 데이터 삭제)
docker-compose down -v
```

### 재시작
```bash
# 전체 재시작
docker-compose restart

# 특정 서비스 재시작
docker-compose restart backend
```

---

## 🔧 개발 워크플로우

### 코드 수정 시 자동 반영

Docker Compose는 **볼륨 마운트**를 사용하여 코드 변경을 자동 반영합니다:

```yaml
# Backend
volumes:
  - ./backend/app:/app/app           # 코드 수정 시 자동 반영
  - ./backend/migrations:/app/migrations

# Frontend
volumes:
  - ./frontend/src:/app/src          # 코드 수정 시 자동 반영 (HMR)
  - ./frontend/public:/app/public
```

**변경 사항**:
- ✅ **백엔드 코드 수정**: FastAPI의 `--reload` 옵션으로 자동 재시작
- ✅ **프론트엔드 코드 수정**: Vite HMR로 즉시 반영
- ⚠️ **의존성 추가**: 컨테이너 재빌드 필요

### 의존성 추가 시

#### 백엔드 (Python)
```bash
# 1. pyproject.toml 수정
vim backend/pyproject.toml

# 2. 컨테이너 재빌드
docker-compose build backend
docker-compose up -d backend
```

#### 프론트엔드 (Node.js)
```bash
# 1. package.json 수정
vim frontend/package.json

# 2. 컨테이너 재빌드
docker-compose build frontend
docker-compose up -d frontend
```

---

## 🗄️ 데이터베이스 관리

### 마이그레이션 실행

```bash
# Backend 컨테이너에서 명령 실행
docker-compose exec backend uv run alembic upgrade head
```

### 새 마이그레이션 생성

```bash
docker-compose exec backend uv run alembic revision --autogenerate -m "description"
```

### 마이그레이션 롤백

```bash
docker-compose exec backend uv run alembic downgrade -1
```

### PostgreSQL 접속

```bash
# psql로 직접 접속
docker-compose exec postgres psql -U chat_user -d chat_db

# 또는 외부 클라이언트 사용
# Host: localhost
# Port: 5432
# User: chat_user
# Password: chat_password
# Database: chat_db
```

### 데이터베이스 초기화

```bash
# 모든 데이터 삭제 + 재시작
docker-compose down -v
docker-compose up -d
```

---

## 🐛 디버깅

### 컨테이너 내부 접속

```bash
# Backend
docker-compose exec backend /bin/bash

# Frontend
docker-compose exec frontend /bin/sh

# PostgreSQL
docker-compose exec postgres /bin/sh
```

### 컨테이너 상태 확인

```bash
# 실행 중인 컨테이너
docker-compose ps

# 컨테이너 리소스 사용량
docker stats chat-backend chat-frontend chat-postgres

# 네트워크 확인
docker network inspect chat_chat-network
```

### 헬스체크 확인

```bash
# PostgreSQL
docker-compose exec postgres pg_isready -U chat_user -d chat_db

# Backend
curl http://localhost:8000/health
```

---

## 🌐 네트워크 구조

모든 서비스는 `chat-network` 브리지 네트워크에서 통신합니다:

```
chat-network (172.x.x.x/16)
├── postgres (5432)
├── backend (8000)
└── frontend (5173)

외부 (host.docker.internal)
└── Ollama (11434)
```

**주의**: Ollama는 Docker 외부(호스트)에서 실행되므로 `host.docker.internal`로 접근합니다.

---

## 📊 포트 매핑

| 서비스 | 컨테이너 포트 | 호스트 포트 | 접근 URL |
|--------|---------------|-------------|----------|
| Frontend | 5173 | 5173 | http://localhost:5173 |
| Backend | 8000 | 8000 | http://localhost:8000 |
| PostgreSQL | 5432 | 5432 | localhost:5432 |
| Ollama (외부) | 11434 | 11434 | http://localhost:11434 |

---

## 🔒 환경 변수

### Backend 환경 변수

docker-compose.yml에 정의:
```yaml
DATABASE_URL: postgresql://chat_user:chat_password@postgres:5432/chat_db
OLLAMA_BASE_URL: http://host.docker.internal:11434
OLLAMA_MODEL: gpt-oss:20b
AI_TEMPERATURE: "0.7"
AI_TIMEOUT: "60"
CONTEXT_WINDOW_SIZE: "20"
CORS_ORIGINS: http://localhost:5173
```

### Frontend 환경 변수

```yaml
VITE_API_URL: http://localhost:8000
```

**커스텀 설정**: `.env` 파일 생성 또는 docker-compose.yml 수정

---

## 🧪 테스트

### Backend 테스트

```bash
docker-compose exec backend uv run pytest
```

### Frontend 테스트

```bash
docker-compose exec frontend npm test
```

### E2E 테스트 (Playwright)

```bash
# 로컬에서 실행 (서버들이 실행 중이어야 함)
npm install -D @playwright/test
npx playwright install
npx playwright test
```

---

## 🚨 문제 해결

### 1. "Cannot connect to Ollama"

**원인**: Ollama가 실행되지 않음

**해결**:
```bash
ollama serve
```

### 2. "Port already in use"

**원인**: 포트가 이미 사용 중

**해결**:
```bash
# 포트 사용 확인
lsof -i :5173
lsof -i :8000
lsof -i :5432

# 프로세스 종료
kill -9 <PID>

# 또는 Docker 컨테이너 중지
docker-compose down
```

### 3. "Database connection failed"

**원인**: PostgreSQL이 준비되지 않음

**해결**:
```bash
# PostgreSQL 상태 확인
docker-compose ps postgres

# 헬스체크 확인
docker-compose exec postgres pg_isready

# 로그 확인
docker-compose logs postgres
```

### 4. 의존성 설치 실패

**해결**:
```bash
# 캐시 없이 재빌드
docker-compose build --no-cache backend
docker-compose build --no-cache frontend
```

### 5. Frontend HMR 작동하지 않음

**원인**: Vite가 파일 변경을 감지하지 못함

**해결**:
```bash
# Dockerfile에서 --host 0.0.0.0 확인
# frontend/vite.config.js에서 설정 확인
```

---

## 🎯 프로덕션 배포

### Docker Compose 프로덕션 설정

`docker-compose.prod.yml` 생성:

```yaml
services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile.prod  # 프로덕션 Dockerfile
    environment:
      DATABASE_URL: ${DATABASE_URL}  # 환경 변수에서 읽기
      OLLAMA_BASE_URL: ${OLLAMA_BASE_URL}
    restart: always

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile.prod
      args:
        VITE_API_URL: ${API_URL}
    restart: always
```

### 프로덕션 실행

```bash
docker-compose -f docker-compose.prod.yml up -d
```

---

## 📝 체크리스트

### 시작 전

- [ ] Docker Desktop 실행 중
- [ ] Ollama 실행 중 (`ollama serve`)
- [ ] gpt-oss:20b 모델 다운로드됨 (`ollama list`)

### 개발 중

- [ ] 코드 변경 시 자동 반영 확인
- [ ] 로그 모니터링 (`docker-compose logs -f`)
- [ ] 헬스체크 정상 (`curl http://localhost:8000/health`)

### 종료 시

- [ ] 데이터 보존이 필요하면 `docker-compose stop`
- [ ] 완전히 삭제하려면 `docker-compose down -v`

---

## 📚 참고 자료

- **Docker Compose 문서**: https://docs.docker.com/compose/
- **Dockerfile 최적화**: https://docs.docker.com/develop/dev-best-practices/
- **Ollama 문서**: https://github.com/ollama/ollama

---

## 🎉 요약

```bash
# 1. Ollama 시작
ollama serve

# 2. Docker Compose 시작
docker-compose up -d

# 3. 브라우저 접속
open http://localhost:5173

# 4. 로그 확인
docker-compose logs -f

# 5. 종료
docker-compose down
```

**모든 개발 환경이 Docker Compose로 통합되어 한 번에 실행됩니다!** 🚀
