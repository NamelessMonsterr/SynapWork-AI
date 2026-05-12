"""app/api/v1/evaluations.py — with SHAP detail endpoint."""

import uuid
from fastapi import APIRouter, HTTPException, status

from app.api.deps import CurrentUser, ManagerDep, SessionDep, SuperuserDep
from app.modules.evaluations import crud as eval_crud
from app.modules.evaluations.schemas import (
    EvalCriterionCreate, EvalCriterionPublic, EvalCycleCreate, EvalCyclePublic,
    EvaluationCreate, EvaluationDetail, EvaluationPublic, EvaluationSubmit,
    EvaluationsPublic, CriterionScorePublic,
)

router = APIRouter(prefix="/evaluations", tags=["evaluations"])


@router.post("/cycles", response_model=EvalCyclePublic, status_code=201)
def create_cycle(session: SessionDep, current_user: ManagerDep, cycle_in: EvalCycleCreate):
    cycle = eval_crud.create_cycle(session=session, cycle_in=cycle_in, created_by=current_user.id)
    return EvalCyclePublic(**cycle.model_dump(), evaluation_count=len(cycle.evaluations or []))


@router.get("/cycles", response_model=list[EvalCyclePublic])
def list_cycles(session: SessionDep, _: ManagerDep, skip: int = 0, limit: int = 50):
    cycles, _ = eval_crud.list_cycles(session=session, skip=skip, limit=limit)
    return [EvalCyclePublic(**c.model_dump(), evaluation_count=len(c.evaluations or [])) for c in cycles]


@router.post("/criteria", response_model=EvalCriterionPublic, status_code=201)
def create_criterion(session: SessionDep, _: SuperuserDep, criterion_in: EvalCriterionCreate):
    return EvalCriterionPublic.model_validate(eval_crud.create_criterion(session=session, criterion_in=criterion_in))


@router.get("/criteria", response_model=list[EvalCriterionPublic])
def list_criteria(session: SessionDep, _: CurrentUser, active_only: bool = True):
    return [EvalCriterionPublic.model_validate(c) for c in eval_crud.list_criteria(session=session, active_only=active_only)]


@router.post("/", response_model=EvaluationPublic, status_code=201)
def create_evaluation(session: SessionDep, current_user: ManagerDep, eval_in: EvaluationCreate):
    cycle = eval_crud.get_cycle(session=session, cycle_id=eval_in.cycle_id)
    if not cycle:
        raise HTTPException(status_code=404, detail="Cycle not found.")
    ev = eval_crud.create_evaluation(
        session=session, cycle_id=eval_in.cycle_id,
        evaluatee_id=eval_in.evaluatee_id, evaluator_id=current_user.id,
    )
    return EvaluationPublic.model_validate(ev)


@router.post("/{eval_id}/submit", response_model=EvaluationPublic)
def submit_evaluation(eval_id: uuid.UUID, session: SessionDep, current_user: CurrentUser, body: EvaluationSubmit):
    ev = eval_crud.get_evaluation(session=session, eval_id=eval_id)
    if not ev:
        raise HTTPException(status_code=404, detail="Evaluation not found.")
    if ev.evaluator_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Only the evaluator can submit.")
    submitted = eval_crud.submit_evaluation(session=session, db_eval=ev, criterion_scores=body.criterion_scores)
    return EvaluationPublic.model_validate(submitted)


@router.get("/{eval_id}/detail", response_model=EvaluationDetail)
def get_evaluation_detail(eval_id: uuid.UUID, session: SessionDep, _: ManagerDep):
    """Returns evaluation + SHAP-style criterion breakdown for the explainability chart."""
    ev = eval_crud.get_evaluation(session=session, eval_id=eval_id)
    if not ev:
        raise HTTPException(status_code=404, detail="Evaluation not found.")

    from app.modules.users import crud as users_crud
    evaluatee = users_crud.get_user(session=session, user_id=ev.evaluatee_id)

    raw_scores = eval_crud.get_criterion_scores(session=session, eval_id=eval_id)
    shap_data = eval_crud.compute_shap_contributions(raw_scores, session)

    criterion_scores = [
        CriterionScorePublic(
            criterion_id=cs.criterion_id,
            criterion_name=s["name"],
            score=cs.score,
            weight=s["weight"],
            weighted_score=s["weighted_score"],
            contribution_pct=s["contribution_pct"],
            evidence_note=cs.evidence_note,
        )
        for cs, s in zip(raw_scores, shap_data)
    ]
    return EvaluationDetail(
        evaluation=EvaluationPublic.model_validate(ev),
        criterion_scores=criterion_scores,
        evaluatee_name=evaluatee.full_name if evaluatee else None,
    )


@router.get("/my", response_model=EvaluationsPublic)
def get_my_evaluations(session: SessionDep, current_user: CurrentUser):
    evals = eval_crud.list_evaluations_for_user(session=session, user_id=current_user.id)
    return EvaluationsPublic(data=[EvaluationPublic.model_validate(e) for e in evals], count=len(evals))


@router.get("/cycles/{cycle_id}/evaluations", response_model=EvaluationsPublic)
def get_cycle_evaluations(cycle_id: uuid.UUID, session: SessionDep, _: ManagerDep):
    evals = eval_crud.list_evaluations_for_cycle(session=session, cycle_id=cycle_id)
    return EvaluationsPublic(data=[EvaluationPublic.model_validate(e) for e in evals], count=len(evals))
