"""
app/api/v1/analytics.py
On-the-fly analytics — no background worker needed.
Computes directly from workflow and evaluation tables.
"""

import uuid
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, status
from fastapi.responses import JSONResponse
from sqlmodel import func, select

from app.api.deps import ManagerDep, SessionDep
from app.core.config import settings

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary")
def get_analytics_summary(session: SessionDep, _: ManagerDep) -> dict:
    """Org-level dashboard summary computed live from DB."""
    from app.modules.workflows.models import Task, TaskStatus, Workflow
    from app.modules.evaluations.models import Evaluation, EvalStatus
    from app.modules.users.models import User

    total_tasks = session.exec(select(func.count()).select_from(Task)).one() or 0
    done_tasks = session.exec(select(func.count()).select_from(Task).where(Task.status == TaskStatus.DONE)).one() or 0
    blocked_tasks = session.exec(select(func.count()).select_from(Task).where(Task.status == TaskStatus.BLOCKED)).one() or 0
    active_workflows = session.exec(select(func.count()).select_from(Workflow)).one() or 0

    submitted_evals = session.exec(select(Evaluation).where(Evaluation.status == EvalStatus.SUBMITTED)).all()
    avg_score = (sum(e.overall_score for e in submitted_evals if e.overall_score) / len(submitted_evals)) if submitted_evals else 0.0
    bias_high = sum(1 for e in submitted_evals if e.bias_risk_level == "high")
    total_users = session.exec(select(func.count()).select_from(User)).one() or 0

    # Privacy enforcement
    min_cohort = settings.ANALYTICS_MIN_COHORT_SIZE
    suppressed = total_users < min_cohort

    return {
        "total_tasks": total_tasks,
        "done_tasks": done_tasks,
        "blocked_tasks": blocked_tasks,
        "active_workflows": active_workflows,
        "completion_rate": round(done_tasks / total_tasks, 3) if total_tasks else 0,
        "blocked_rate": round(blocked_tasks / total_tasks, 3) if total_tasks else 0,
        "avg_eval_score": round(avg_score, 3),
        "eval_count": len(submitted_evals),
        "bias_high_count": bias_high,
        "total_users": total_users,
        "privacy": {
            "cohort_size": total_users,
            "min_cohort_required": min_cohort,
            "is_suppressed": suppressed,
        },
    }


@router.get("/individual/{user_id}")
def get_individual_analytics(user_id: uuid.UUID, session: SessionDep, _: ManagerDep) -> JSONResponse:
    """Reject individual analytics when cohort privacy rules would be violated."""
    from app.modules.users.models import User

    _ = user_id
    total_users = session.exec(select(func.count()).select_from(User)).one() or 0
    min_cohort = settings.ANALYTICS_MIN_COHORT_SIZE

    if total_users < min_cohort:
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content={
                "detail": f"Cohort size ({total_users}) below minimum threshold ({min_cohort}). Request suppressed.",
                "privacy_policy": "ANALYTICS_MIN_COHORT_ENFORCED",
            },
        )

    return JSONResponse(
        status_code=status.HTTP_403_FORBIDDEN,
        content={
            "detail": "Individual-level analytics are not exposed by this dashboard surface.",
            "privacy_policy": "INDIVIDUAL_ANALYTICS_BLOCKED",
        },
    )


@router.get("/velocity-trend")
def get_velocity_trend(_: ManagerDep) -> list[dict]:
    """
    Returns 30-day velocity trend.
    For demo: uses seeded realistic data with slight randomness.
    Phase 2: replace with real task completion timestamps.
    """
    import random
    random.seed(42)  # deterministic for demo consistency
    base = datetime.now(timezone.utc)
    trend = []
    velocity = 8
    for i in range(29, -1, -1):
        velocity = max(2, min(20, velocity + random.randint(-2, 3)))
        trend.append({
            "date": (base - timedelta(days=i)).strftime("%b %d"),
            "velocity": velocity,
            "completed": random.randint(max(0, velocity - 2), velocity + 1),
        })
    return trend


@router.get("/eval-distribution")
def get_eval_distribution(session: SessionDep, _: ManagerDep) -> list[dict]:
    """Score distribution buckets for the analytics bar chart."""
    from app.modules.evaluations.models import Evaluation, EvalStatus
    evals = session.exec(select(Evaluation).where(Evaluation.status == EvalStatus.SUBMITTED)).all()
    buckets = {"0–50%": 0, "50–65%": 0, "65–80%": 0, "80–90%": 0, "90–100%": 0}
    for e in evals:
        s = (e.overall_score or 0) * 100
        if s < 50:
            buckets["0–50%"] += 1
        elif s < 65:
            buckets["50–65%"] += 1
        elif s < 80:
            buckets["65–80%"] += 1
        elif s < 90:
            buckets["80–90%"] += 1
        else:
            buckets["90–100%"] += 1
    return [{"range": k, "count": v} for k, v in buckets.items()]
