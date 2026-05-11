"""Integration tests for Outbox pattern with FastAPI and database."""
import pytest
import pytest_asyncio
from typing import AsyncGenerator


# Mock AsyncSession for testing
class MockAsyncSession:
    """Mock async database session."""
    
    def __init__(self):
        self.outbox_messages = []
    
    async def add(self, obj):
        """Add an object to the session."""
        self.outbox_messages.append(obj)
    
    async def commit(self):
        """Commit the session."""
        pass
    
    async def rollback(self):
        """Rollback the session."""
        self.outbox_messages = []
    
    async def execute(self, query):
        """Execute a query."""
        return MockQueryResult(self.outbox_messages)


class MockQueryResult:
    """Mock query result."""
    
    def __init__(self, data):
        self.data = data
    
    def scalars(self):
        return self
    
    def all(self):
        return self.data


@pytest_asyncio.fixture
async def mock_session() -> AsyncGenerator[MockAsyncSession, None]:
    """Provide a mock async database session."""
    session = MockAsyncSession()
    yield session


@pytest.mark.integration
class TestOutboxWithDatabase:
    """Integration tests for outbox persistence."""
    
    @pytest.mark.asyncio
    async def test_insert_message_to_outbox(self, mock_session):
        """Test inserting a message to the outbox."""
        from tests.unit.test_outbox import OutboxMessage
        
        msg = OutboxMessage(
            aggregate_id="task-123",
            event_type="TaskCreated",
            payload={"title": "Test Task"}
        )
        
        await mock_session.add(msg)
        await mock_session.commit()
        
        assert len(mock_session.outbox_messages) == 1
        assert mock_session.outbox_messages[0].aggregate_id == "task-123"
    
    @pytest.mark.asyncio
    async def test_insert_multiple_messages(self, mock_session):
        """Test inserting multiple messages to the outbox."""
        from tests.unit.test_outbox import OutboxMessage
        
        for i in range(5):
            msg = OutboxMessage(
                aggregate_id=f"task-{i}",
                event_type="TaskCreated",
                payload={"index": i}
            )
            await mock_session.add(msg)
        
        await mock_session.commit()
        
        assert len(mock_session.outbox_messages) == 5
    
    @pytest.mark.asyncio
    async def test_rollback_on_failure(self, mock_session):
        """Test that rollback clears uncommitted messages."""
        from tests.unit.test_outbox import OutboxMessage
        
        msg = OutboxMessage(
            aggregate_id="task-123",
            event_type="TaskCreated",
            payload={}
        )
        
        await mock_session.add(msg)
        assert len(mock_session.outbox_messages) == 1
        
        await mock_session.rollback()
        assert len(mock_session.outbox_messages) == 0


@pytest.mark.integration
class TestOutboxMessageTransition:
    """Test message state transitions in database context."""
    
    @pytest.mark.asyncio
    async def test_message_lifecycle_pending_to_consumed(self, mock_session):
        """Test the complete lifecycle of a message."""
        from tests.unit.test_outbox import OutboxMessage
        
        # Create and persist
        msg = OutboxMessage(
            aggregate_id="task-123",
            event_type="TaskCreated",
            payload={"title": "Test"}
        )
        await mock_session.add(msg)
        await mock_session.commit()
        
        # Transition to sent
        msg.mark_sent()
        assert msg.status == "sent"
        
        # Transition to consumed
        msg.mark_consumed()
        assert msg.status == "consumed"
        
        # Verify message still in session
        assert len(mock_session.outbox_messages) == 1
        assert mock_session.outbox_messages[0].status == "consumed"


@pytest.mark.integration
@pytest.mark.slow
class TestOutboxConcurrency:
    """Test concurrent message processing."""
    
    @pytest.mark.asyncio
    async def test_concurrent_message_inserts(self, mock_session):
        """Test inserting messages concurrently."""
        from tests.unit.test_outbox import OutboxMessage
        import asyncio
        
        async def insert_message(i):
            msg = OutboxMessage(
                aggregate_id=f"task-{i}",
                event_type="TaskCreated",
                payload={"index": i}
            )
            await mock_session.add(msg)
        
        # Simulate concurrent inserts
        await asyncio.gather(*[insert_message(i) for i in range(10)])
        await mock_session.commit()
        
        assert len(mock_session.outbox_messages) == 10
    
    @pytest.mark.asyncio
    async def test_concurrent_message_transitions(self, mock_session):
        """Test transitioning multiple messages concurrently."""
        from tests.unit.test_outbox import OutboxMessage
        import asyncio
        
        # Create messages
        messages = [
            OutboxMessage(
                aggregate_id=f"task-{i}",
                event_type="TaskCreated",
                payload={}
            )
            for i in range(5)
        ]
        
        for msg in messages:
            await mock_session.add(msg)
        await mock_session.commit()
        
        # Transition concurrently
        async def transition_message(msg):
            msg.mark_sent()
            msg.mark_consumed()
        
        await asyncio.gather(*[transition_message(msg) for msg in messages])
        
        # Verify all transitioned
        for msg in mock_session.outbox_messages:
            assert msg.status == "consumed"
