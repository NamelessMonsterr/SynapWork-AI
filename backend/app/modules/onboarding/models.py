"""
app/modules/onboarding/models.py
──────────────────────────────────
Database tables for the AI Onboarding System (Module 1).

Flow:
  OnboardingSession → multiple OnboardingStep → one SkillAssessment per session

Design:
- A session tracks one employee's end-to-end onboarding journey
- Steps are individual conversation turns or milestone checkpoints
- SkillAssessment stores structured AI outputs (no raw conversation stored — privacy)
"""

import uuid
from datetime import datetime, timezone
from enum import Enum

from sqlmodel import Field, Relationship, SQLModel
from sqlalchemy import Column, DateTime, Text
from sqlalchemy import Column, Enum as SAEnum


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class SessionStatus(str, Enum):
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    PAUSED = "paused"
    ABANDONED = "abandoned"


class StepType(str, Enum):
    INTRO = "intro"                    # Welcome + context gathering
    ROLE_CLARIFICATION = "role_clarification"
    SKILL_PROBE = "skill_probe"        # AI asks about experience
    TOOL_FAMILIARITY = "tool_familiarity"
    CULTURE_FIT = "culture_fit"
    SUMMARY = "summary"                # AI generates final summary


# ── Onboarding Session ────────────────────────────────────────────

class OnboardingSession(SQLModel, table=True):
    """
    One onboarding journey per user.
    A user may have at most one active session at a time.
    """

    __tablename__ = "onboarding_session"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="user.id", index=True)
    status: SessionStatus = Field(
        default=SessionStatus.IN_PROGRESS,
        sa_column=Column(SAEnum(SessionStatus, name="sessionstatus")),
    )
    created_at: datetime = Field(
        default_factory=utc_now,
        sa_column=Column(DateTime(timezone=True)),
    )
    completed_at: datetime | None = Field(
        default=None,
        sa_column=Column(DateTime(timezone=True)),
    )
    # Relationships
    steps: list["OnboardingStep"] = Relationship(back_populates="session")
    assessment: "SkillAssessment" = Relationship(back_populates="session")


# ── Onboarding Step ───────────────────────────────────────────────

class OnboardingStep(SQLModel, table=True):
    """
    A single checkpoint or conversation turn in the onboarding flow.
    NOTE: Full conversation text is NOT stored — only structured outputs.
    This is a deliberate privacy decision. The AI processes and discards raw text.
    """

    __tablename__ = "onboarding_step"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    session_id: uuid.UUID = Field(
        foreign_key="onboarding_session.id", index=True
    )
    step_type: StepType = Field(
        sa_column=Column(SAEnum(StepType, name="steptype"))
    )
    step_order: int = Field(default=0)
    is_completed: bool = Field(default=False)
    # AI-generated structured output for this step (JSON string)
    # e.g., {"identified_skills": ["Python", "SQL"], "confidence": 0.82}
    ai_output_json: str | None = Field(
        default=None,
        sa_column=Column(Text),
    )
    completed_at: datetime | None = Field(
        default=None,
        sa_column=Column(DateTime(timezone=True)),
    )
    # Relationship
    session: OnboardingSession = Relationship(back_populates="steps")


# ── Skill Assessment ──────────────────────────────────────────────

class SkillAssessment(SQLModel, table=True):
    """
    Final AI-generated skill profile produced at end of onboarding.
    Stored as structured JSON fields, not free text.
    """

    __tablename__ = "skill_assessment"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    session_id: uuid.UUID = Field(
        foreign_key="onboarding_session.id", unique=True, index=True
    )
    # Identified skills as JSON array string: ["Python", "FastAPI", "PostgreSQL"]
    identified_skills_json: str = Field(
        default="[]",
        sa_column=Column(Text),
    )
    # Suggested learning paths as JSON: [{"skill": "Docker", "priority": "high"}]
    learning_paths_json: str = Field(
        default="[]",
        sa_column=Column(Text),
    )
    # Overall readiness score 0.0 → 1.0
    readiness_score: float = Field(default=0.0, ge=0.0, le=1.0)
    created_at: datetime = Field(
        default_factory=utc_now,
        sa_column=Column(DateTime(timezone=True)),
    )
    # Relationship
    session: OnboardingSession = Relationship(back_populates="assessment")
