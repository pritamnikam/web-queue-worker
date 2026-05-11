# Architecture - Web Queue Worker

## System Overview

The **Web Queue Worker** is a distributed task processing system that implements the **Transactional Outbox Pattern** to guarantee reliable message delivery between service components.

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │ HTTP POST
       ▼
┌──────────────────────────────────────┐
│       FastAPI Web Server             │
│  (Receives task requests)            │
└──────┬───────────────────────────────┘
       │ INSERT + COMMIT (atomic)
       ▼
┌──────────────────────────────────────┐
│      PostgreSQL Database             │
│  ┌────────────────────────────────┐  │
│  │  Outbox Table (Tasks to Send)  │  │
│  │  - aggregate_id                │  │
│  │  - event_type                  │  │
│  │  - payload                     │  │
│  │  - status (pending/sent)       │  │
│  └────────────────────────────────┘  │
└──────┬───────────────────────────────┘
       │ Background Outbox Relay
       ▼
┌──────────────────────────────────────┐
│  Apache ActiveMQ Artemis             │
│  (Message Broker - STOMP Protocol)   │
└──────┬───────────────────────────────┘
       │ Message Delivery
       ▼
┌──────────────────────────────────────┐
│   Worker Processes                   │
│  (Process tasks from message queue)  │
└──────┬───────────────────────────────┘
       │ Task Completed (inbox pattern)
       ▼
┌──────────────────────────────────────┐
│      PostgreSQL Database             │
│  ┌────────────────────────────────┐  │
│  │  Inbox Table (Processed Tasks) │  │
│  │  - message_id (idempotency)    │  │
│  │  - processing_result           │  │
│  │  - processed_at                │  │
│  └────────────────────────────────┘  │
└──────────────────────────────────────┘
```

## C4 Model

### Level 1: System Context

The Web Queue Worker system interfaces with:
- **Clients**: Applications submitting tasks via HTTP
- **Message Broker**: Apache ActiveMQ Artemis for message delivery
- **Database**: PostgreSQL for persistent storage

### Level 2: Container Diagram

```
┌────────────────────────────────────────────────────────────────┐
│                        Web Queue Worker                        │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │  FastAPI Application (Port 8000)                        │  │
│  │  ├─ POST /tasks (Create task)                          │  │
│  │  ├─ GET /tasks/{id} (Get status)                       │  │
│  │  ├─ GET /health (Health check)                         │  │
│  │  └─ Outbox Relay (async background worker)             │  │
│  └──────────────┬──────────────────────────────────────────┘  │
│                 │                                              │
│  ┌──────────────▼──────────────────────────────────────────┐  │
│  │  PostgreSQL Database (Port 5432)                        │  │
│  │  ├─ outbox table (pending messages)                     │  │
│  │  ├─ inbox table (processed messages)                    │  │
│  │  ├─ tasks table (task definitions)                      │  │
│  │  └─ workers table (worker status)                       │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                │
└────────────────────────────────────────────────────────────────┘
                            │
                            │ STOMP
                            ▼
┌────────────────────────────────────────────────────────────────┐
│          Apache ActiveMQ Artemis (Port 61616)                 │
│          - Task Processing Queue                              │
│          - Dead Letter Queue (failed tasks)                   │
└────────────────────────────────────────────────────────────────┘
```

## Data Flow - Journey of a Request

### 1. Task Submission (HTTP)

```
Client                              FastAPI
  │                                   │
  ├─ POST /tasks                     │
  │  {"title": "Process Image"}      │
  │                                   │
  │                            ┌──────▼──────┐
  │                            │ Validate    │
  │                            │ Request     │
  │                            └──────┬──────┘
  │                                   │
  │                            ┌──────▼──────────┐
  │                            │ Create Outbox   │
  │                            │ Message (atomic)│
  │                            └──────┬──────────┘
  │                                   │
  │◀─ 201 Created (task_id: 123) ─────┤
  │   {status: "pending"}             │
```

### 2. Outbox Relay (Background)

```
PostgreSQL                          Artemis
  │                                   │
  │ Read pending                     │
  │ outbox messages                  │
  │                                   │
  ├─ SELECT * FROM outbox           │
  │  WHERE status = 'pending'        │
  │                                   │
  │ UPDATE status='sent'             │
  │ WHERE id IN (123, 124, 125)      │
  │                                   │
  │                            ┌──────▼──────────┐
  │                            │ Publish STOMP   │
  │                            │ Message         │
  │                            └──────┬──────────┘
  │                                   │
  │ Record delivery ────────────────▶│
  │ UPDATE outbox                    │
  │ SET delivered_at = NOW()         │
```

### 3. Worker Processing

```
Artemis              Worker Process          PostgreSQL
  │                      │                      │
  │ STOMP message        │                      │
  ├─────────────────────▶│                      │
  │                      │                      │
  │                 ┌────▼─────┐               │
  │                 │ Process   │               │
  │                 │ Task      │               │
  │                 └────┬──────┘               │
  │                      │                      │
  │                      │ INSERT inbox record  │
  │                      │ (message_id,result)  │
  │                      ├─────────────────────▶│
  │                      │                      │
  │                      │ COMMIT              │
  │                      │ (idempotency check) │
  │                      │                      │
  │◀─ ACK ─────────────┤                      │
```

### 4. Inbox Pattern (Idempotency)

```
┌─────────────────────────────────────────────────┐
│        Idempotency via Inbox Pattern            │
├─────────────────────────────────────────────────┤
│                                                 │
│  Message arrives:                              │
│  STOMP_ID = "msg-12345"                       │
│                                                 │
│  ┌──────────────────────────────────────────┐  │
│  │ SELECT * FROM inbox                      │  │
│  │ WHERE stomp_message_id = 'msg-12345'    │  │
│  │                                          │  │
│  │ If NOT exists:                          │  │
│  │   - Process the message                 │  │
│  │   - INSERT into inbox (record delivery) │  │
│  │   - COMMIT                              │  │
│  │                                          │  │
│  │ If exists:                              │  │
│  │   - Duplicate detected (safe to ignore) │  │
│  │   - ACK message (idempotent)            │  │
│  └──────────────────────────────────────────┘  │
│                                                 │
│  Result: No duplicate processing ✓             │
└─────────────────────────────────────────────────┘
```

## Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **API** | FastAPI + Uvicorn | HTTP request handling |
| **Database** | PostgreSQL | Persistent storage (outbox/inbox) |
| **Message Broker** | Apache ActiveMQ Artemis | Reliable message delivery |
| **Protocol** | STOMP | Message broker communication |
| **ORM** | SQLAlchemy + asyncpg | Async database access |
| **Python** | 3.12+ | Runtime environment |
| **Package Manager** | uv | Dependency management |
| **Containerization** | Docker + Docker Compose | Local dev & production |
| **Testing** | pytest + pytest-asyncio | Test framework |
| **Coverage** | pytest-cov | Code coverage reporting |

## Key Patterns

### 1. Transactional Outbox

**Problem**: Guarantee that when a task is created, a message is reliably delivered to the broker.

**Solution**:
1. Create task + outbox record in **single atomic transaction**
2. Background relay reads outbox and publishes to broker
3. On successful delivery, mark as sent
4. No message loss, even on crashes

```python
async with db.transaction():
    task = Task(...)
    db.add(task)
    
    outbox_msg = OutboxMessage(
        aggregate_id=task.id,
        event_type="TaskCreated",
        payload=task.to_dict()
    )
    db.add(outbox_msg)
    await db.commit()  # Atomic
```

### 2. Inbox Pattern

**Problem**: Process messages exactly once, even with retries and duplicates.

**Solution**:
1. Check if message already processed (inbox table)
2. Process message only if not seen before
3. Record in inbox table atomically with results
4. Idempotent message handling

```python
result = await db.execute(
    select(Inbox)
    .where(Inbox.message_id == stomp_message_id)
)

if not result.scalar():
    # New message - process it
    process_message(msg)
    inbox_record = Inbox(message_id=stomp_message_id, result=result)
    db.add(inbox_record)
    await db.commit()
else:
    # Duplicate - safe to ignore
    pass
```

### 3. Async-First Architecture

- All I/O operations are non-blocking
- FastAPI with async request handlers
- SQLAlchemy with asyncpg for async database access
- asyncio for concurrent task processing

## Deployment

### Development

```bash
docker-compose up
# - PostgreSQL on :5432
# - Artemis on :61616 (STOMP) and :8161 (Admin)
# - FastAPI on :8000
```

### Production

```bash
# Build production image (tests excluded)
docker build --target production -t web-queue-worker:v1.0.0 .

# Deploy to Kubernetes
helm install web-queue-worker ./helm/web-queue-worker \
    --set replicas=3 \
    --set image.tag=v1.0.0
```

## Scaling Considerations

### Horizontal Scaling

- **API Servers**: Deploy multiple FastAPI instances behind load balancer
- **Workers**: Scale worker pool based on queue depth
- **Database**: Use read replicas for reporting; single writer for transactions

### Queue Depth Monitoring

```sql
-- Monitor outbox messages waiting to be sent
SELECT COUNT(*) FROM outbox WHERE status = 'pending';

-- Monitor processing lag
SELECT MAX(created_at) - NOW() as oldest_pending FROM outbox;
```

## References

- **C4 Model**: https://c4model.com/
- **Transactional Outbox**: https://microservices.io/patterns/data/transactional-outbox.html
- **Inbox Pattern**: https://microservices.io/patterns/data/event-sourcing.html
- **FastAPI**: https://fastapi.tiangolo.com/
- **Apache Artemis**: https://activemq.apache.org/artemis/

---

**Maintained by:** Architecture & Chronicler Teams  
**Last Updated:** May 9, 2026
