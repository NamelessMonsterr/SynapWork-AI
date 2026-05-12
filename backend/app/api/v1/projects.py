"""
app/api/v1/projects.py
────────────────────────
Projects listing and AI-powered project-fit recommendation routes.

Endpoints:
  GET  /projects/              — list all active projects
  GET  /projects/{project_id}  — single project detail
  POST /projects/              — create project (admin only)
  GET  /projects/recommend/{employee_id} — compute + return fit scores
"""

import json
import uuid

from fastapi import APIRouter, HTTPException, status

from app.api.deps import CurrentUser, ManagerDep, SessionDep
from app.modules.evaluations.models import EvalCriterionScore, Evaluation
from app.modules.onboarding.models import OnboardingSession, SkillAssessment
from app.modules.projects import crud as proj_crud
from app.modules.projects.models import ProjectStatus
from app.modules.projects.schemas import (
    EmployeeRecommendationsPublic,
    ProjectCreate,
    ProjectPublic,
    ProjectsPublic,
    RecommendationPublic,
)
from app.modules.users import crud as users_crud
from app.services.recommendation.engine import (
    compute_fit_score,
    generate_recommendation_rationale,
)
from sqlmodel import Session, select

router = APIRouter(prefix="/projects", tags=["projects"])


def _project_to_public(project) -> ProjectPublic:
    return ProjectPublic(
        id=project.id,
        name=project.name,
        description=project.description,
        team=project.team,
        department=project.department,
        required_skills=proj_crud.parse_skills(project),
        status=project.status,
        created_at=project.created_at,
    )


# ── List / Get ────────────────────────────────────────────────────

@router.get("/", response_model=ProjectsPublic)
def list_projects(
    session: SessionDep,
    current_user: CurrentUser,
    skip: int = 0,
    limit: int = 50,
) -> ProjectsPublic:
    projects, count = proj_crud.get_all_projects(
        session=session, status=ProjectStatus.ACTIVE, skip=skip, limit=limit
    )
    return ProjectsPublic(
        data=[_project_to_public(p) for p in projects],
        count=count,
    )


@router.get("/{project_id}", response_model=ProjectPublic)
def get_project(
    project_id: uuid.UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> ProjectPublic:
    project = proj_crud.get_project(session=session, project_id=project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")
    return _project_to_public(project)


# ── Create (manager / admin) ──────────────────────────────────────

@router.post("/", response_model=ProjectPublic, status_code=status.HTTP_201_CREATED)
def create_project(
    session: SessionDep,
    _manager: ManagerDep,
    project_in: ProjectCreate,
) -> ProjectPublic:
    project = proj_crud.create_project(
        session=session,
        name=project_in.name,
        required_skills=project_in.required_skills,
        description=project_in.description,
        team=project_in.team,
        department=project_in.department,
    )
    return _project_to_public(project)


# ── Recommendation Engine ─────────────────────────────────────────

@router.get("/recommend/{employee_id}", response_model=EmployeeRecommendationsPublic)
def recommend_projects(
    employee_id: uuid.UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> EmployeeRecommendationsPublic:
    """
    Compute project-fit scores for an employee across all active projects.
    Uses:
      - Employee's onboarding skill assessments
      - Latest evaluation criterion scores
      - Rule-based 60/40 weighted scoring (skills + eval performance)
    """
    # Access control: employees see own, managers see all
    if current_user.role.value == "employee" and current_user.id != employee_id:
        raise HTTPException(status_code=403, detail="Access denied.")

    employee = users_crud.get_user(session=session, user_id=employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found.")

    # ── Gather employee skills from onboarding ────────────────────
    skill_rows = list(
        session.exec(
            select(SkillAssessment)
            .join(
                OnboardingSession,
                SkillAssessment.session_id == OnboardingSession.id,
            )
            .where(OnboardingSession.user_id == employee_id)
        ).all()
    )
    employee_skills: list[str] = []
    for row in skill_rows:
        try:
            tags = json.loads(row.identified_skills_json or "[]")
            employee_skills.extend(tags)
        except Exception:
            pass

    # ── Gather eval criterion scores ──────────────────────────────
    eval_scores: dict[str, float] = {}
    latest_eval = session.exec(
        select(Evaluation)
        .where(Evaluation.evaluatee_id == employee_id)
        .order_by(Evaluation.submitted_at.desc())  # type: ignore[arg-type]
    ).first()

    if latest_eval:
        criterion_scores = list(
            session.exec(
                select(EvalCriterionScore)
                .where(EvalCriterionScore.evaluation_id == latest_eval.id)
            ).all()
        )
        from app.modules.evaluations.models import EvalCriterion
        for cs in criterion_scores:
            criterion = session.get(EvalCriterion, cs.criterion_id)
            if criterion:
                eval_scores[criterion.name] = cs.score

    # ── Score all active projects ─────────────────────────────────
    projects, _ = proj_crud.get_all_projects(session=session, status=ProjectStatus.ACTIVE, limit=100)

    recommendations: list[RecommendationPublic] = []
    emp_name = employee.full_name or employee.email

    for project in projects:
        proj_skills = proj_crud.parse_skills(project)
        result = compute_fit_score(
            project_skills=proj_skills,
            employee_skills=employee_skills,
            eval_scores=eval_scores,
        )

        rationale = generate_recommendation_rationale(
            employee_name=emp_name,
            project_name=project.name,
            fit_score=result["fit_score"],
            strengths=result["strengths"],
            gaps=result["gaps"],
        )

        # Upsert recommendation to DB
        rec = proj_crud.upsert_recommendation(
            session=session,
            employee_id=employee_id,
            project_id=project.id,
            fit_score=result["fit_score"],
            strengths=result["strengths"],
            gaps=result["gaps"],
            ai_rationale=rationale,
        )

        recommendations.append(
            RecommendationPublic(
                id=rec.id,
                employee_id=employee_id,
                project_id=project.id,
                project_name=project.name,
                fit_score=rec.fit_score,
                fit_percent=int(rec.fit_score * 100),
                strengths=result["strengths"],
                gaps=result["gaps"],
                ai_rationale=rationale,
                generated_at=rec.generated_at,
            )
        )

    # Sort by fit score descending
    recommendations.sort(key=lambda r: r.fit_score, reverse=True)
    return EmployeeRecommendationsPublic(
        employee_id=employee_id,
        recommendations=recommendations,
    )
