"""Project structure documentation."""

# Web Queue Worker - Project Structure
# =====================================
#
# src/                              # Main application code
# ├── __init__.py                   # FastAPI app definition
# ├── config.py                     # Configuration from environment variables
# ├── database.py                   # Database connection and session management
# ├── models/
# #   └── __init__.py               # SQLAlchemy models (Task, Outbox, Inbox)
# ├── api/
# #   └── __init__.py               # FastAPI routes (/api/v1/tasks, /health)
# └── worker/
#     └── __init__.py               # Outbox relay worker (background task)
#
# tests/                            # Test suite
# ├── unit/                         # Unit tests
# ├── integration/                  # Integration tests
# ├── fixtures/                     # Test utilities
# ├── conftest.py                   # Pytest fixtures
# └── README.md                     # Testing guide
#
# Dockerfile                        # Multi-stage build (test, production)
# docker-compose.yaml               # Local development services
# main.py                           # Entry point
# pyproject.toml                    # Project metadata and dependencies
# pytest.ini                        # Pytest configuration
# .coveragerc                       # Coverage configuration
# RUNBOOK.md                        # Operations manual
# ARCH.md                           # Architecture documentation
#
# =====================================
# Transactional Outbox Pattern
# =====================================
#
# 1. API Receives Request
#    ├─ POST /api/v1/tasks
#    └─ Create Task + Outbox Record (atomic transaction)
#
# 2. Outbox Relay Worker (Background)
#    ├─ SELECT * FROM outbox WHERE status = 'pending'
#    ├─ Publish to Apache ActiveMQ Artemis via STOMP
#    └─ UPDATE status = 'sent' (mark as delivered)
#
# 3. Worker Processes Message
#    ├─ Receive message from Artemis
#    ├─ Check Inbox for idempotency (prevent duplicate processing)
#    └─ INSERT into Inbox (atomic - process once guarantee)
#
# =====================================
