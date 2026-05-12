"""
app/modules/evaluations/models.py
Removed ShapFeatureScore table — SHAP values computed on-the-fly from criterion scores.
"""

import uuid
from datetime import datetime, timezone
from enum import Enum

from sqlalchemy import Column, DateTime, Enum as SAEnum, Text
from sqlmodel import Field, Relationship, SQLModel


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class EvalCycleStatus(str, Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    COMPLETED = "completed"


class EvalStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    SUBMITTED = "submitted"
    REVIEWED = "reviewed"


class EvalCycle(SQLModel, table=True):
    __tablename__ = "eval_cycle"
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    title: str = Field(max_length=255)
    description: str | None = Field(default=None, sa_column=Column(Text))
    created_by: uuid.UUID = Field(foreign_key="user.id")
    department: str | None = Field(default=None, max_length=100)
    status: EvalCycleStatus = Field(
        default=EvalCycleStatus.DRAFT,
        sa_column=Column(SAEnum(EvalCycleStatus, name="evalcyclestatus")),
    )
    starts_at: datetime = Field(sa_column=Column(DateTime(timezone=True)))
    ends_at: datetime = Field(sa_column=Column(DateTime(timezone=True)))
    created_at: datetime = Field(default_factory=utc_now, sa_column=Column(DateTime(timezone=True)))
    evaluations: list["Evaluation"] = Relationship(back_populates="cycle")


class EvalCriterion(SQLModel, table=True):
    __tablename__ = "eval_criterion"
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str = Field(max_length=255, unique=True)
    description: str | None = Field(default=None, sa_column=Column(Text))
    category: str = Field(max_length=100)
    weight: float = Field(default=1.0, ge=0.0)
    is_active: bool = Field(default=True)
    scores: list["EvalCriterionScore"] = Relationship(back_populates="criterion")


class Evaluation(SQLModel, table=True):
    __tablename__ = "evaluation"
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    cycle_id: uuid.UUID = Field(foreign_key="eval_cycle.id", index=True)
    evaluatee_id: uuid.UUID = Field(foreign_key="user.id", index=True)
    evaluator_id: uuid.UUID = Field(foreign_key="user.id", index=True)
    status: EvalStatus = Field(
        default=EvalStatus.PENDING,
        sa_column=Column(SAEnum(EvalStatus, name="evalstatus")),
    )
    overall_score: float | None = Field(default=None, ge=0.0, le=1.0)
    ai_explanation: str | None = Field(default=None, sa_column=Column(Text))
    bias_risk_level: str | None = Field(default=None, max_length=20)  # "low" | "medium" | "high"
    submitted_at: datetime | None = Field(default=None, sa_column=Column(DateTime(timezone=True)))
    created_at: datetime = Field(default_factory=utc_now, sa_column=Column(DateTime(timezone=True)))
    cycle: EvalCycle = Relationship(back_populates="evaluations")
    criterion_scores: list["EvalCriterionScore"] = Relationship(back_populates="evaluation")


class EvalCriterionScore(SQLModel, table=True):
    __tablename__ = "eval_criterion_score"
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    evaluation_id: uuid.UUID = Field(foreign_key="evaluation.id", index=True)
    criterion_id: uuid.UUID = Field(foreign_key="eval_criterion.id", index=True)
    score: float = Field(ge=0.0, le=1.0)
    evidence_note: str | None = Field(default=None, max_length=500)
    evaluation: Evaluation = Relationship(back_populates="criterion_scores")
    criterion: EvalCriterion = Relationship(back_populates="scores")
