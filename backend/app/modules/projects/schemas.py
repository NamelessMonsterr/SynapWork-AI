"""
app/modules/projects/schemas.py
────────────────────────────────
Pydantic schemas for Project and Recommendation API I/O.
"""

import uuid
from datetime import datetime

from sqlmodel import SQLModel

from app.modules.projects.models import ProjectStatus


class ProjectCreate(SQLModel):
    name: str
    description: str | None = None
    team: str | None = None
    department: str | None = None
    required_skills: list[str] = []


class ProjectPublic(SQLModel):
    id: uuid.UUID
    name: str
    description: str | None
    team: str | None
    department: str | None
    required_skills: list[str]       # parsed from JSON
    status: ProjectStatus
    created_at: datetime


class ProjectsPublic(SQLModel):
    data: list[ProjectPublic]
    count: int


class RecommendationPublic(SQLModel):
    """
    Project fit recommendation for a single employee-project pair.
    fit_score: 0.0 (no match) → 1.0 (perfect match)
    """
    id: uuid.UUID
    employee_id: uuid.UUID
    project_id: uuid.UUID
    project_name: str           # joined from project
    fit_score: float
    fit_percent: int            # int(fit_score * 100)
    strengths: list[str]        # matched skills
    gaps: list[str]             # missing skills
    ai_rationale: str | None
    generated_at: datetime


class EmployeeRecommendationsPublic(SQLModel):
    """All recommendations for one employee, sorted by fit_score desc."""
    employee_id: uuid.UUID
    recommendations: list[RecommendationPublic]
