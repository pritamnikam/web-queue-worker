# Project: Distributed Task System (Artemis + Postgres)

## Tech Stack
- Python 3.12+ (via uv)
- FastAPI (API Layer)
- Apache ActiveMQ Artemis (Message Broker)
- PostgreSQL (Persistence)

## Architecture Rules
- **Transactional Outbox:** Always use the Outbox pattern. Never send to Artemis directly from the API.
- **Async First:** Use `async/await` for all DB and Network I/O.
- **Strict Typing:** Use Pydantic V2 and Python type hints (PEP 484).
- **Error Handling:** Use custom exception handlers for STOMP protocol failures.

## DevOps Standards
- **Containerization:** All images must run as a non-root user (Security best practice).
- **Orchestration:** Use Helm for templating. Environments (dev/prod) must be separated via `values.yaml`.
- **Probes:** FastAPI apps must implement a `/health` endpoint for K8s Liveness probes.

## Testing Standards
- **Framework:** Always use `pytest`.
- **Async:** Use `pytest-asyncio` for all async/await code.
- **Patterns:** Every new feature requires a corresponding unit test file in `/tests`.
- **Integration:** Use `testcontainers` for any test that requires a database or message broker to avoid "flaky" mocks.
- **Coverage:** Aim for 90% coverage. Use `.coveragerc` to exclude infrastructure boilerplate.
