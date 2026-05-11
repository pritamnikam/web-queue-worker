# Multi-stage Dockerfile for web-queue-worker
# Supports both test and production builds

# Stage 1: Base image with dependencies
FROM python:3.12-slim as base

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    postgresql-client \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user for security
RUN useradd -m -u 1000 appuser

# Set working directory
WORKDIR /app

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

# Install uv package manager
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /usr/local/bin/

# Copy dependency files
COPY --chown=appuser:appuser pyproject.toml uv.lock* ./

# Install base dependencies
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --no-dev --frozen


# Stage 2: Test stage
FROM base as test

# Switch to root to install dev dependencies
USER root

# Install test dependencies
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen

# Copy source code and tests
COPY --chown=appuser:appuser . .

# Switch back to appuser
USER appuser

# Create coverage directory
RUN mkdir -p htmlcov

# Run tests with coverage
RUN uv run pytest tests/ \
    --cov=. \
    --cov-report=html:htmlcov \
    --cov-report=term-missing \
    --cov-report=json \
    -v

# Optional: Health check for test runner
HEALTHCHECK --interval=10s --timeout=5s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1


# Stage 3: Production stage
FROM base as production

# Copy source code (no tests)
COPY --chown=appuser:appuser main.py ./

# Switch to non-root user
USER appuser

# Expose API port
EXPOSE 8000

# Health check for production
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

# Default entrypoint for production FastAPI app
CMD ["uv", "run", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]


# Usage:
# 
# Build and run tests:
#   docker build --target test -t web-queue-worker:test .
#   docker run --rm web-queue-worker:test
#
# Build and run production:
#   docker build --target production -t web-queue-worker:latest .
#   docker run -p 8000:8000 web-queue-worker:latest
#
# View coverage report from test build:
#   docker run --rm -v $(pwd)/htmlcov:/app/htmlcov web-queue-worker:test \
#   bash -c "cp -r htmlcov/* /app/htmlcov/"
