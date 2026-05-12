"""
app/modules/projects/crud.py
──────────────────────────────
CRUD for Projects and ProjectRecommendations.
Recommendation logic lives in services/recommendation/engine.py.
"""

import json
import uuid

from sqlmodel import Session, select

from app.modules.projects.models import Project, ProjectRecommendation, ProjectStatus


# ── Projects ──────────────────────────────────────────────────────

def create_project(
    session: Session,
    name: str,
    required_skills: list[str],
    description: str | None = None,
    team: str | None = None,
    department: str | None = None,
) -> Project:
    project = Project(
        name=name,
        description=description,
        team=team,
        department=department,
        required_skills_json=json.dumps(required_skills),
        status=ProjectStatus.ACTIVE,
    )
    session.add(project)
    session.commit()
    session.refresh(project)
    return project


def get_project(session: Session, project_id: uuid.UUID) -> Project | None:
    return session.get(Project, project_id)


def get_all_projects(
    session: Session,
    status: ProjectStatus | None = None,
    skip: int = 0,
    limit: int = 50,
) -> tuple[list[Project], int]:
    q = select(Project)
    if status:
        q = q.where(Project.status == status)
    q = q.order_by(Project.created_at.desc())  # type: ignore[arg-type]
    all_projects = list(session.exec(q).all())
    return all_projects[skip : skip + limit], len(all_projects)


def parse_skills(project: Project) -> list[str]:
    """Helper: parse JSON skill list from the project model."""
    try:
        return json.loads(project.required_skills_json or "[]")
    except Exception:
        return []


# ── Recommendations ───────────────────────────────────────────────

def upsert_recommendation(
    session: Session,
    employee_id: uuid.UUID,
    project_id: uuid.UUID,
    fit_score: float,
    strengths: list[str],
    gaps: list[str],
    ai_rationale: str | None = None,
) -> ProjectRecommendation:
    # Check if recommendation already exists
    existing = session.exec(
        select(ProjectRecommendation)
        .where(ProjectRecommendation.employee_id == employee_id)
        .where(ProjectRecommendation.project_id == project_id)
    ).first()

    if existing:
        existing.fit_score = fit_score
        existing.strengths_json = json.dumps(strengths)
        existing.gaps_json = json.dumps(gaps)
        existing.ai_rationale = ai_rationale
        session.add(existing)
        session.commit()
        session.refresh(existing)
        return existing

    rec = ProjectRecommendation(
        employee_id=employee_id,
        project_id=project_id,
        fit_score=fit_score,
        strengths_json=json.dumps(strengths),
        gaps_json=json.dumps(gaps),
        ai_rationale=ai_rationale,
    )
    session.add(rec)
    session.commit()
    session.refresh(rec)
    return rec


def get_recommendations_for_employee(
    session: Session, employee_id: uuid.UUID
) -> list[tuple[ProjectRecommendation, Project]]:
    """Returns list of (recommendation, project) sorted by fit_score desc."""
    recs = list(
        session.exec(
            select(ProjectRecommendation)
            .where(ProjectRecommendation.employee_id == employee_id)
            .order_by(ProjectRecommendation.fit_score.desc())  # type: ignore[arg-type]
        ).all()
    )
    result = []
    for rec in recs:
        project = session.get(Project, rec.project_id)
        if project:
            result.append((rec, project))
    return result
