# Backend Dockerfile
FROM python:3.11-slim

# 작업 디렉토리 설정
WORKDIR /app

# 시스템 패키지 업데이트 및 필수 패키지 설치
RUN apt-get update && apt-get install -y \
    curl \
    build-essential \
    netcat-openbsd \
    && rm -rf /var/lib/apt/lists/*

# UV 설치 (바이너리 직접 설치)
RUN curl -L https://astral.sh/uv/install.sh | sh && \
    ls -l /root/.local/bin || true

# PATH 반영 (uv 설치 경로)
ENV PATH="/root/.local/bin:/root/.cargo/bin:$PATH"

RUN echo "# temporary readme" > README.md

# uv 존재 확인
RUN which uv && uv --version

# 프로젝트 복사
COPY pyproject.toml ./
COPY app ./app
COPY migrations ./migrations
COPY alembic.ini ./

# 의존성 설치
RUN uv venv
RUN uv pip install -e . 


# 포트 노출
EXPOSE 8000

# 환경 변수
ENV PYTHONUNBUFFERED=1
ENV DATABASE_URL=postgresql://chat_user:chat_password@postgres:5432/chat_db
ENV OLLAMA_BASE_URL=http://host.docker.internal:11434
ENV OLLAMA_MODEL=gpt-oss:20b

# 헬스체크
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# 시작 스크립트
COPY docker-entrypoint.sh /docker-entrypoint.sh
RUN chmod +x /docker-entrypoint.sh

ENTRYPOINT ["/docker-entrypoint.sh"]
CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
