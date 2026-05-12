"""
app/modules/onboarding/crud.py
Data-access layer for onboarding entities.
"""

import uuid

from sqlmodel import Session, select

from app.modules.onboarding.models import (
    OnboardingSession,
    OnboardingStep,
    SessionStatus,
    SkillAssessment,
    StepType,
    utc_now,
)


# ── Session ───────────────────────────────────────────────────────

def create_session(*, session: Session, user_id: uuid.UUID) -> OnboardingSession:
    """Create a new onboarding session for the given user."""
    db_session = OnboardingSession(user_id=user_id)
    # Pre-create the ordered steps for a standard onboarding flow
    steps = [
        OnboardingStep(
            session_id=db_session.id,
            step_type=step_type,
            step_order=i,
        )
        for i, step_type in enumerate(
            [
                StepType.INTRO,
                StepType.ROLE_CLARIFICATION,
                StepType.SKILL_PROBE,
                StepType.TOOL_FAMILIARITY,
                StepType.CULTURE_FIT,
                StepType.SUMMARY,
            ]
        )
    ]
    db_session.steps = steps
    session.add(db_session)
    session.commit()
    session.refresh(db_session)
    return db_session


def get_session(
    *, session: Session, session_id: uuid.UUID
) -> OnboardingSession | None:
    return session.get(OnboardingSession, session_id)


def get_active_session_for_user(
    *, session: Session, user_id: uuid.UUID
) -> OnboardingSession | None:
    return session.exec(
        select(OnboardingSession)
        .where(
            OnboardingSession.user_id == user_id,
            OnboardingSession.status == SessionStatus.IN_PROGRESS,
        )
    ).first()


def complete_session(
    *, session: Session, db_session: OnboardingSession
) -> OnboardingSession:
    db_session.status = SessionStatus.COMPLETED
    db_session.completed_at = utc_now()
    session.add(db_session)
    session.commit()
    session.refresh(db_session)
    return db_session


# ── Steps ─────────────────────────────────────────────────────────

def complete_step(
    *,
    session: Session,
    step: OnboardingStep,
    ai_output_json: str | None,
) -> OnboardingStep:
    step.is_completed = True
    step.completed_at = utc_now()
    step.ai_output_json = ai_output_json
    session.add(step)
    session.commit()
    session.refresh(step)
    return step


# ── Skill Assessment ──────────────────────────────────────────────

def create_assessment(
    *,
    session: Session,
    session_id: uuid.UUID,
    identified_skills_json: str,
    learning_paths_json: str,
    readiness_score: float,
) -> SkillAssessment:
    assessment = SkillAssessment(
        session_id=session_id,
        identified_skills_json=identified_skills_json,
        learning_paths_json=learning_paths_json,
        readiness_score=readiness_score,
    )
    session.add(assessment)
    session.commit()
    session.refresh(assessment)
    return assessment


def get_assessment(
    *, session: Session, session_id: uuid.UUID
) -> SkillAssessment | None:
    return session.exec(
        select(SkillAssessment).where(SkillAssessment.session_id == session_id)
    ).first()
