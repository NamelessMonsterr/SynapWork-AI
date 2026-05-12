"""app/modules/evaluations/schemas.py"""

import uuid
from datetime import datetime
from sqlmodel import SQLModel
from app.modules.evaluations.models import EvalCycleStatus, EvalStatus


class EvalCycleCreate(SQLModel):
    title: str
    description: str | None = None
    department: str | None = None
    starts_at: datetime
    ends_at: datetime


class EvalCyclePublic(SQLModel):
    id: uuid.UUID
    title: str
    description: str | None
    created_by: uuid.UUID
    department: str | None
    status: EvalCycleStatus
    starts_at: datetime
    ends_at: datetime
    created_at: datetime
    evaluation_count: int = 0


class EvalCriterionCreate(SQLModel):
    name: str
    description: str | None = None
    category: str
    weight: float = 1.0


class EvalCriterionPublic(SQLModel):
    id: uuid.UUID
    name: str
    description: str | None
    category: str
    weight: float
    is_active: bool


class CriterionScoreInput(SQLModel):
    criterion_id: uuid.UUID
    score: float
    evidence_note: str | None = None


class CriterionScorePublic(SQLModel):
    criterion_id: uuid.UUID
    criterion_name: str
    score: float
    weight: float
    weighted_score: float
    contribution_pct: float
    evidence_note: str | None


class EvaluationCreate(SQLModel):
    cycle_id: uuid.UUID
    evaluatee_id: uuid.UUID


class EvaluationSubmit(SQLModel):
    criterion_scores: list[CriterionScoreInput]


class EvaluationPublic(SQLModel):
    id: uuid.UUID
    cycle_id: uuid.UUID
    evaluatee_id: uuid.UUID
    evaluator_id: uuid.UUID
    status: EvalStatus
    overall_score: float | None
    ai_explanation: str | None
    bias_risk_level: str | None
    submitted_at: datetime | None
    created_at: datetime


class EvaluationDetail(SQLModel):
    evaluation: EvaluationPublic
    criterion_scores: list[CriterionScorePublic]
    evaluatee_name: str | None = None


class EvaluationsPublic(SQLModel):
    data: list[EvaluationPublic]
    count: int
