"""app/modules/evaluations/crud.py — with bias risk + SHAP computation."""

import uuid
from sqlmodel import Session, select

from app.modules.evaluations.models import (
    EvalCriterion, EvalCriterionScore, EvalCycle, EvalStatus, Evaluation, utc_now,
)
from app.modules.evaluations.schemas import CriterionScoreInput, EvalCriterionCreate, EvalCycleCreate


def create_cycle(*, session: Session, cycle_in: EvalCycleCreate, created_by: uuid.UUID) -> EvalCycle:
    cycle = EvalCycle.model_validate(cycle_in, update={"created_by": created_by})
    session.add(cycle)
    session.commit()
    session.refresh(cycle)
    return cycle


def get_cycle(*, session: Session, cycle_id: uuid.UUID) -> EvalCycle | None:
    return session.get(EvalCycle, cycle_id)


def list_cycles(*, session: Session, skip: int = 0, limit: int = 50) -> tuple[list[EvalCycle], int]:
    rows = session.exec(select(EvalCycle)).all()
    return list(session.exec(select(EvalCycle).offset(skip).limit(limit)).all()), len(rows)


def create_criterion(*, session: Session, criterion_in: EvalCriterionCreate) -> EvalCriterion:
    criterion = EvalCriterion.model_validate(criterion_in)
    session.add(criterion)
    session.commit()
    session.refresh(criterion)
    return criterion


def list_criteria(*, session: Session, active_only: bool = True) -> list[EvalCriterion]:
    stmt = select(EvalCriterion)
    if active_only:
        stmt = stmt.where(EvalCriterion.is_active == True)  # noqa: E712
    return list(session.exec(stmt).all())


def create_evaluation(
    *, session: Session, cycle_id: uuid.UUID, evaluatee_id: uuid.UUID, evaluator_id: uuid.UUID
) -> Evaluation:
    evaluation = Evaluation(cycle_id=cycle_id, evaluatee_id=evaluatee_id, evaluator_id=evaluator_id)
    session.add(evaluation)
    session.commit()
    session.refresh(evaluation)
    return evaluation


def get_evaluation(*, session: Session, eval_id: uuid.UUID) -> Evaluation | None:
    return session.get(Evaluation, eval_id)


def get_criterion_scores(*, session: Session, eval_id: uuid.UUID) -> list[EvalCriterionScore]:
    return list(
        session.exec(select(EvalCriterionScore).where(EvalCriterionScore.evaluation_id == eval_id)).all()
    )


def compute_shap_contributions(
    criterion_scores: list[EvalCriterionScore],
    session: Session,
) -> list[dict]:
    """
    Compute SHAP-style contribution percentages from weighted criterion scores.
    Returns sorted list: [{"name", "score", "weight", "weighted_score", "contribution_pct"}]
    """
    items = []
    total_weighted = 0.0
    for cs in criterion_scores:
        criterion = session.get(EvalCriterion, cs.criterion_id)
        weight = criterion.weight if criterion else 1.0
        ws = cs.score * weight
        total_weighted += ws
        items.append({"name": criterion.name if criterion else "Unknown", "score": cs.score, "weight": weight, "weighted_score": ws})
    for item in items:
        item["contribution_pct"] = item["weighted_score"] / total_weighted if total_weighted > 0 else 0.0
    return sorted(items, key=lambda x: x["contribution_pct"], reverse=True)


def submit_evaluation(
    *, session: Session, db_eval: Evaluation, criterion_scores: list[CriterionScoreInput]
) -> Evaluation:
    """Score + bias risk + AI explanation in one operation."""
    import statistics
    # Remove existing scores if resubmitting
    for s in get_criterion_scores(session=session, eval_id=db_eval.id):
        session.delete(s)

    # Insert new scores
    score_values = []
    total_weighted = 0.0
    total_weight = 0.0
    for score_in in criterion_scores:
        criterion = session.get(EvalCriterion, score_in.criterion_id)
        weight = criterion.weight if criterion else 1.0
        cs = EvalCriterionScore(
            evaluation_id=db_eval.id,
            criterion_id=score_in.criterion_id,
            score=score_in.score,
            evidence_note=score_in.evidence_note,
        )
        session.add(cs)
        score_values.append(score_in.score)
        total_weighted += score_in.score * weight
        total_weight += weight

    session.flush()  # needed so criterion_scores are readable for SHAP

    # Overall score
    db_eval.overall_score = total_weighted / total_weight if total_weight > 0 else 0.0

    # Bias risk from score variance
    std = statistics.stdev(score_values) if len(score_values) > 1 else 0.0
    db_eval.bias_risk_level = "high" if std > 0.25 else "medium" if std > 0.12 else "low"

    # AI explanation
    fresh_scores = get_criterion_scores(session=session, eval_id=db_eval.id)
    shap_data = compute_shap_contributions(fresh_scores, session)
    from app.services.ai.groq_client import generate_eval_explanation
    db_eval.ai_explanation = generate_eval_explanation(
        overall_score=db_eval.overall_score,
        bias_risk=db_eval.bias_risk_level,
        top_criteria=shap_data,
    )
    db_eval.status = EvalStatus.SUBMITTED
    db_eval.submitted_at = utc_now()
    session.add(db_eval)
    session.commit()
    session.refresh(db_eval)
    return db_eval


def list_evaluations_for_cycle(
    *, session: Session, cycle_id: uuid.UUID
) -> list[Evaluation]:
    return list(session.exec(select(Evaluation).where(Evaluation.cycle_id == cycle_id)).all())


def list_evaluations_for_user(
    *, session: Session, user_id: uuid.UUID
) -> list[Evaluation]:
    return list(
        session.exec(
            select(Evaluation).where(
                (Evaluation.evaluatee_id == user_id) | (Evaluation.evaluator_id == user_id)
            )
        ).all()
    )
