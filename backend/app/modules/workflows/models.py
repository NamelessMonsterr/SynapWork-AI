"""
app/modules/workflows/models.py
────────────────────────────────
Database tables for Workflow Intelligence Dashboard (Module 2).

Design:
- Workflow = a named process (e.g., "Q3 Product Launch")
- Task = individual work item inside a workflow
- WorkflowEvent = immutable audit log (append-only, never updated)
- TeamVelocitySnapshot = pre-aggregated team metrics (no individual data)
"""

import uuid
from datetime import datetime, timezone
from enum import Enum

from sqlmodel import Field, Relationship, SQLModel
from sqlalchemy import Column, DateTime, Text
from sqlalchemy import Column, Enum as SAEnum


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class WorkflowStatus(str, Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class TaskStatus(str, Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    IN_REVIEW = "in_review"
    DONE = "done"
    BLOCKED = "blocked"


class TaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class EventType(str, Enum):
    WORKFLOW_CREATED = "workflow_created"
    TASK_CREATED = "task_created"
    TASK_ASSIGNED = "task_assigned"
    TASK_STATUS_CHANGED = "task_status_changed"
    TASK_COMPLETED = "task_completed"
    BOTTLENECK_DETECTED = "bottleneck_detected"
    WORKFLOW_COMPLETED = "workflow_completed"


# ── Workflow ──────────────────────────────────────────────────────

class Workflow(SQLModel, table=True):
    __tablename__ = "workflow"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    title: str = Field(max_length=255)
    description: str | None = Field(
        default=None, sa_column=Column(Text)
    )
    owner_id: uuid.UUID = Field(foreign_key="user.id", index=True)
    team_id: str | None = Field(default=None, max_length=100, index=True)
    department: str | None = Field(default=None, max_length=100)
    status: WorkflowStatus = Field(
        default=WorkflowStatus.ACTIVE,
        sa_column=Column(SAEnum(WorkflowStatus, name="workflowstatus")),
    )
    created_at: datetime = Field(
        default_factory=utc_now,
        sa_column=Column(DateTime(timezone=True)),
    )
    due_date: datetime | None = Field(
        default=None,
        sa_column=Column(DateTime(timezone=True)),
    )
    completed_at: datetime | None = Field(
        default=None,
        sa_column=Column(DateTime(timezone=True)),
    )
    tasks: list["Task"] = Relationship(back_populates="workflow")
    events: list["WorkflowEvent"] = Relationship(back_populates="workflow")


# ── Task ──────────────────────────────────────────────────────────

class Task(SQLModel, table=True):
    __tablename__ = "task"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    workflow_id: uuid.UUID = Field(foreign_key="workflow.id", index=True)
    assignee_id: uuid.UUID | None = Field(
        default=None, foreign_key="user.id", index=True
    )
    title: str = Field(max_length=255)
    description: str | None = Field(
        default=None, sa_column=Column(Text)
    )
    status: TaskStatus = Field(
        default=TaskStatus.TODO,
        sa_column=Column(SAEnum(TaskStatus, name="taskstatus")),
    )
    priority: TaskPriority = Field(
        default=TaskPriority.MEDIUM,
        sa_column=Column(SAEnum(TaskPriority, name="taskpriority")),
    )
    estimated_hours: float | None = Field(default=None)
    actual_hours: float | None = Field(default=None)
    created_at: datetime = Field(
        default_factory=utc_now,
        sa_column=Column(DateTime(timezone=True)),
    )
    due_date: datetime | None = Field(
        default=None,
        sa_column=Column(DateTime(timezone=True)),
    )
    completed_at: datetime | None = Field(
        default=None,
        sa_column=Column(DateTime(timezone=True)),
    )
    workflow: Workflow = Relationship(back_populates="tasks")


# ── Workflow Event (Audit Log) ────────────────────────────────────

class WorkflowEvent(SQLModel, table=True):
    """
    Immutable event log — append only, never updated.
    Used for audit trail and AI bottleneck detection (Phase 2).
    actor_id is stored as UUID only (never email/name) for privacy.
    """

    __tablename__ = "workflow_event"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    workflow_id: uuid.UUID = Field(foreign_key="workflow.id", index=True)
    event_type: EventType = Field(
        sa_column=Column(SAEnum(EventType, name="eventtype"))
    )
    actor_id: uuid.UUID = Field(index=True)  # User ID only — no name stored
    entity_id: uuid.UUID | None = Field(default=None)  # e.g., task_id
    payload_json: str | None = Field(
        default=None, sa_column=Column(Text)
    )  # Structured metadata (no free text)
    occurred_at: datetime = Field(
        default_factory=utc_now,
        sa_column=Column(DateTime(timezone=True)),
    )
    workflow: Workflow = Relationship(back_populates="events")


# ── Team Velocity Snapshot ────────────────────────────────────────

class TeamVelocitySnapshot(SQLModel, table=True):
    """
    Pre-aggregated weekly velocity metrics per team.
    NO individual user data — only team-level aggregates.
    Min cohort enforcement done at compute time in analytics service.
    """

    __tablename__ = "team_velocity_snapshot"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    team_id: str = Field(max_length=100, index=True)
    department: str | None = Field(default=None, max_length=100)
    week_start: datetime = Field(
        sa_column=Column(DateTime(timezone=True))
    )
    tasks_completed: int = Field(default=0)
    tasks_created: int = Field(default=0)
    avg_cycle_time_hours: float | None = Field(default=None)
    blocked_task_count: int = Field(default=0)
    cohort_size: int = Field(default=0)  # Number of team members in this period
    computed_at: datetime = Field(
        default_factory=utc_now,
        sa_column=Column(DateTime(timezone=True)),
    )
