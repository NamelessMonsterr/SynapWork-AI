"""
app/initial_data.py — Phase 3: added SQLModel.metadata.create_all() fallback
for hackathon safety (works even if Alembic hasn't run).
"""

import json
import logging
import statistics
import uuid
from datetime import datetime, timedelta, timezone

from sqlmodel import Session, SQLModel, select

from app.core.db import engine, init_db
from app.modules.evaluations.models import (
    EvalCriterion, EvalCriterionScore, EvalCycle, EvalCycleStatus,
    EvalStatus, Evaluation,
)
from app.modules.evaluations.schemas import EvalCriterionCreate, EvalCycleCreate
from app.modules.evaluations import crud as eval_crud
from app.modules.onboarding import crud as onboarding_crud
from app.modules.onboarding.models import SkillAssessment, StepType
from app.modules.users.models import User, UserRole
from app.modules.users.schemas import UserCreate
from app.modules.users import crud as users_crud
from app.modules.workflows.models import Task, TaskPriority, TaskStatus, Workflow, WorkflowStatus
from app.modules.documents.models import Document, DocumentType, VerificationStatus
from app.modules.projects.models import Project, ProjectRecommendation
from app.modules.projects import crud as proj_crud

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

NOW = datetime.now(timezone.utc)


def ensure_tables() -> None:
    """
    Hackathon safety net: create all tables if they don't exist.
    This is idempotent and does NOT replace Alembic for production.
    Ensures the app starts even if `alembic upgrade head` wasn't run.
    """
    logger.info("Ensuring all database tables exist…")
    # Import all models so SQLModel metadata is populated
    from app.modules.users.models import User  # noqa
    from app.modules.onboarding.models import OnboardingSession, OnboardingStep, SkillAssessment  # noqa
    from app.modules.workflows.models import Workflow, Task, WorkflowEvent, TeamVelocitySnapshot  # noqa
    from app.modules.evaluations.models import EvalCycle, EvalCriterion, Evaluation, EvalCriterionScore  # noqa
    from app.modules.documents.models import Document  # noqa
    from app.modules.projects.models import Project, ProjectRecommendation  # noqa
    SQLModel.metadata.create_all(engine)
    logger.info("Tables verified ✓")


def _get_or_create_user(session: Session, email: str, **kwargs) -> User:
    existing = users_crud.get_user_by_email(session=session, email=email)
    if existing:
        return existing
    return users_crud.create_user(session=session, user_create=UserCreate(email=email, **kwargs))


def seed_users(session: Session) -> dict[str, User]:
    logger.info("Seeding users…")
    users = {
        "admin":    _get_or_create_user(session, "admin@synapwork.demo",
                    password="demo1234", full_name="Sarah Chen", role=UserRole.ADMIN,
                    is_superuser=True, department="Engineering", job_title="CTO"),
        "manager1": _get_or_create_user(session, "james.okafor@synapwork.demo",
                    password="demo1234", full_name="James Okafor", role=UserRole.MANAGER,
                    department="Engineering", job_title="Engineering Manager"),
        "manager2": _get_or_create_user(session, "priya.sharma@synapwork.demo",
                    password="demo1234", full_name="Priya Sharma", role=UserRole.MANAGER,
                    department="Product", job_title="Product Manager"),
        "emp1":     _get_or_create_user(session, "alex.kim@synapwork.demo",
                    password="demo1234", full_name="Alex Kim", role=UserRole.EMPLOYEE,
                    department="Engineering", job_title="Senior Engineer"),
        "emp2":     _get_or_create_user(session, "maya.patel@synapwork.demo",
                    password="demo1234", full_name="Maya Patel", role=UserRole.EMPLOYEE,
                    department="Engineering", job_title="Engineer"),
        "emp3":     _get_or_create_user(session, "ryan.torres@synapwork.demo",
                    password="demo1234", full_name="Ryan Torres", role=UserRole.EMPLOYEE,
                    department="Product", job_title="Product Designer"),
    }
    logger.info(f"  {len(users)} users ready ✓")
    return users


def seed_workflows(session: Session, users: dict[str, User]) -> None:
    logger.info("Seeding workflows…")
    if session.exec(select(Workflow)).first():
        logger.info("  already seeded, skipping")
        return

    wf1 = Workflow(title="Backend API Integration", description="Core delivery track for auth, evaluation, analytics, and release readiness.",
                   owner_id=users["manager1"].id, status=WorkflowStatus.ACTIVE,
                   team_id="engineering", department="Engineering")
    session.add(wf1); session.flush()

    tasks1 = [
        Task(workflow_id=wf1.id, title="Design API schema", status=TaskStatus.DONE,
             priority=TaskPriority.HIGH, assignee_id=users["emp1"].id,
             completed_at=NOW - timedelta(days=5)),
        Task(workflow_id=wf1.id, title="Implement auth endpoints", status=TaskStatus.DONE,
             priority=TaskPriority.HIGH, assignee_id=users["emp1"].id,
             completed_at=NOW - timedelta(days=3)),
        Task(workflow_id=wf1.id, title="Build evaluation module", status=TaskStatus.IN_REVIEW,
             priority=TaskPriority.HIGH, assignee_id=users["emp1"].id),
        Task(workflow_id=wf1.id, title="Project fit recommendation API", status=TaskStatus.IN_PROGRESS,
             priority=TaskPriority.HIGH, assignee_id=users["emp1"].id),
        Task(workflow_id=wf1.id, title="Frontend dashboard shell", status=TaskStatus.IN_PROGRESS,
             priority=TaskPriority.MEDIUM, assignee_id=users["emp2"].id),
        Task(workflow_id=wf1.id, title="Analytics charts", status=TaskStatus.IN_PROGRESS,
             priority=TaskPriority.MEDIUM, assignee_id=users["emp2"].id),
        Task(workflow_id=wf1.id, title="Privacy audit", status=TaskStatus.BLOCKED,
             priority=TaskPriority.HIGH, assignee_id=users["emp3"].id),
        Task(workflow_id=wf1.id, title="Write documentation", status=TaskStatus.TODO,
             priority=TaskPriority.LOW, assignee_id=users["emp3"].id),
        Task(workflow_id=wf1.id, title="Performance testing", status=TaskStatus.TODO,
             priority=TaskPriority.MEDIUM, assignee_id=users["emp1"].id),
    ]

    wf2 = Workflow(title="AI Assessment Pipeline", description="Structured onboarding and merit evidence pipeline for new hires.",
                   owner_id=users["manager2"].id, status=WorkflowStatus.COMPLETED,
                   team_id="product", department="Product",
                   completed_at=NOW - timedelta(days=10))
    session.add(wf2); session.flush()

    tasks2 = [
        Task(workflow_id=wf2.id, title="Survey existing employees", status=TaskStatus.DONE,
             priority=TaskPriority.HIGH, assignee_id=users["emp3"].id,
             completed_at=NOW - timedelta(days=20)),
        Task(workflow_id=wf2.id, title="Design roadmap template", status=TaskStatus.DONE,
             priority=TaskPriority.HIGH, assignee_id=users["emp3"].id,
             completed_at=NOW - timedelta(days=16)),
        Task(workflow_id=wf2.id, title="Build interactive guide", status=TaskStatus.DONE,
             priority=TaskPriority.HIGH, assignee_id=users["emp2"].id,
             completed_at=NOW - timedelta(days=12)),
        Task(workflow_id=wf2.id, title="Assessment calibration review", status=TaskStatus.DONE,
             priority=TaskPriority.HIGH, assignee_id=users["emp1"].id,
             completed_at=NOW - timedelta(days=12)),
        Task(workflow_id=wf2.id, title="User testing sessions", status=TaskStatus.DONE,
             priority=TaskPriority.MEDIUM, assignee_id=users["emp2"].id,
             completed_at=NOW - timedelta(days=11)),
        Task(workflow_id=wf2.id, title="Deploy & monitor", status=TaskStatus.DONE,
             priority=TaskPriority.HIGH, assignee_id=users["emp1"].id,
             completed_at=NOW - timedelta(days=10)),
    ]

    wf3 = Workflow(title="Documentation Verification", description="Verification queue for identity and qualification evidence.",
                   owner_id=users["manager1"].id, status=WorkflowStatus.ACTIVE,
                   team_id="engineering", department="Engineering")
    session.add(wf3); session.flush()

    tasks3 = [
        Task(workflow_id=wf3.id, title="Audit JWT implementation", status=TaskStatus.DONE,
             priority=TaskPriority.CRITICAL, assignee_id=users["emp1"].id,
             completed_at=NOW - timedelta(days=2)),
        Task(workflow_id=wf3.id, title="Cross-document verification rules", status=TaskStatus.IN_PROGRESS,
             priority=TaskPriority.HIGH, assignee_id=users["emp1"].id),
        Task(workflow_id=wf3.id, title="Add rate limiting middleware", status=TaskStatus.IN_PROGRESS,
             priority=TaskPriority.HIGH, assignee_id=users["emp2"].id),
        Task(workflow_id=wf3.id, title="Dependency vulnerability scan", status=TaskStatus.TODO,
             priority=TaskPriority.HIGH, assignee_id=users["emp1"].id),
        Task(workflow_id=wf3.id, title="Manual mismatch review", status=TaskStatus.BLOCKED,
             priority=TaskPriority.MEDIUM, assignee_id=users["emp1"].id),
        Task(workflow_id=wf3.id, title="Penetration testing", status=TaskStatus.TODO,
             priority=TaskPriority.MEDIUM, assignee_id=users["emp3"].id),
    ]

    for t in tasks1 + tasks2 + tasks3:
        session.add(t)
    session.commit()
    logger.info(f"  3 workflows, {len(tasks1)+len(tasks2)+len(tasks3)} tasks seeded ✓")


def seed_onboarding_data(session: Session, users: dict[str, User]) -> None:
    logger.info("Seeding onboarding sessions and skill assessmentsâ€¦")
    if session.exec(select(SkillAssessment)).first():
        logger.info("  already seeded, skipping")
        return

    assessments = {
        "emp1": {
            "skills": ["python", "fastapi", "postgresql", "react", "api", "backend"],
            "learning_paths": [
                {"skill": "system design", "priority": "medium"},
                {"skill": "mentoring", "priority": "low"},
            ],
            "readiness_score": 0.88,
        },
        "emp2": {
            "skills": ["react", "typescript", "css", "ui", "collaboration", "frontend"],
            "learning_paths": [
                {"skill": "fastapi", "priority": "high"},
                {"skill": "sql", "priority": "medium"},
            ],
            "readiness_score": 0.79,
        },
        "emp3": {
            "skills": ["figma", "ui", "product", "research", "collaboration"],
            "learning_paths": [
                {"skill": "analytics", "priority": "medium"},
                {"skill": "experimentation", "priority": "medium"},
            ],
            "readiness_score": 0.68,
        },
    }

    for user_key, payload in assessments.items():
        db_session = onboarding_crud.create_session(
            session=session,
            user_id=users[user_key].id,
        )
        for step in db_session.steps or []:
            if step.step_type != StepType.SUMMARY:
                onboarding_crud.complete_step(
                    session=session,
                    step=step,
                    ai_output_json=json.dumps(
                        {"seeded": True, "step_type": step.step_type.value}
                    ),
                )
        onboarding_crud.create_assessment(
            session=session,
            session_id=db_session.id,
            identified_skills_json=json.dumps(payload["skills"]),
            learning_paths_json=json.dumps(payload["learning_paths"]),
            readiness_score=payload["readiness_score"],
        )
        onboarding_crud.complete_session(session=session, db_session=db_session)

    logger.info(f"  {len(assessments)} onboarding assessments seeded âœ“")


DEFAULT_CRITERIA = [
    EvalCriterionCreate(name="Delivery Quality",    description="Consistency and quality of work outputs.", category="delivery",      weight=1.5),
    EvalCriterionCreate(name="On-Time Delivery",    description="Percentage of tasks completed on deadline.", category="delivery",   weight=1.2),
    EvalCriterionCreate(name="Collaboration",       description="Effectiveness in team communication.",      category="teamwork",     weight=1.0),
    EvalCriterionCreate(name="Initiative & Ownership", description="Proactive problem-solving.",             category="growth",       weight=1.0),
    EvalCriterionCreate(name="Learning & Growth",   description="Skill development this period.",            category="growth",       weight=0.8),
]


def seed_evaluations(session: Session, users: dict[str, User]) -> None:
    logger.info("Seeding evaluations…")
    if session.exec(select(EvalCycle)).first():
        logger.info("  already seeded, skipping")
        return

    # Criteria
    criteria_map: dict[str, EvalCriterion] = {}
    for c in DEFAULT_CRITERIA:
        existing = session.exec(select(EvalCriterion).where(EvalCriterion.name == c.name)).first()
        if not existing:
            existing = eval_crud.create_criterion(session=session, criterion_in=c)
        criteria_map[c.name] = existing

    cycle = EvalCycle(
        title="Q1 2025 Performance Review",
        description="Quarterly bias-resistant performance evaluation",
        created_by=users["admin"].id,
        department="Engineering",
        status=EvalCycleStatus.ACTIVE,
        starts_at=NOW - timedelta(days=30),
        ends_at=NOW + timedelta(days=5),
    )
    session.add(cycle); session.flush()

    criteria_list = [
        criteria_map["Delivery Quality"],
        criteria_map["On-Time Delivery"],
        criteria_map["Collaboration"],
        criteria_map["Initiative & Ownership"],
        criteria_map["Learning & Growth"],
    ]

    # Realistic differentiated scores for 3 employees
    employee_scores = {
        "emp1": [0.88, 0.82, 0.91, 0.75, 0.80],   # Alex — strong delivery
        "emp2": [0.72, 0.65, 0.88, 0.90, 0.85],   # Maya — high initiative, lower delivery
        "emp3": [0.55, 0.58, 0.70, 0.52, 0.68],   # Ryan — developing (high variance → medium bias risk)
    }

    from app.services.ai.groq_client import generate_eval_explanation

    for emp_key, scores in employee_scores.items():
        ev = Evaluation(
            cycle_id=cycle.id,
            evaluatee_id=users[emp_key].id,
            evaluator_id=users["manager1"].id,
            status=EvalStatus.SUBMITTED,
            submitted_at=NOW - timedelta(days=2),
        )
        session.add(ev); session.flush()

        # Weighted score
        total_w = sum(c.weight for c in criteria_list)
        total_ws = sum(s * c.weight for s, c in zip(scores, criteria_list))
        ev.overall_score = total_ws / total_w

        # Bias risk from score variance
        std = statistics.stdev(scores)
        ev.bias_risk_level = "high" if std > 0.25 else "medium" if std > 0.12 else "low"

        # SHAP for AI explanation
        shap_items = sorted([
            {"name": c.name, "score": s, "contribution_pct": (s * c.weight) / total_ws}
            for s, c in zip(scores, criteria_list)
        ], key=lambda x: x["contribution_pct"], reverse=True)
        ev.ai_explanation = generate_eval_explanation(
            overall_score=ev.overall_score,
            bias_risk=ev.bias_risk_level,
            top_criteria=shap_items,
        )

        # Criterion scores
        for score_val, criterion in zip(scores, criteria_list):
            session.add(EvalCriterionScore(
                evaluation_id=ev.id, criterion_id=criterion.id, score=score_val
            ))
        session.add(ev)

    session.commit()
    logger.info("  1 eval cycle, 3 submitted evaluations seeded ✓")


def seed_projects(session: Session) -> None:
    """Seed demo projects for the recommendation engine."""
    logger.info("Seeding projects…")
    if session.exec(select(Project)).first():
        logger.info("  already seeded, skipping")
        return

    projects_data = [
        {
            "name": "Banking API Platform",
            "description": "Core banking API with FastAPI, authentication, and SQL optimization.",
            "team": "Backend Team",
            "department": "Engineering",
            "required_skills": ["python", "fastapi", "postgresql", "sql", "api", "backend", "authentication"],
        },
        {
            "name": "AI Dashboard (React)",
            "description": "Interactive analytics dashboard with real-time charts and AI insights.",
            "team": "Frontend Team",
            "department": "Engineering",
            "required_skills": ["react", "typescript", "javascript", "css", "recharts", "frontend", "ui"],
        },
        {
            "name": "Cloud Migration Initiative",
            "description": "Migrate services to AWS with Docker and Kubernetes orchestration.",
            "team": "DevOps Team",
            "department": "Engineering",
            "required_skills": ["aws", "docker", "kubernetes", "devops", "cloud", "terraform", "linux"],
        },
        {
            "name": "Product Design System",
            "description": "Build unified design system and component library for product teams.",
            "team": "Design Team",
            "department": "Product",
            "required_skills": ["figma", "ui", "css", "react", "design", "frontend", "collaboration"],
        },
    ]

    for pd in projects_data:
        proj_crud.create_project(
            session=session,
            name=pd["name"],
            description=pd["description"],
            team=pd["team"],
            department=pd["department"],
            required_skills=pd["required_skills"],
        )
    logger.info(f"  {len(projects_data)} projects seeded ✓")


def seed_demo_documents(session: Session, users: dict[str, User]) -> None:
    """Seed pre-verified demo documents for Alex Kim to show the HR dashboard."""
    logger.info("Seeding demo documents…")
    if session.exec(select(Document)).first():
        logger.info("  already seeded, skipping")
        return

    import json
    emp = users["emp1"]   # Alex Kim — fully verified
    emp2 = users["emp2"]  # Maya Patel — flagged doc

    docs = [
        Document(
            employee_id=emp.id, document_type=DocumentType.AADHAAR,
            filename="aadhaar_alex_kim.pdf", file_path="uploads/demo_aadhaar_alex.pdf",
            status=VerificationStatus.VERIFIED, reviewed_by=users["admin"].id,
            extracted_data_json=json.dumps({"full_name": "Alex Kim", "dob": "1998-04-12",
                "aadhaar_number": "XXXX-XXXX-4521", "gender": "Male"}),
            ai_summary="Aadhaar verified. Name matches across documents. No anomalies detected.",
        ),
        Document(
            employee_id=emp.id, document_type=DocumentType.PAN,
            filename="pan_alex_kim.pdf", file_path="uploads/demo_pan_alex.pdf",
            status=VerificationStatus.VERIFIED, reviewed_by=users["admin"].id,
            extracted_data_json=json.dumps({"full_name": "Alex Kim", "pan_number": "ABCPK1234D",
                "dob": "1998-04-12"}),
            ai_summary="PAN card verified. Name and DOB consistent with Aadhaar.",
        ),
        Document(
            employee_id=emp.id, document_type=DocumentType.DEGREE,
            filename="degree_vtu_alex.pdf", file_path="uploads/demo_degree_alex.pdf",
            status=VerificationStatus.VERIFIED, reviewed_by=users["admin"].id,
            extracted_data_json=json.dumps({"full_name": "Alex Kim", "university": "VTU Bengaluru",
                "degree_title": "B.E. Computer Science", "graduation_year": 2021, "grade_or_cgpa": "8.7"}),
            ai_summary="Degree verified. Graduated 2021 from VTU. CGPA 8.7/10.",
        ),
        # Maya — one flagged document for demo mismatch detection
        Document(
            employee_id=emp2.id, document_type=DocumentType.AADHAAR,
            filename="aadhaar_maya_patel.pdf", file_path="uploads/demo_aadhaar_maya.pdf",
            status=VerificationStatus.VERIFIED, reviewed_by=users["admin"].id,
            extracted_data_json=json.dumps({"full_name": "Maya Patel", "dob": "1999-07-22",
                "aadhaar_number": "XXXX-XXXX-7834", "gender": "Female"}),
            ai_summary="Aadhaar verified.",
        ),
        Document(
            employee_id=emp2.id, document_type=DocumentType.DEGREE,
            filename="degree_bits_maya.pdf", file_path="uploads/demo_degree_maya.pdf",
            status=VerificationStatus.FLAGGED, reviewed_by=users["manager1"].id,
            extracted_data_json=json.dumps({"full_name": "M. Patel",  # ← intentional mismatch
                "university": "BITS Pilani", "degree_title": "B.E. Electronics",
                "graduation_year": 2022, "grade_or_cgpa": "7.9"}),
            fraud_flags_json=json.dumps(["Name mismatch: Aadhaar shows 'Maya Patel', degree shows 'M. Patel'"]),
            ai_summary="⚠ Name mismatch detected. Degree shows 'M. Patel' while Aadhaar shows 'Maya Patel'. HR review required.",
            review_note="Flagged for name inconsistency. Employee to provide clarification.",
        ),
    ]
    for doc in docs:
        session.add(doc)
    session.commit()
    logger.info(f"  {len(docs)} demo documents seeded (1 flagged for mismatch demo) ✓")


def main() -> None:
    logger.info("═══ SynapWork AI — Data Seed ═══")
    ensure_tables()            # ← hackathon safety net
    with Session(engine) as session:
        init_db(session)       # creates FIRST_SUPERUSER from .env
        users = seed_users(session)
        seed_onboarding_data(session, users)
        seed_workflows(session, users)
        seed_evaluations(session, users)
        seed_projects(session)
        seed_demo_documents(session, users)
    logger.info("═══ Seed complete ✓ ═══")
    logger.info("Login: admin@synapwork.demo / demo1234")


if __name__ == "__main__":
    main()
