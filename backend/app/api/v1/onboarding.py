"""
app/api/v1/onboarding.py
─────────────────────────
Onboarding module API routes.
Phase 1: Session management + step tracking (no AI calls yet).
Phase 2: Will add AI stream endpoint for conversation.
"""

import json
import uuid

from fastapi import APIRouter, HTTPException, status

from app.api.deps import CurrentUser, ManagerDep, SessionDep
from app.modules.onboarding import crud as onboarding_crud
from app.modules.onboarding.schemas import (
    OnboardingAssessmentCreate,
    OnboardingPlanPublic,
    OnboardingProjectContext,
    OnboardingProjectTask,
    OnboardingSessionDetail,
    OnboardingSessionPublic,
    OnboardingStepComplete,
    OnboardingStepPublic,
)
from app.modules.projects import crud as projects_crud
from app.modules.projects.models import ProjectStatus
from app.services.recommendation.engine import compute_fit_score, generate_recommendation_rationale
from sqlmodel import select

router = APIRouter(prefix="/onboarding", tags=["onboarding"])


ROLE_ROADMAPS: dict[str, list[str]] = {
    "engineer": [
        "Complete SynapWork platform orientation (Day 1-2)",
        "Set up local dev environment and access requests (Day 3)",
        "Review service architecture and team standards with your onboarding buddy (Week 1)",
        "Ship one scoped starter fix with code review support (Week 2)",
        "Join sprint planning and team rituals independently (Week 3)",
        "Deliver your first production-ready feature slice (Month 1)",
    ],
    "product": [
        "Complete role orientation and stakeholder introductions (Day 1-2)",
        "Review roadmap, OKRs, and active discovery notes (Day 3)",
        "Shadow customer and internal onboarding sessions (Week 1)",
        "Draft your first scoped product brief with manager feedback (Week 2)",
        "Run one prioritization discussion with engineering and design (Week 3)",
        "Own one roadmap update and status readout (Month 1)",
    ],
    "designer": [
        "Review the design system and handoff conventions (Day 1-2)",
        "Audit the onboarding journey and capture UX gaps (Day 3)",
        "Join critique and research review sessions (Week 1)",
        "Ship one guided improvement to an existing flow (Week 2)",
        "Validate design updates with stakeholders and users (Week 3)",
        "Own one polished production handoff (Month 1)",
    ],
}


def _normalize_role(role: str) -> str:
    role_key = role.strip().lower()
    if role_key in ROLE_ROADMAPS:
        return role_key
    if "product" in role_key:
        return "product"
    if "design" in role_key:
        return "designer"
    return "engineer"


def _build_learning_paths(role: str, skills: list[str]) -> list[dict[str, str]]:
    normalized_skills = {skill.strip().lower() for skill in skills if skill.strip()}
    common_gaps = {
        "engineer": ["system design", "security review", "observability"],
        "product": ["delivery analytics", "technical architecture", "stakeholder communication"],
        "designer": ["accessibility", "design QA", "product metrics"],
    }
    suggestions = [gap for gap in common_gaps[role] if gap not in normalized_skills][:3]
    priorities = ["high", "medium", "medium"]
    return [
        {"skill": suggestion, "priority": priorities[min(index, len(priorities) - 1)]}
        for index, suggestion in enumerate(suggestions)
    ]


def _build_readiness_score(skills: list[str], experience_level: str) -> float:
    exp_bonus = {"junior": 0.05, "mid": 0.12, "senior": 0.18}.get(
        experience_level.strip().lower(),
        0.1,
    )
    skill_bonus = min(len({skill.strip().lower() for skill in skills if skill.strip()}) * 0.05, 0.3)
    return round(min(0.45 + exp_bonus + skill_bonus, 0.95), 2)


def _build_project_tasks(
    *,
    role: str,
    project_name: str,
    strengths: list[str],
    gaps: list[str],
) -> list[OnboardingProjectTask]:
    primary_strength = strengths[0] if strengths else "role fundamentals"
    first_gap = gaps[0] if gaps else "project conventions"
    role_templates: dict[str, list[tuple[str, str, float, int, str, str]]] = {
        "engineer": [
            (
                "Map the active service surface",
                "Review the current repository, identify the project entrypoints, and summarize the modules you will touch first.",
                2.0,
                1,
                "high",
                "Learning / Onboarding",
            ),
            (
                "Reproduce the project locally",
                "Run the project setup, capture any blockers, and document the exact commands needed for the assigned project.",
                2.5,
                2,
                "high",
                "Task Completion Reliability",
            ),
            (
                f"Close one {first_gap} gap",
                f"Complete a focused learning task for {first_gap} and link it to the {project_name} delivery context.",
                1.5,
                3,
                "medium",
                "Learning / Onboarding Progress",
            ),
            (
                "Ship a scoped starter contribution",
                f"Use your {primary_strength} strength to complete a small project task and submit it for review.",
                3.0,
                5,
                "high",
                "Quality / Review Outcome",
            ),
        ],
        "product": [
            (
                "Build the project context brief",
                "Summarize the project goal, current progress, stakeholders, risks, and open decisions.",
                2.0,
                1,
                "high",
                "Learning / Onboarding",
            ),
            (
                "Translate backlog into onboarding decisions",
                "Review current work items and classify what a new joiner can own safely in the first sprint.",
                2.0,
                2,
                "high",
                "Task Completion Reliability",
            ),
            (
                f"Validate {first_gap} support need",
                f"Turn the {first_gap} gap into a concrete enablement note for the project team.",
                1.5,
                3,
                "medium",
                "Collaboration Participation",
            ),
            (
                "Draft first delivery readout",
                "Prepare a concise project status update with next actions, dependencies, and review points.",
                2.5,
                5,
                "medium",
                "Contribution Consistency",
            ),
        ],
        "designer": [
            (
                "Audit the current project experience",
                "Review the existing flow, note friction points, and map the first user journey this role should understand.",
                2.0,
                1,
                "high",
                "Learning / Onboarding",
            ),
            (
                "Review design system fit",
                "Compare project screens with design system rules and identify reusable components or inconsistencies.",
                2.0,
                2,
                "high",
                "Quality / Review Outcome",
            ),
            (
                f"Close one {first_gap} design gap",
                f"Create a focused improvement proposal for {first_gap} in the context of {project_name}.",
                1.5,
                3,
                "medium",
                "Learning / Onboarding Progress",
            ),
            (
                "Prepare a handoff-ready improvement",
                f"Use your {primary_strength} strength to produce one reviewable design or UX handoff artifact.",
                3.0,
                5,
                "high",
                "Contribution Consistency",
            ),
        ],
    }
    return [
        OnboardingProjectTask(
            title=title,
            description=description,
            expected_hours=expected_hours,
            due_day=due_day,
            priority=priority,
            merit_signal=merit_signal,
        )
        for title, description, expected_hours, due_day, priority, merit_signal in role_templates[role]
    ]


def _build_project_aware_plan(
    *,
    session: SessionDep,
    user_id: uuid.UUID,
    employee_name: str,
    role: str,
    skills: list[str],
) -> tuple[OnboardingProjectContext | None, list[OnboardingProjectTask], list[str] | None]:
    from app.modules.evaluations.models import EvalCriterion, EvalCriterionScore, Evaluation

    latest_eval = session.exec(
        select(Evaluation)
        .where(Evaluation.evaluatee_id == user_id)
        .order_by(Evaluation.submitted_at.desc())  # type: ignore[arg-type]
    ).first()
    eval_scores: dict[str, float] = {}
    if latest_eval:
        criterion_scores = list(
            session.exec(
                select(EvalCriterionScore).where(EvalCriterionScore.evaluation_id == latest_eval.id)
            ).all()
        )
        for criterion_score in criterion_scores:
            criterion = session.get(EvalCriterion, criterion_score.criterion_id)
            if criterion:
                eval_scores[criterion.name] = criterion_score.score

    projects, _ = projects_crud.get_all_projects(session=session, status=ProjectStatus.ACTIVE, limit=100)
    ranked: list[tuple[float, object, dict, list[str]]] = []
    for project in projects:
        required_skills = projects_crud.parse_skills(project)
        result = compute_fit_score(
            project_skills=required_skills,
            employee_skills=skills,
            eval_scores=eval_scores,
        )
        ranked.append((result["fit_score"], project, result, required_skills))

    if not ranked:
        return None, [], None

    ranked.sort(key=lambda item: item[0], reverse=True)
    fit_score, project, result, required_skills = ranked[0]
    strengths = result["strengths"]
    gaps = result["gaps"]
    rationale = generate_recommendation_rationale(
        employee_name=employee_name,
        project_name=project.name,
        fit_score=fit_score,
        strengths=strengths,
        gaps=gaps,
    )
    context = OnboardingProjectContext(
        project_id=project.id,
        project_name=project.name,
        fit_percent=int(fit_score * 100),
        team=project.team,
        department=project.department,
        required_skills=required_skills,
        strengths=strengths,
        gaps=gaps,
        rationale=rationale,
    )
    tasks = _build_project_tasks(
        role=role,
        project_name=project.name,
        strengths=strengths,
        gaps=gaps,
    )
    roadmap = [
        f"Day 1: Understand {project.name}, current progress, team ownership, and acceptance rules.",
        f"Day 2: Complete project setup and close the highest-priority role gap: {gaps[0] if gaps else 'project conventions'}.",
        "Day 3: Submit the first evidence artifact for HR/manager review.",
        "Day 5: Complete one scoped project contribution with expected hours attached for merit tracking.",
        "Week 2: Move from guided onboarding tasks into regular workflow ownership.",
    ]
    return context, tasks, roadmap


@router.post(
    "/sessions",
    response_model=OnboardingSessionPublic,
    status_code=status.HTTP_201_CREATED,
)
def start_onboarding(session: SessionDep, current_user: CurrentUser) -> OnboardingSessionPublic:
    """
    Start a new onboarding session for the current user.
    Returns 409 if an active session already exists.
    """
    existing = onboarding_crud.get_active_session_for_user(
        session=session, user_id=current_user.id
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An active onboarding session already exists.",
        )
    db_session = onboarding_crud.create_session(
        session=session, user_id=current_user.id
    )
    steps = db_session.steps or []
    return OnboardingSessionPublic(
        id=db_session.id,
        user_id=db_session.user_id,
        status=db_session.status,
        created_at=db_session.created_at,
        completed_at=db_session.completed_at,
        total_steps=len(steps),
        completed_steps=sum(1 for s in steps if s.is_completed),
    )


@router.get("/sessions/me", response_model=OnboardingSessionPublic | None)
def get_my_session(session: SessionDep, current_user: CurrentUser) -> OnboardingSessionPublic | None:
    """Return the current user's active onboarding session, or null."""
    db_session = onboarding_crud.get_active_session_for_user(
        session=session, user_id=current_user.id
    )
    if not db_session:
        return None
    steps = db_session.steps or []
    return OnboardingSessionPublic(
        id=db_session.id,
        user_id=db_session.user_id,
        status=db_session.status,
        created_at=db_session.created_at,
        completed_at=db_session.completed_at,
        total_steps=len(steps),
        completed_steps=sum(1 for s in steps if s.is_completed),
    )


@router.get("/sessions/{session_id}", response_model=OnboardingSessionDetail)
def get_session_detail(
    session_id: uuid.UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> OnboardingSessionDetail:
    """Get full session detail including steps and assessment."""
    db_session = onboarding_crud.get_session(session=session, session_id=session_id)
    if not db_session:
        raise HTTPException(status_code=404, detail="Session not found.")
    # Users can only see their own sessions unless manager+
    if db_session.user_id != current_user.id and current_user.role.value not in ("manager", "admin") and not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Access denied.")

    steps = db_session.steps or []
    assessment = onboarding_crud.get_assessment(session=session, session_id=session_id)

    from app.modules.onboarding.schemas import SkillAssessmentPublic
    return OnboardingSessionDetail(
        session=OnboardingSessionPublic(
            id=db_session.id,
            user_id=db_session.user_id,
            status=db_session.status,
            created_at=db_session.created_at,
            completed_at=db_session.completed_at,
            total_steps=len(steps),
            completed_steps=sum(1 for s in steps if s.is_completed),
        ),
        steps=[
            OnboardingStepPublic(
                id=s.id,
                session_id=s.session_id,
                step_type=s.step_type,
                step_order=s.step_order,
                is_completed=s.is_completed,
                completed_at=s.completed_at,
            )
            for s in sorted(steps, key=lambda x: x.step_order)
        ],
        assessment=SkillAssessmentPublic.model_validate(assessment) if assessment else None,
    )


@router.patch("/steps/{step_id}/complete", response_model=OnboardingStepPublic)
def complete_step(
    step_id: uuid.UUID,
    session: SessionDep,
    current_user: CurrentUser,
    body: OnboardingStepComplete,
) -> OnboardingStepPublic:
    """Mark an onboarding step as complete (Phase 2 will call AI before this)."""
    from app.modules.onboarding.models import OnboardingStep
    step = session.get(OnboardingStep, step_id)
    if not step:
        raise HTTPException(status_code=404, detail="Step not found.")
    # Verify ownership
    parent = onboarding_crud.get_session(session=session, session_id=step.session_id)
    if not parent or parent.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied.")
    completed = onboarding_crud.complete_step(
        session=session, step=step, ai_output_json=body.ai_output_json
    )
    return OnboardingStepPublic(
        id=completed.id,
        session_id=completed.session_id,
        step_type=completed.step_type,
        step_order=completed.step_order,
        is_completed=completed.is_completed,
        completed_at=completed.completed_at,
    )


@router.post("/sessions/{session_id}/assessment", response_model=OnboardingPlanPublic)
def create_or_update_assessment(
    session_id: uuid.UUID,
    body: OnboardingAssessmentCreate,
    session: SessionDep,
    current_user: CurrentUser,
) -> OnboardingPlanPublic:
    db_session = onboarding_crud.get_session(session=session, session_id=session_id)
    if not db_session:
        raise HTTPException(status_code=404, detail="Session not found.")
    if db_session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied.")

    role = _normalize_role(body.role)
    normalized_skills = [skill.strip().lower() for skill in body.skills if skill.strip()]
    learning_paths = _build_learning_paths(role, normalized_skills)
    readiness_score = _build_readiness_score(normalized_skills, body.experience_level)

    existing = onboarding_crud.get_assessment(session=session, session_id=session_id)
    if existing:
        existing.identified_skills_json = json.dumps(normalized_skills)
        existing.learning_paths_json = json.dumps(learning_paths)
        existing.readiness_score = readiness_score
        session.add(existing)
        session.commit()
        session.refresh(existing)
        assessment = existing
    else:
        assessment = onboarding_crud.create_assessment(
            session=session,
            session_id=session_id,
            identified_skills_json=json.dumps(normalized_skills),
            learning_paths_json=json.dumps(learning_paths),
            readiness_score=readiness_score,
        )

    for step in db_session.steps or []:
        payload = None
        if step.step_type == step.step_type.ROLE_CLARIFICATION:
            payload = json.dumps({"role": role})
        elif step.step_type == step.step_type.SKILL_PROBE:
            payload = json.dumps({"skills": normalized_skills})
        elif step.step_type == step.step_type.SUMMARY:
            payload = json.dumps(
                {
                    "experience_level": body.experience_level,
                    "readiness_score": readiness_score,
                }
            )
        onboarding_crud.complete_step(
            session=session,
            step=step,
            ai_output_json=payload,
        )

    db_session = onboarding_crud.complete_session(session=session, db_session=db_session)
    steps = db_session.steps or []
    project_context, project_tasks, project_roadmap = _build_project_aware_plan(
        session=session,
        user_id=current_user.id,
        employee_name=current_user.full_name or current_user.email,
        role=role,
        skills=normalized_skills,
    )

    from app.modules.onboarding.schemas import SkillAssessmentPublic

    return OnboardingPlanPublic(
        session=OnboardingSessionPublic(
            id=db_session.id,
            user_id=db_session.user_id,
            status=db_session.status,
            created_at=db_session.created_at,
            completed_at=db_session.completed_at,
            total_steps=len(steps),
            completed_steps=sum(1 for item in steps if item.is_completed),
        ),
        assessment=SkillAssessmentPublic.model_validate(assessment),
        roadmap_items=project_roadmap or ROLE_ROADMAPS[role],
        project_context=project_context,
        project_tasks=project_tasks,
    )


# ── AI Onboarding Chat ────────────────────────────────────────────

from pydantic import BaseModel

class ChatRequest(BaseModel):
    message: str
    role: str | None = None      # e.g. "Backend Developer" — personalises context

class ChatResponse(BaseModel):
    reply: str
    sources: list[str] = []     # document titles used for context


@router.post("/chat", response_model=ChatResponse)
def onboarding_chat(
    body: ChatRequest,
    current_user: CurrentUser,
    session: SessionDep,
) -> ChatResponse:
    """
    RAG-powered onboarding AI assistant.
    1. Searches company knowledge base for relevant context
    2. Calls Groq with context + user question
    3. Falls back to a helpful template if Groq is unavailable
    """
    from app.services.rag.knowledge_base import search_knowledge, KNOWLEDGE_DOCS

    # Search knowledge base
    relevant_chunks = search_knowledge(body.message, top_k=3)
    context = "\n\n---\n\n".join(relevant_chunks) if relevant_chunks else ""

    # Identify which docs were used (for source attribution)
    sources: list[str] = []
    if relevant_chunks:
        query_words = set(body.message.lower().split())
        for doc in KNOWLEDGE_DOCS:
            tags = set(doc.get("tags", []))
            if query_words & tags:
                sources.append(doc["title"])
        sources = list(dict.fromkeys(sources))[:3]  # dedupe, limit 3

    employee_name = current_user.full_name or current_user.email.split("@")[0]
    role_context = f" The employee's role is: {body.role}." if body.role else ""

    try:
        from app.core.config import settings
        if not settings.GROQ_API_KEY or settings.GROQ_API_KEY.startswith("your-"):
            raise ValueError("No Groq key")

        from groq import Groq
        client = Groq(api_key=settings.GROQ_API_KEY)

        system_prompt = (
            "You are an AI onboarding assistant for SynapWork AI, a privacy-first workforce intelligence platform. "
            "Answer new employee questions clearly and concisely. Be warm and professional. "
            "Use the provided company documentation to answer accurately. "
            "If you don't find the answer in the context, say so honestly and suggest who to contact."
            f"{role_context}"
        )

        user_prompt = (
            f"Company documentation context:\n{context}\n\n"
            f"Employee '{employee_name}' asks: {body.message}"
        ) if context else f"Employee '{employee_name}' asks: {body.message}"

        resp = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": user_prompt},
            ],
            max_tokens=350,
            temperature=0.4,
        )
        reply = resp.choices[0].message.content.strip()
        return ChatResponse(reply=reply, sources=sources)

    except Exception:
        # Fallback: keyword-based template answer from knowledge base
        if relevant_chunks:
            snippet = relevant_chunks[0][:600]
            reply = (
                f"Based on our company documentation:\n\n{snippet}\n\n"
                "For more details, please check the HR portal or ask your onboarding buddy."
            )
        else:
            reply = (
                f"Hi {employee_name}! I'm your onboarding assistant. "
                "I couldn't find a specific answer to your question in our knowledge base. "
                "Please reach out to your HR contact or manager for this information. "
                "You can also check the HR portal for most onboarding-related queries."
            )
        return ChatResponse(reply=reply, sources=sources)
