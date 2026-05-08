# Test-Architect Skill
Description: Specialized patterns for testing async and distributed code.

## Knowledge
- **Mocks:** Use `unittest.mock` to simulate Artemis STOMP responses.
- **TestContainers:** Use `testcontainers-python` for integration tests to spin up real Postgres/Artemis containers in Docker.
- **Async Testing:** Use `pytest-asyncio` for FastAPI endpoints.

## Prompt Snippets
- "Generate a pytest fixture for an async SQLAlchemy session."
- "Create an integration test that verify the Outbox entry is created after a POST request."
- "Configure coverage.py to ignore migration files and __init__.py."