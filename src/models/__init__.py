"""Database models for the Outbox pattern implementation."""
from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import Column, String, Integer, DateTime, Text, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import JSON
import enum

from src.database import Base


class OutboxStatus(str, enum.Enum):
    """Status of an outbox message."""
    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"


class InboxStatus(str, enum.Enum):
    """Status of an inbox message (processed)."""
    PROCESSED = "processed"


class Task(Base):
    """Task model - user-submitted tasks."""
    
    __tablename__ = "tasks"
    
    id = Column(String, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(50), default="pending", index=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class Outbox(Base):
    """
    Outbox table - guarantees reliable message delivery.
    
    Pattern: Transactional Outbox
    - When a task is created, an outbox record is created in the SAME transaction
    - A background relay reads pending outbox messages and publishes to Artemis
    - Once sent successfully, the message is marked as sent
    - This guarantees no message loss even if the app crashes after task creation
    """
    
    __tablename__ = "outbox"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    aggregate_id = Column(String(255), nullable=False, index=True)
    event_type = Column(String(100), nullable=False)
    payload = Column(JSON, nullable=False)
    status = Column(SQLEnum(OutboxStatus), default=OutboxStatus.PENDING, index=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
    sent_at = Column(DateTime(timezone=True), nullable=True, index=True)
    failed_at = Column(DateTime(timezone=True), nullable=True)
    error_message = Column(Text, nullable=True)
    retry_count = Column(Integer, default=0)


class Inbox(Base):
    """
    Inbox table - prevents duplicate message processing.
    
    Pattern: Inbox/Idempotency Key
    - When a worker processes a message, it checks if the message_id already exists in inbox
    - If not, process the message and insert into inbox (atomic)
    - If yes, skip processing (idempotent - safe to retry)
    - This guarantees each message is processed exactly once, even with retries
    """
    
    __tablename__ = "inbox"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    message_id = Column(String(255), nullable=False, unique=True, index=True)
    source_aggregate_id = Column(String(255), nullable=False, index=True)
    event_type = Column(String(100), nullable=False)
    payload = Column(JSON, nullable=True)
    status = Column(SQLEnum(InboxStatus), default=InboxStatus.PROCESSED)
    result = Column(JSON, nullable=True)
    processed_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
