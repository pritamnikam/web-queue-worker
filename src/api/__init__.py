"""API routes for web-queue-worker."""
from typing import Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import uuid

from src.database import get_session
from src.models import Task, Outbox, OutboxStatus

router = APIRouter(prefix="/api/v1", tags=["tasks"])


class TaskCreateRequest:
    """Request model for creating a task."""
    title: str
    description: Optional[str] = None


class TaskResponse:
    """Response model for tasks."""
    id: str
    title: str
    description: Optional[str]
    status: str
    created_at: datetime


@router.post("/tasks", status_code=status.HTTP_201_CREATED)
async def create_task(
    title: str,
    description: Optional[str] = None,
    session: AsyncSession = Depends(get_session),
):
    """
    Create a new task using the Transactional Outbox pattern.
    
    This endpoint demonstrates the outbox pattern:
    1. Create the task
    2. Create an outbox message in the SAME transaction
    3. Commit atomically
    4. A background relay will pick up the outbox message and publish it to Artemis
    
    This guarantees reliable delivery even if the app crashes after task creation.
    """
    task_id = str(uuid.uuid4())
    
    try:
        # Create task
        task = Task(
            id=task_id,
            title=title,
            description=description,
            status="pending"
        )
        session.add(task)
        
        # Create outbox message (SAME TRANSACTION)
        outbox_message = Outbox(
            aggregate_id=task_id,
            event_type="TaskCreated",
            payload={
                "task_id": task_id,
                "title": title,
                "description": description,
            },
            status=OutboxStatus.PENDING
        )
        session.add(outbox_message)
        
        # Commit atomically - both created or both rolled back
        await session.commit()
        
        return {
            "id": task_id,
            "title": title,
            "description": description,
            "status": "pending",
            "created_at": task.created_at.isoformat(),
            "message": "Task created and queued for processing"
        }
    
    except Exception as e:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create task: {str(e)}"
        )


@router.get("/tasks/{task_id}")
async def get_task(
    task_id: str,
    session: AsyncSession = Depends(get_session)
):
    """Get task details by ID."""
    result = await session.execute(
        select(Task).where(Task.id == task_id)
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "status": task.status,
        "created_at": task.created_at.isoformat(),
        "updated_at": task.updated_at.isoformat()
    }


@router.get("/health")
async def health_check():
    """Health check endpoint for Kubernetes probes."""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


@router.get("/tasks")
async def list_tasks(
    status: Optional[str] = None,
    limit: int = 100,
    session: AsyncSession = Depends(get_session)
):
    """List tasks with optional filtering by status."""
    query = select(Task)
    
    if status:
        query = query.where(Task.status == status)
    
    query = query.limit(limit)
    
    result = await session.execute(query)
    tasks = result.scalars().all()
    
    return {
        "count": len(tasks),
        "items": [
            {
                "id": task.id,
                "title": task.title,
                "status": task.status,
                "created_at": task.created_at.isoformat()
            }
            for task in tasks
        ]
    }
