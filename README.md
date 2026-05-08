# Web Queue Worker

A production-ready distributed task queue system built with **FastAPI**, **Apache ActiveMQ Artemis**, and **PostgreSQL**, implementing the transactional outbox pattern for guaranteed message delivery.

## Features

- **Asynchronous Processing**: FastAPI with uvicorn for high-performance request handling
- **Reliable Messaging**: Apache ActiveMQ Artemis with STOMP protocol support
- **Data Persistence**: PostgreSQL with async SQLAlchemy ORM
- **Transactional Consistency**: Outbox pattern ensures no lost messages
- **Type Safety**: Full Python type hints with Pydantic V2
- **Cloud-Native**: Docker and Kubernetes ready

## Quick Start

```bash
# 1. Create directory and initialize with uv
mkdir web-queue-worker && cd web-queue-worker
uv init --app
uv add fastapi uvicorn stomp.py sqlalchemy[asyncio] asyncpg

# 2. Create the Copilot Configuration hierarchy
mkdir -p .github/agents
mkdir -p .github/skills/db-master
touch .github/copilot-instructions.md
```

### Step 2: VS Code Settings (Agentic Mode)
Open your `.vscode/settings.json`. These settings enable the latest agent discovery and the specific Python environment managed by `uv`.

```json
{
  "github.copilot.chat.agentFilesLocations": [".github/agents"],
  "github.copilot.chat.organizationCustomAgents.enabled": true,
  "chat.agentSkills.enabled": true,
  "python.defaultInterpreterPath": "${workspaceFolder}/.venv/bin/python",
  "python.terminal.activateEnvInCurrentTerminal": true,
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.fixAll.eslint": "always",
    "source.organizeImports": "always"
  }
}
```

### Step 3: Custom Project Instructions
The `.github/copilot-instructions.md` file is the "North Star" for all agents in this repo.


### Summary of your Level 10 Workspace

* **The Brain:** `@architect` (Coordinates everything).
* **The Builder:** `@implementer` (Writes the Python/FastAPI code).
* **The Gatekeeper:** `@reviewer` (Checks for race conditions).
* **The Deployer:** `@operator` (Handles K8s, Docker, and Helm).
* **The Writer:** `@chronicler` (Creates diagrams and runbooks).
* **The Auditor:** `@qa-engineer` (Ensures 90% coverage and system reliability).


### Final Master Prompt
1.  **Kickoff:** Type `@architect Setup the base project structure following the outbox pattern.`
    *   *Result:* The Architect will analyze your instructions and delegate to the `implementer`.
2.  **Schema Work:** Type `use the db-master skill to create the outbox and inbox tables.`
    *   *Result:* Copilot loads the specific instructions from `SKILL.md`.
3.  **Validation:** Type `@architect review the connection logic for ActiveMQ Artemis.`
4. "@architect have @implementer write the worker logic, then ask @reviewer to verify the idempotency of the inbox pattern." 
5. **Prompt:** "@architect, coordinate with @operator and @implementer to containerize the current app. Use the `k8s-tuner` skill to ensure the Worker deployment has 3 replicas and the correct STOMP environment variables to connect to Artemis. Generate the Dockerfile, docker-compose.yaml for local dev, and a basic Helm chart."
6. "@architect, initialize the database schema and scale the worker deployment to 5 replicas in the helm chart."
7. In your VS Code Copilot Chat, run this "God-Mode" command:
> **"@architect: We are ready to ship.
> 1. Use @implementer to verify the latest FastAPI endpoints.
> 2. Use @operator to generate the final Helm charts and a `k8s-deploy.sh` script.
> 3. Use @chronicler to generate a comprehensive `README.md` and `ARCH.md` using the `visualizer` skill templates.
> 4. Ensure the runbook includes how to monitor queue depth in the Artemis UI."**
> 
> 
8. Final Master Prompt

In VS Code, run this to trigger the entire pipeline:

> **"@architect: The core features are done.
> 1. Have @qa-engineer generate unit and integration tests for the Outbox pattern.
> 2. Use the `test-architect` skill to setup TestContainers for Postgres.
> 3. Have @operator add a `test` stage to the Dockerfile.
> 4. Have @chronicler update the Runbook with instructions on how to view the coverage report."**
> 
> 
