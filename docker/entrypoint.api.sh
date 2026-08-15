#!/bin/sh
set -e

echo "Running Alembic migrations..."
alembic upgrade head

# Railway (and most PaaS platforms) inject $PORT dynamically — fall back
# to 8000 for local Docker Compose, where it's fixed.
PORT="${PORT:-8000}"


WORKERS="${WEB_CONCURRENCY:-1}"

echo "Starting Uvicorn on port $PORT with $WORKERS worker(s)..."
exec uvicorn app.main:app --host 0.0.0.0 --port "$PORT" --workers "$WORKERS"
