#!/bin/bash
set -e

echo "🔄 Waiting for PostgreSQL to be ready..."
while ! nc -z postgres 5432; do
  sleep 0.5
done
echo "✅ PostgreSQL is ready!"

echo "🔄 Running database migrations..."
source .venv/bin/activate
uv run alembic upgrade head

echo "🚀 Starting FastAPI server..."
exec "$@"
