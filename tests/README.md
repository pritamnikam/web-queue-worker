# Test Suite Documentation

## Overview

The test suite for **web-queue-worker** is organized into three layers:

- **Unit Tests** (`tests/unit/`): Fast, isolated tests of individual components
- **Integration Tests** (`tests/integration/`): Tests of component interactions with databases/services
- **Fixtures** (`tests/fixtures/`): Shared test utilities and mock objects

## Test Structure

```
tests/
├── __init__.py              # Test package marker
├── conftest.py              # Shared pytest fixtures and configuration
├── unit/
│   ├── __init__.py
│   └── test_outbox.py       # Unit tests for Outbox pattern
├── integration/
│   ├── __init__.py
│   └── test_outbox_integration.py  # Integration tests
└── fixtures/
    ├── __init__.py
    └── helpers.py           # Shared test helpers
```

## Running Tests

### Quick Start

```bash
# Install dependencies
uv sync

# Run all tests
uv run pytest tests/ -v

# Run only unit tests (fast)
uv run pytest tests/unit/ -v

# Run only integration tests
uv run pytest tests/integration/ -v

# Run with coverage
uv run pytest tests/ --cov=. --cov-report=html
```

### Advanced Usage

```bash
# Run specific test file
uv run pytest tests/unit/test_outbox.py -v

# Run specific test class
uv run pytest tests/unit/test_outbox.py::TestOutboxMessageCreation -v

# Run specific test method
uv run pytest tests/unit/test_outbox.py::TestOutboxMessageCreation::test_create_outbox_message -v

# Run tests matching a pattern
uv run pytest tests/ -k "outbox" -v

# Run tests and stop on first failure
uv run pytest tests/ -x

# Run tests with maximum verbosity
uv run pytest tests/ -vv -s

# Run only fast tests (exclude slow)
uv run pytest tests/ -m "not slow" -v
```

## Test Markers

Tests are marked with markers for easy filtering:

- `@pytest.mark.unit`: Unit tests (should run in < 1 second each)
- `@pytest.mark.integration`: Integration tests (may require external services)
- `@pytest.mark.slow`: Tests that take longer (> 5 seconds)

## Fixtures

### Database Fixtures

**`db_engine`** - SQLAlchemy async engine
```python
@pytest.fixture
async def db_engine():
    """Create an in-memory SQLite database engine for testing."""
```

**`db_session`** - Async database session
```python
@pytest.fixture
async def db_session(db_engine):
    """Create a database session for tests."""
```

**`mock_session`** - Mock async session for integration tests
```python
@pytest_asyncio.fixture
async def mock_session():
    """Provide a mock async database session."""
```

### Using Fixtures

```python
@pytest.mark.asyncio
async def test_something(db_session):
    """Test using database session fixture."""
    # session is automatically provided
    result = await db_session.execute(...)
```

## Writing Tests

### Unit Test Example

```python
@pytest.mark.unit
class TestFeature:
    """Test a specific feature."""
    
    def test_something(self):
        """Test a specific behavior."""
        obj = MyClass()
        assert obj.method() == expected_value
```

### Async Unit Test Example

```python
@pytest.mark.unit
class TestAsyncFeature:
    """Test async functionality."""
    
    @pytest.mark.asyncio
    async def test_async_operation(self):
        """Test async behavior."""
        result = await async_function()
        assert result == expected_value
```

### Integration Test Example

```python
@pytest.mark.integration
class TestDatabaseIntegration:
    """Test interaction with database."""
    
    @pytest.mark.asyncio
    async def test_insert_and_query(self, db_session):
        """Test inserting and querying data."""
        # Create object
        obj = MyModel(...)
        db_session.add(obj)
        await db_session.commit()
        
        # Query
        result = await db_session.query(MyModel).first()
        assert result.id == obj.id
```

## Coverage

### Viewing Coverage Reports

```bash
# Generate HTML coverage report
uv run pytest tests/ --cov=. --cov-report=html:htmlcov

# Open the report
open htmlcov/index.html        # macOS
xdg-open htmlcov/index.html    # Linux
start htmlcov/index.html       # Windows
```

### Coverage Thresholds

The project targets **85% code coverage** minimum. Coverage configuration is in:
- `.coveragerc` - Coverage.py configuration
- `pyproject.toml` - Tool settings

### Interpreting Coverage

```
Name              Stmts  Miss  Cover
────────────────────────────────────
main.py               5     0   100%
outbox.py            50     3    94%
worker.py            45     8    82%
────────────────────────────────────
TOTAL               100    11    89%
```

- **Stmts**: Total statements (lines of code)
- **Miss**: Number of statements not covered by tests
- **Cover**: Percentage of statements covered

**Goal: Cover > 85% of statements**

## Best Practices

1. **Test Naming**: Use descriptive names that explain what is being tested
   ```python
   def test_outbox_message_transitions_from_pending_to_sent():  # Good
   def test_message():  # Bad
   ```

2. **Arrange-Act-Assert**: Structure tests with clear sections
   ```python
   def test_something():
       # Arrange
       obj = MyClass()
       
       # Act
       result = obj.method()
       
       # Assert
       assert result == expected
   ```

3. **One Assertion Per Test**: Each test should verify one behavior
   ```python
   # Good
   def test_creates_message():
       msg = OutboxMessage(...)
       assert msg.status == "pending"
   
   # Avoid
   def test_message():
       msg = OutboxMessage(...)
       assert msg.status == "pending"
       assert msg.created_at is not None
       assert msg.aggregate_id == "test"
   ```

4. **Use Fixtures**: Share common setup code
   ```python
   def test_something(db_session, mock_session):
       # Fixtures are automatically injected
       pass
   ```

5. **Mock External Services**: Use mocks for external dependencies
   ```python
   @patch('requests.get')
   def test_api_call(mock_get):
       mock_get.return_value.json.return_value = {...}
       result = my_function()
       assert result == expected
   ```

## Continuous Integration

Tests are automatically run:
- On every **push** to any branch (unit tests)
- On **pull requests** (all tests)
- **Nightly** (full test suite including slow tests)

See `.github/workflows/tests.yml` for CI/CD configuration.

## Troubleshooting

### "ModuleNotFoundError"

```bash
# Ensure dependencies are installed
uv sync

# Or install test dependencies
uv pip install -e ".[dev]"
```

### "asyncio.InvalidStateError"

Ensure async tests are properly marked:
```python
@pytest.mark.asyncio
async def test_async():
    pass
```

### "Database connection refused"

Start PostgreSQL for integration tests:
```bash
docker-compose up -d postgres
```

### "Coverage report not generated"

Check permissions and retry:
```bash
rm -rf htmlcov/
uv run pytest tests/ --cov=. --cov-report=html:htmlcov
```

## References

- [pytest Documentation](https://docs.pytest.org/)
- [pytest-asyncio](https://pytest-asyncio.readthedocs.io/)
- [pytest-cov](https://pytest-cov.readthedocs.io/)
- [Coverage.py](https://coverage.readthedocs.io/)

---

**Maintained by:** QA Engineer Team  
**Last Updated:** May 9, 2026
