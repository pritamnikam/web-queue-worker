# Database Master Skill
Description: Specialized toolset for SQLAlchemy and PostgreSQL management.

## Capabilities
1. **Schema Check:** Analyze current models vs the `outbox` table.
2. **Migration Generator:** Use Alembic to generate versioned migrations.

## Instructions
When the user asks to "update schema", always check if the `Outbox` and `Inbox` tables are preserved to maintain the transactional integrity of the worker system.