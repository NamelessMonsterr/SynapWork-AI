"""
app/modules/onboarding/schemas.py
Pydantic schemas for onboarding API I/O.
"""

import uuid
from datetime import datetime

from sqlmodel import SQLModel

from app.modules.onboarding.models import SessionStatus, StepType


# ── Session ───────────────────────────────────────────────────────

class OnboardingSessionCreate(SQLModel):
    """Trigger starting a new onboarding session (body may be empty)."""
    pass


class OnboardingSessionPublic(SQLModel):
    id: uuid.UUID
    user_id: uuid.UUID
    status: SessionStatus
    created_at: datetime
    completed_at: datetime | None
    total_steps: int = 0
    completed_steps: int = 0


# ── Step ──────────────────────────────────────────────────────────

class OnboardingStepPublic(SQLModel):
    id: uuid.UUID
    session_id: uuid.UUID
    step_type: StepType
    step_order: int
    is_completed: bool
    completed_at: datetime | None


class OnboardingStepComplete(SQLModel):
    """Payload to mark a step complete and store AI output."""
    ai_output_json: str | None = None


# ── Skill Assessment ──────────────────────────────────────────────

class SkillAssessmentPublic(SQLModel):
    id: uuid.UUID
    session_id: uuid.UUID
    identified_skills_json: str
    learning_paths_json: str
    readiness_score: float
    created_at: datetime


# ── Aggregated session detail ─────────────────────────────────────

class OnboardingSessionDetail(SQLModel):
    session: OnboardingSessionPublic
    steps: list[OnboardingStepPublic]
    assessment: SkillAssessmentPublic | None


class OnboardingAssessmentCreate(SQLModel):
    role: str
    skills: list[str]
    experience_level: str


class OnboardingProjectContext(SQLModel):
    project_id: uuid.UUID | None = None
    project_name: str
    fit_percent: int
    team: str | None = None
    department: str | None = None
    required_skills: list[str] = []
    strengths: list[str] = []
    gaps: list[str] = []
    rationale: str


class OnboardingProjectTask(SQLModel):
    title: str
    description: str
    expected_hours: float
    due_day: int
    priority: str
    merit_signal: str


class OnboardingPlanPublic(SQLModel):
    session: OnboardingSessionPublic
    assessment: SkillAssessmentPublic
    roadmap_items: list[str]
    project_context: OnboardingProjectContext | None = None
    project_tasks: list[OnboardingProjectTask] = []
