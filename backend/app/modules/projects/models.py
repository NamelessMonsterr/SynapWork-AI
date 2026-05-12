"""
app/modules/projects/models.py
──────────────────────────────
Client projects that employees are evaluated for and allocated to.
Separate from Workflows (internal team processes).
Projects = client deliverables with skill requirements.
"""

import uuid
from datetime import datetime, timezone
from enum import Enum

from sqlalchemy import Column, DateTime, Text
from sqlalchemy import Column, Enum as SAEnum
from sqlmodel import Field, SQLModel


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class ProjectStatus(str, Enum):
    ACTIVE    = "active"
    COMPLETED = "completed"
    ON_HOLD   = "on_hold"
    DRAFT     = "draft"


class Project(SQLModel, table=True):
    __tablename__ = "project"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str = Field(max_length=255, index=True)
    description: str | None = Field(default=None, sa_column=Column(Text))
    team: str | None = Field(default=None, max_length=100)
    department: str | None = Field(default=None, max_length=100)

    # Comma-separated or JSON array of required skills
    required_skills_json: str = Field(default="[]", sa_column=Column(Text))

    status: ProjectStatus = Field(
        default=ProjectStatus.ACTIVE,
        sa_column=Column(SAEnum(ProjectStatus, name="projectstatus")),
    )
    start_date: datetime | None = Field(default=None, sa_column=Column(DateTime(timezone=True)))
    end_date: datetime | None = Field(default=None, sa_column=Column(DateTime(timezone=True)))
    created_at: datetime = Field(
        default_factory=utc_now,
        sa_column=Column(DateTime(timezone=True)),
    )


class ProjectRecommendation(SQLModel, table=True):
    """Rule-based project fit recommendation per employee."""
    __tablename__ = "project_recommendation"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    employee_id: uuid.UUID = Field(foreign_key="user.id", index=True)
    project_id: uuid.UUID = Field(foreign_key="project.id", index=True)

    fit_score: float = Field(default=0.0)           # 0.0 – 1.0
    strengths_json: str = Field(default="[]", sa_column=Column(Text))
    gaps_json: str = Field(default="[]", sa_column=Column(Text))
    ai_rationale: str | None = Field(default=None, sa_column=Column(Text))

    generated_at: datetime = Field(
        default_factory=utc_now,
        sa_column=Column(DateTime(timezone=True)),
    )
