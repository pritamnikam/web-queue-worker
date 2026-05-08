# Visualizer Skill
Description: Templates for system diagrams.

## Mermaid.js Request Lifecycle Template
sequenceDiagram
    participant User
    participant API as FastAPI (Producer)
    participant DB as Postgres (Outbox)
    participant Broker as ActiveMQ Artemis
    participant Worker as Python (Consumer)
    
    User->>API: POST /task
    API->>DB: Save Business Data + Outbox (1 Transaction)
    Note over API,DB: Atomic Guarantee
    API-->>User: 202 Accepted
    DB->>Broker: Relay pushes to Queue
    Broker->>Worker: Dispatch to Competing Consumer
    Worker->>DB: Check Inbox + Process + Save (1 Transaction)
    Worker->>Broker: ACK Message