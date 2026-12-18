FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

WORKDIR /app

FROM base AS python-deps

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM python-deps AS api
COPY alembic.ini .
COPY alembic/ ./alembic/
COPY src/ ./src/
CMD ["sh", "-c", "uvicorn src.main:app --host 0.0.0.0 --port ${API_PORT:-8000}"]

FROM python-deps AS grpc
COPY src/ ./src/
COPY run_grpc_server.py .
CMD ["python", "run_grpc_server.py"]

FROM base AS notification
RUN pip install --no-cache-dir aio-pika "websockets>=13.0"
COPY notification_service/ ./notification_service/
CMD ["python", "notification_service/main.py"]