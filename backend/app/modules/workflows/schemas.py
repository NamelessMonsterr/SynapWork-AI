"""
app/modules/workflows/schemas.py
Pydantic schemas for workflow API I/O.
"""

import uuid
from datetime import datetime

from sqlmodel import SQLModel

from app.modules.workflows.models import (
    EventType,
    TaskPriority,
    TaskStatus,
    WorkflowStatus,
)


# ── Workflow ──────────────────────────────────────────────────────

class WorkflowCreate(SQLModel):
    title: str
    description: str | None = None
    team_id: str | None = None
    department: str | None = None
    due_date: datetime | None = None


class WorkflowUpdate(SQLModel):
    title: str | None = None
    description: str | None = None
    status: WorkflowStatus | None = None
    due_date: datetime | None = None


class WorkflowPublic(SQLModel):
    id: uuid.UUID
    title: str
    description: str | None
    owner_id: uuid.UUID
    team_id: str | None
    department: str | None
    status: WorkflowStatus
    created_at: datetime
    due_date: datetime | None
    completed_at: datetime | None
    task_count: int = 0
    completed_task_count: int = 0


class WorkflowsPublic(SQLModel):
    data: list[WorkflowPublic]
    count: int


# ── Task ──────────────────────────────────────────────────────────

class TaskCreate(SQLModel):
    title: str
    description: str | None = None
    assignee_id: uuid.UUID | None = None
    priority: TaskPriority = TaskPriority.MEDIUM
    estimated_hours: float | None = None
    due_date: datetime | None = None


class TaskUpdate(SQLModel):
    title: str | None = None
    description: str | None = None
    assignee_id: uuid.UUID | None = None
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    actual_hours: float | None = None
    due_date: datetime | None = None


class TaskPublic(SQLModel):
    id: uuid.UUID
    workflow_id: uuid.UUID
    assignee_id: uuid.UUID | None
    title: str
    description: str | None
    status: TaskStatus
    priority: TaskPriority
    estimated_hours: float | None
    actual_hours: float | None
    created_at: datetime
    due_date: datetime | None
    completed_at: datetime | None


# ── Team Velocity ─────────────────────────────────────────────────

class TeamVelocityPublic(SQLModel):
    team_id: str
    week_start: datetime
    tasks_completed: int
    tasks_created: int
    avg_cycle_time_hours: float | None
    blocked_task_count: int
    cohort_size: int
