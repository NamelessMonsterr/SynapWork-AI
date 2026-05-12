"""Structured bootstrap validation and health semantics."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

from alembic.config import Config
from alembic.script import ScriptDirectory
from pydantic import BaseModel
from sqlalchemy import inspect
from sqlmodel import Session, select, text
from tenacity import retry, stop_after_attempt, wait_fixed

from app.core.config import settings
from app.core.db import engine
from app.core.operational import (
    BootstrapPhase,
    FailureCategory,
    OperationalEvent,
    PhaseStatus,
    Severity,
    SystemState,
)
from app.modules.documents.models import Document
from app.modules.projects.models import Project
from app.modules.users.models import User
from app.services.ai.groq_client import probe_groq_availability


class BootstrapReport(BaseModel):
    state: SystemState
    environment: str
    demo_mode: bool
    ai_mode: str
    events: list[OperationalEvent]
    degraded_services: list[str]


def _event(
    phase: BootstrapPhase,
    status: PhaseStatus,
    severity: Severity,
    detail: str,
    *,
    category: FailureCategory | None = None,
    impact: str | None = None,
    remediation: str | None = None,
) -> OperationalEvent:
    return OperationalEvent(
        phase=phase,
        status=status,
        severity=severity,
        detail=detail,
        category=category,
        impact=impact,
        remediation=remediation,
    )


def _migration_head() -> str:
    alembic_cfg = Config(str(Path(__file__).resolve().parents[2] / "alembic.ini"))
    script = ScriptDirectory.from_config(alembic_cfg)
    try:
        head = script.get_current_head()
    except Exception as exc:
        raise RuntimeError(f"Alembic head could not be resolved: {exc}") from exc
    if not head:
        raise RuntimeError("Alembic head could not be resolved: no revision files are present.")
    return head


def _seed_snapshot(session: Session) -> dict[str, int]:
    return {
        "users": len(list(session.exec(select(User)).all())),
        "projects": len(list(session.exec(select(Project)).all())),
        "documents": len(list(session.exec(select(Document)).all())),
    }


@retry(stop=stop_after_attempt(300), wait=wait_fixed(1))
def wait_for_database() -> None:
    with Session(engine) as session:
        session.exec(text("SELECT 1"))


def collect_bootstrap_report() -> BootstrapReport:
    events: list[OperationalEvent] = [
        _event(
            BootstrapPhase.CONFIG_VALIDATION,
            PhaseStatus.PASSED,
            Severity.INFO,
            f"Settings validated for environment={settings.ENVIRONMENT.value}, demo_mode={settings.DEMO_MODE}.",
        )
    ]
    degraded_services: list[str] = []

    try:
        with Session(engine) as session:
            session.exec(text("SELECT 1"))
            events.append(
                _event(
                    BootstrapPhase.DATABASE_VALIDATION,
                    PhaseStatus.PASSED,
                    Severity.INFO,
                    "Database connection validated.",
                )
            )

            inspector = inspect(engine)
            if "alembic_version" not in inspector.get_table_names():
                events.append(
                    _event(
                        BootstrapPhase.MIGRATION_VALIDATION,
                        PhaseStatus.FAILED,
                        Severity.ERROR,
                        "alembic_version table is missing.",
                        category=FailureCategory.MIGRATION_OUTDATED,
                        impact="Database schema version cannot be verified.",
                        remediation="Run alembic upgrade head before starting the backend.",
                    )
                )
            else:
                current = session.connection().execute(
                    text("SELECT version_num FROM alembic_version")
                ).scalar_one_or_none()
                try:
                    head = _migration_head()
                except RuntimeError as exc:
                    events.append(
                        _event(
                            BootstrapPhase.MIGRATION_VALIDATION,
                            PhaseStatus.FAILED,
                            Severity.ERROR,
                            str(exc),
                            category=FailureCategory.MIGRATION_OUTDATED,
                            impact="Database schema lineage cannot be verified against repository migrations.",
                            remediation="Add the missing Alembic revision history and rerun bootstrap.",
                        )
                    )
                else:
                    if current != head:
                        events.append(
                            _event(
                                BootstrapPhase.MIGRATION_VALIDATION,
                                PhaseStatus.FAILED,
                                Severity.ERROR,
                                f"Migration state mismatch: current={current}, expected={head}.",
                                category=FailureCategory.MIGRATION_OUTDATED,
                                impact="ORM models and runtime queries may not match the schema.",
                                remediation="Run alembic upgrade head and restart the stack.",
                            )
                        )
                    else:
                        events.append(
                            _event(
                                BootstrapPhase.MIGRATION_VALIDATION,
                                PhaseStatus.PASSED,
                                Severity.INFO,
                                f"Migrations are current at revision {head}.",
                            )
                        )

            snapshot = _seed_snapshot(session)
            if snapshot["users"] < 3 or snapshot["projects"] < 1:
                events.append(
                    _event(
                        BootstrapPhase.SEED_VALIDATION,
                        PhaseStatus.FAILED,
                        Severity.ERROR,
                        f"Seed validation failed: users={snapshot['users']}, projects={snapshot['projects']}, documents={snapshot['documents']}.",
                        category=FailureCategory.SEED_INVALID,
                        impact="Demo flows will not have enough deterministic fixture data.",
                        remediation="Run python -m app.initial_data and verify the seed completes successfully.",
                    )
                )
            else:
                events.append(
                    _event(
                        BootstrapPhase.SEED_VALIDATION,
                        PhaseStatus.PASSED,
                        Severity.INFO,
                        (
                            "Seed validation passed with "
                            f"users={snapshot['users']}, projects={snapshot['projects']}, documents={snapshot['documents']}."
                        ),
                    )
                )
    except Exception as exc:
        events.append(
            _event(
                BootstrapPhase.DATABASE_VALIDATION,
                PhaseStatus.FAILED,
                Severity.ERROR,
                f"Database connectivity validation failed: {exc}",
                category=FailureCategory.DATABASE_UNAVAILABLE,
                impact="Backend cannot reach a usable database state.",
                remediation="Ensure PostgreSQL is running and POSTGRES_* settings point to the correct host.",
            )
        )

    if settings.effective_ai_mode != "groq":
        degraded_services.append("groq")
        events.append(
            _event(
                BootstrapPhase.OPTIONAL_SERVICES,
                PhaseStatus.DEGRADED,
                Severity.WARNING,
                "Groq is unavailable; AI features will use deterministic fallback behavior.",
                category=FailureCategory.OPTIONAL_SERVICE_DEGRADED,
                impact="AI enrichment and richer responses are reduced.",
                remediation="Provide a valid GROQ_API_KEY to enable full AI behavior.",
            )
        )
    else:
        groq_ok, groq_detail = probe_groq_availability()
        if not groq_ok:
            degraded_services.append("groq")
            events.append(
                _event(
                    BootstrapPhase.OPTIONAL_SERVICES,
                    PhaseStatus.DEGRADED,
                    Severity.WARNING,
                    groq_detail,
                    category=FailureCategory.OPTIONAL_SERVICE_DEGRADED,
                    impact="AI enrichment and richer responses are reduced.",
                    remediation="Fix the Groq API configuration or allow deterministic fallback behavior.",
                )
            )
        else:
            events.append(
                _event(
                    BootstrapPhase.OPTIONAL_SERVICES,
                    PhaseStatus.PASSED,
                    Severity.INFO,
                    groq_detail,
                )
            )

    state = SystemState.READY
    if any(event.status == PhaseStatus.FAILED for event in events):
        state = SystemState.FAILED
    elif any(event.status == PhaseStatus.DEGRADED for event in events):
        state = SystemState.DEGRADED

    return BootstrapReport(
        state=state,
        environment=settings.ENVIRONMENT.value,
        demo_mode=settings.DEMO_MODE,
        ai_mode=settings.effective_ai_mode,
        events=events,
        degraded_services=degraded_services,
    )


def emit_bootstrap_events(events: Iterable[OperationalEvent]) -> None:
    for event in events:
        print(event.model_dump_json())
