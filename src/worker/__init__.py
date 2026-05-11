"""Outbox relay worker - publishes pending outbox messages to Artemis."""
import asyncio
import logging
from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import settings
from src.database import async_session_maker
from src.models import Outbox, OutboxStatus

logger = logging.getLogger(__name__)


class OutboxRelay:
    """
    Background worker that relays outbox messages to Apache ActiveMQ Artemis.
    
    Workflow:
    1. Query pending outbox messages
    2. Publish each to Artemis via STOMP
    3. Mark as sent on success
    4. Mark as failed with retry count on failure
    """
    
    def __init__(self):
        self.running = False
        self.max_retries = 3
    
    async def start(self):
        """Start the outbox relay worker."""
        self.running = True
        logger.info("Starting Outbox Relay worker...")
        
        try:
            while self.running:
                await self.process_pending_messages()
                await asyncio.sleep(settings.OUTBOX_RELAY_INTERVAL)
        except asyncio.CancelledError:
            logger.info("Outbox Relay worker stopped")
            self.running = False
        except Exception as e:
            logger.error(f"Outbox Relay error: {e}", exc_info=True)
            raise
    
    async def stop(self):
        """Stop the outbox relay worker gracefully."""
        logger.info("Stopping Outbox Relay worker...")
        self.running = False
    
    async def process_pending_messages(self):
        """Process all pending outbox messages."""
        async with async_session_maker() as session:
            try:
                # Query pending messages, limited to batch size
                result = await session.execute(
                    select(Outbox)
                    .where(Outbox.status == OutboxStatus.PENDING)
                    .order_by(Outbox.created_at)
                    .limit(settings.OUTBOX_BATCH_SIZE)
                )
                pending_messages = result.scalars().all()
                
                if not pending_messages:
                    return
                
                logger.debug(f"Processing {len(pending_messages)} pending outbox messages")
                
                # Process each message
                for message in pending_messages:
                    await self.publish_message(session, message)
                
                await session.commit()
                logger.info(f"Successfully processed {len(pending_messages)} messages")
            
            except Exception as e:
                await session.rollback()
                logger.error(f"Error processing pending messages: {e}", exc_info=True)
    
    async def publish_message(
        self, 
        session: AsyncSession, 
        message: Outbox
    ) -> bool:
        """
        Publish a message to Artemis.
        
        In production, this would use stomp.py to connect to Artemis.
        For now, we simulate successful publishing.
        """
        try:
            # TODO: Implement actual STOMP publishing
            # stomp_client = stompy.Connection([("localhost", 61616)])
            # stomp_client.connect()
            # stomp_client.send(
            #     destination=f"/queue/{message.event_type}",
            #     body=json.dumps(message.payload),
            #     headers={"persistent": "true"}
            # )
            # stomp_client.disconnect()
            
            # Simulate successful publishing
            logger.debug(f"Publishing message {message.id} (aggregate: {message.aggregate_id})")
            
            # Mark as sent
            message.status = OutboxStatus.SENT
            message.sent_at = datetime.now(timezone.utc)
            message.retry_count = 0
            
            return True
        
        except Exception as e:
            logger.warning(f"Failed to publish message {message.id}: {e}")
            
            # Increment retry count
            message.retry_count += 1
            
            # Mark as failed if retries exceeded
            if message.retry_count >= self.max_retries:
                message.status = OutboxStatus.FAILED
                message.failed_at = datetime.now(timezone.utc)
                message.error_message = str(e)
                logger.error(f"Message {message.id} failed after {self.max_retries} retries")
            
            return False


# Global instance
outbox_relay = OutboxRelay()
