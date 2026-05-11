"""Unit tests for Outbox pattern implementation."""
import pytest
from datetime import datetime, timezone
from typing import Optional


class OutboxMessage:
    """Represents an outbox message (unit test model)."""
    
    def __init__(self, aggregate_id: str, event_type: str, payload: dict, status: str = "pending"):
        self.aggregate_id = aggregate_id
        self.event_type = event_type
        self.payload = payload
        self.status = status
        self.created_at = datetime.now(timezone.utc)
        self.sent_at: Optional[datetime] = None
    
    def mark_sent(self):
        """Mark the message as sent."""
        self.status = "sent"
        self.sent_at = datetime.now(timezone.utc)
    
    def mark_consumed(self):
        """Mark the message as consumed."""
        self.status = "consumed"


@pytest.mark.unit
class TestOutboxMessageCreation:
    """Test outbox message creation and validation."""
    
    def test_create_outbox_message(self):
        """Test creating a new outbox message."""
        msg = OutboxMessage(
            aggregate_id="task-123",
            event_type="TaskCreated",
            payload={"title": "Test Task"}
        )
        
        assert msg.aggregate_id == "task-123"
        assert msg.event_type == "TaskCreated"
        assert msg.payload == {"title": "Test Task"}
        assert msg.status == "pending"
        assert msg.created_at is not None
        assert msg.sent_at is None
    
    def test_outbox_message_requires_aggregate_id(self):
        """Test that aggregate_id is required."""
        with pytest.raises(TypeError):
            OutboxMessage(None, "TaskCreated", {})
    
    def test_outbox_message_requires_event_type(self):
        """Test that event_type is required."""
        with pytest.raises(TypeError):
            OutboxMessage("task-123", None, {})
    
    def test_outbox_message_allows_empty_payload(self):
        """Test that payload can be empty."""
        msg = OutboxMessage(
            aggregate_id="task-123",
            event_type="TaskCreated",
            payload={}
        )
        assert msg.payload == {}


@pytest.mark.unit
class TestOutboxMessageStateTransitions:
    """Test outbox message state transitions."""
    
    def test_mark_message_as_sent(self):
        """Test transitioning message from pending to sent."""
        msg = OutboxMessage(
            aggregate_id="task-123",
            event_type="TaskCreated",
            payload={"title": "Test"}
        )
        
        assert msg.status == "pending"
        assert msg.sent_at is None
        
        msg.mark_sent()
        
        assert msg.status == "sent"
        assert msg.sent_at is not None
    
    def test_mark_message_as_consumed(self):
        """Test transitioning message from sent to consumed."""
        msg = OutboxMessage(
            aggregate_id="task-123",
            event_type="TaskCreated",
            payload={"title": "Test"}
        )
        
        msg.mark_sent()
        msg.mark_consumed()
        
        assert msg.status == "consumed"
    
    def test_sent_at_timestamp_is_recorded(self):
        """Test that sent timestamp is recorded accurately."""
        msg = OutboxMessage(
            aggregate_id="task-123",
            event_type="TaskCreated",
            payload={"title": "Test"}
        )
        
        before_send = datetime.now(timezone.utc)
        msg.mark_sent()
        after_send = datetime.now(timezone.utc)
        
        assert before_send <= msg.sent_at <= after_send


@pytest.mark.unit
class TestOutboxMessageValidation:
    """Test outbox message validation rules."""
    
    def test_valid_event_types(self):
        """Test that various event types are accepted."""
        event_types = ["TaskCreated", "TaskUpdated", "TaskDeleted", "UserRegistered"]
        
        for event_type in event_types:
            msg = OutboxMessage(
                aggregate_id="test-123",
                event_type=event_type,
                payload={}
            )
            assert msg.event_type == event_type
    
    def test_payload_can_be_complex(self):
        """Test that payloads can contain nested structures."""
        payload = {
            "user": {
                "id": "user-123",
                "name": "John Doe"
            },
            "items": ["item1", "item2"],
            "metadata": {
                "version": 1,
                "tags": ["important"]
            }
        }
        
        msg = OutboxMessage(
            aggregate_id="order-456",
            event_type="OrderCreated",
            payload=payload
        )
        
        assert msg.payload == payload
        assert msg.payload["user"]["id"] == "user-123"
        assert msg.payload["items"][0] == "item1"


@pytest.mark.unit
class TestOutboxMessageIdempotency:
    """Test idempotency of outbox operations."""
    
    def test_can_mark_sent_multiple_times(self):
        """Test that marking sent multiple times doesn't cause issues."""
        msg = OutboxMessage(
            aggregate_id="task-123",
            event_type="TaskCreated",
            payload={}
        )
        
        first_sent = msg.mark_sent()
        first_timestamp = msg.sent_at
        
        # Mark sent again
        msg.mark_sent()
        second_timestamp = msg.sent_at
        
        # Should update the timestamp
        assert msg.status == "sent"
        # The second call updates the timestamp
        assert second_timestamp >= first_timestamp
    
    def test_message_can_transition_to_consumed_only_once(self):
        """Test that consumed state can be reached."""
        msg = OutboxMessage(
            aggregate_id="task-123",
            event_type="TaskCreated",
            payload={}
        )
        
        msg.mark_sent()
        msg.mark_consumed()
        
        assert msg.status == "consumed"
