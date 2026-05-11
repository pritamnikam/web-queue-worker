#!/bin/bash
# Quick Start Script for Web Queue Worker

echo "🚀 Web Queue Worker - Setup & Deployment Guide"
echo "=============================================="
echo ""

# Check prerequisites
echo "📋 Checking prerequisites..."
if ! command -v uv &> /dev/null; then
    echo "❌ uv package manager not found. Install from: https://docs.astral.sh/uv/"
    exit 1
fi
echo "✅ uv found"

if ! command -v docker &> /dev/null; then
    echo "⚠️  Docker not found. Required for containerized deployment."
fi

# Setup Python environment
echo ""
echo "📦 Setting up Python environment..."
uv sync
if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

# Start services
echo ""
echo "🐘 Starting PostgreSQL and Apache ActiveMQ Artemis..."
docker-compose up -d postgres artemis
if [ $? -eq 0 ]; then
    echo "✅ Services started"
else
    echo "⚠️  Failed to start services. Ensure Docker is running."
fi

# Wait for services
echo ""
echo "⏳ Waiting for services to be healthy..."
sleep 10

# Initialize database
echo ""
echo "🗄️  Initializing database..."
uv run python -c "
import asyncio
from src.database import init_db
asyncio.run(init_db())
print('✅ Database initialized')
"

# Run tests
echo ""
echo "🧪 Running test suite..."
read -p "Run tests? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    uv run pytest tests/ -v --tb=short
    if [ $? -eq 0 ]; then
        echo "✅ All tests passed"
    else
        echo "⚠️  Some tests failed"
    fi
fi

# Start application
echo ""
echo "🌐 Starting application..."
echo "Visit: http://localhost:8000"
echo "API Docs: http://localhost:8000/docs"
echo "Artemis Console: http://localhost:8161/admin"
echo ""
echo "Press Ctrl+C to stop"

uv run uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
