# Web Queue Worker - Operations Runbook

This runbook provides step-by-step instructions for developing, testing, and deploying the web-queue-worker system.

## Table of Contents

1. [Local Development Setup](#local-development-setup)
2. [Running Tests](#running-tests)
3. [Coverage Reports](#coverage-reports)
4. [Docker Builds](#docker-builds)
5. [Deployment](#deployment)
6. [Troubleshooting](#troubleshooting)

---

## Local Development Setup

### Prerequisites

- Python 3.12+
- `uv` package manager ([install](https://docs.astral.sh/uv/getting-started/installation/))
- Docker and Docker Compose (for containerized testing)
- PostgreSQL client tools (optional, for debugging)

### Initial Setup

```bash
# 1. Clone the repository
git clone <repo-url>
cd web-queue-worker

# 2. Initialize Python environment with uv
uv sync

# 3. Activate virtual environment
source .venv/bin/activate        # macOS/Linux
# or
.\.venv\Scripts\Activate.ps1     # Windows PowerShell
```

### Start Local Services

```bash
# Start PostgreSQL and Apache ActiveMQ Artemis with Docker Compose
docker-compose up -d postgres artemis

# Verify services are healthy
docker-compose ps

# Check PostgreSQL connection
psql -h localhost -U webuser -d webqueuedb

# Access Artemis Admin Console
# Open browser to: http://localhost:8161/admin
# Default credentials: artemisuser / artemispass
```

---

## Running Tests

### Unit Tests Only (Fast)

```bash
# Run all unit tests (~30 seconds)
uv run pytest tests/unit/ -v

# Run specific unit test file
uv run pytest tests/unit/test_outbox.py -v

# Run specific test class
uv run pytest tests/unit/test_outbox.py::TestOutboxMessageCreation -v

# Run specific test method
uv run pytest tests/unit/test_outbox.py::TestOutboxMessageCreation::test_create_outbox_message -v
```

### Integration Tests (Slower)

```bash
# Run all integration tests (~2 minutes)
uv run pytest tests/integration/ -v

# Run integration tests without slow tests
uv run pytest tests/integration/ -v -m "not slow"

# Run specific integration test
uv run pytest tests/integration/test_outbox_integration.py::TestOutboxWithDatabase::test_insert_message_to_outbox -v
```

### All Tests

```bash
# Run complete test suite
uv run pytest tests/ -v

# Run tests with minimal output
uv run pytest tests/

# Run tests and stop on first failure
uv run pytest tests/ -x

# Run tests with verbose output and print statements
uv run pytest tests/ -vv -s
```

### Run Tests in Watch Mode

```bash
# Install pytest-watch (if not already installed)
uv pip install pytest-watch

# Watch tests and re-run on file changes
ptw tests/
```

---

## Coverage Reports

### Generate Coverage Report

```bash
# Generate coverage report with multiple output formats
uv run pytest tests/ \
    --cov=. \
    --cov-report=html:htmlcov \
    --cov-report=term-missing \
    --cov-report=json \
    -v
```

### View HTML Coverage Report

#### On macOS

```bash
# Generate and open coverage report
uv run pytest tests/ --cov=. --cov-report=html:htmlcov -q
open htmlcov/index.html
```

#### On Windows (PowerShell)

```powershell
# Generate and open coverage report
uv run pytest tests/ --cov=. --cov-report=html:htmlcov -q
Start-Process htmlcov/index.html
```

#### On Linux

```bash
# Generate and open coverage report
uv run pytest tests/ --cov=. --cov-report=html:htmlcov -q
xdg-open htmlcov/index.html
```

### View Terminal Coverage Report

```bash
# Display coverage summary in terminal
uv run pytest tests/ --cov=. --cov-report=term-missing

# Example output:
# Name                          Stmts   Miss Branch BrPart Cover   Missing
# ---------------------------------------------------------------------------
# main.py                           5      0      0      0   100%
# tests/__init__.py                 0      0      0      0   100%
# tests/conftest.py                15      0      0      0   100%
# tests/unit/test_outbox.py        85      2      8      1    97%   42, 156
# tests/integration/...            92      5     12      2    94%   67-69, 182
# ---------------------------------------------------------------------------
# TOTAL                           197      7     20      3    96%
```

### Minimum Coverage Threshold

The `.coveragerc` file sets a minimum coverage threshold of **85%**. Builds fail if coverage drops below this:

```bash
# Check if coverage meets minimum threshold
uv run pytest tests/ --cov=. --cov-report=term-missing --cov-fail-under=85
```

### Coverage by Module

```bash
# View coverage statistics
uv run coverage report -m

# Export coverage data to JSON for CI/CD integration
uv run pytest tests/ --cov=. --cov-report=json
cat .coverage.json | jq '.totals.percent_covered'
```

### Branch Coverage

```bash
# Include branch coverage in report
uv run pytest tests/ --cov=. --cov-report=html:htmlcov --cov-report=term-missing:skip-covered --cov-branch
```

---

## Docker Builds

### Build Test Image

```bash
# Build the test stage (includes all tests)
docker build --target test -t web-queue-worker:test .

# Run tests in container
docker run --rm web-queue-worker:test

# Run specific test in container
docker run --rm web-queue-worker:test pytest tests/unit/test_outbox.py -v
```

### Build Production Image

```bash
# Build production image (excludes tests)
docker build --target production -t web-queue-worker:latest .

# Run production container
docker run -p 8000:8000 \
    -e DATABASE_URL=postgresql+asyncpg://user:pass@postgres:5432/db \
    -e ARTEMIS_HOST=artemis \
    -e ARTEMIS_PORT=61616 \
    web-queue-worker:latest
```

### Docker Compose for Testing

```bash
# Start all services (PostgreSQL, Artemis, API, Test runner)
docker-compose up

# Run tests via Docker Compose
docker-compose run --rm test

# View logs from test runner
docker-compose logs -f test

# Stop all services
docker-compose down

# Clean up volumes
docker-compose down -v
```

### Extract Coverage Report from Docker

```bash
# Build test image
docker build --target test -t web-queue-worker:test .

# Run tests and export coverage
docker run --rm -v $(pwd)/htmlcov:/app/htmlcov web-queue-worker:test \
    pytest tests/ --cov=. --cov-report=html:/app/htmlcov

# View the report
open htmlcov/index.html  # macOS
# or
xdg-open htmlcov/index.html  # Linux
# or use Windows Explorer to open htmlcov/index.html
```

---

## Deployment

### Local Deployment

```bash
# Start services in background
docker-compose up -d

# Check service health
curl http://localhost:8000/health

# View API logs
docker-compose logs -f api
```

### Production Deployment

```bash
# Build production image
docker build --target production -t web-queue-worker:v1.0.0 .

# Tag for registry
docker tag web-queue-worker:v1.0.0 myregistry.azurecr.io/web-queue-worker:v1.0.0

# Push to registry
docker push myregistry.azurecr.io/web-queue-worker:v1.0.0

# Deploy to Kubernetes (if helm chart exists)
helm upgrade --install web-queue-worker ./helm/web-queue-worker \
    --set image.tag=v1.0.0
```

---

## Troubleshooting

### Common Issues

#### "postgres connection refused"

```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# Check PostgreSQL logs
docker-compose logs postgres

# Restart PostgreSQL
docker-compose restart postgres

# Wait for healthy status
docker-compose ps | grep postgres
```

#### "Cannot connect to Artemis"

```bash
# Check if Artemis is running
docker-compose ps artemis

# Check Artemis logs
docker-compose logs artemis

# Verify STOMP port is listening
netstat -an | grep 61616  # macOS/Linux
netstat -an | findstr 61616  # Windows

# Restart Artemis
docker-compose restart artemis
```

#### "Tests fail with database errors"

```bash
# Clean up and reinitialize database
docker-compose down -v
docker-compose up -d postgres
docker-compose run --rm test pytest tests/unit/ -v

# Check database schema
docker-compose exec postgres psql -U webuser -d webqueuedb -c "\dt"
```

#### "Coverage report not generated"

```bash
# Verify pytest-cov is installed
uv pip list | grep pytest-cov

# Run with verbose output
uv run pytest tests/ --cov=. --cov-report=term-missing -vv

# Check permissions on htmlcov directory
ls -la htmlcov/
```

### Debugging

#### Enable debug logging

```bash
# Run tests with debug output
uv run pytest tests/ -vv -s --log-cli-level=DEBUG

# Enable coverage debugging
COVERAGE_DEBUG=dataio uv run pytest tests/ --cov=. --cov-report=term-missing
```

#### Inspect test fixtures

```bash
# List all available fixtures
uv run pytest --fixtures tests/

# Show fixture dependency tree
uv run pytest --fixtures tests/ -v
```

---

## Quick Reference

| Task | Command |
|------|---------|
| Setup environment | `uv sync && docker-compose up -d postgres artemis` |
| Run unit tests | `uv run pytest tests/unit/ -v` |
| Run all tests | `uv run pytest tests/ -v` |
| Generate coverage | `uv run pytest tests/ --cov=. --cov-report=html:htmlcov` |
| View coverage | `open htmlcov/index.html` |
| Build test image | `docker build --target test -t web-queue-worker:test .` |
| Run tests in Docker | `docker-compose run --rm test` |
| Deploy locally | `docker-compose up` |
| Clean up | `docker-compose down -v` |

---

## References

- [pytest Documentation](https://docs.pytest.org/)
- [pytest-cov Plugin](https://pytest-cov.readthedocs.io/)
- [Coverage.py Documentation](https://coverage.readthedocs.io/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Apache ActiveMQ Artemis](https://activemq.apache.org/components/artemis/)
- [PostgreSQL Docker Image](https://hub.docker.com/_/postgres)
- [uv Package Manager](https://docs.astral.sh/uv/)

---

**Last Updated:** May 9, 2026  
**Maintained By:** QA Engineer & Operator Teams
