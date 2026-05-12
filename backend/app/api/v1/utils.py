"""Utility and operational-status endpoints."""

from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

from app.api.deps import SuperuserDep
from app.core.bootstrap import BootstrapReport, collect_bootstrap_report
from app.core.config import settings
from app.core.operational import SystemState
from app.modules.users.schemas import Message

router = APIRouter(prefix="/utils", tags=["utils"])


class HealthConfigPublic(BaseModel):
    contract_version: str = "1"
    environment: str
    demo_mode: bool
    allow_degraded_ai: bool
    ai_mode: str
    degraded_services: list[str]


class ReadinessPublic(BaseModel):
    contract_version: str = "1"
    state: SystemState
    ready: bool
    degraded: bool
    report: BootstrapReport


def _report() -> BootstrapReport:
    return collect_bootstrap_report()


@router.get("/health-check", response_model=Message)
def health_check() -> Message:
    report = _report()
    return Message(message=report.state.value)


@router.get("/health", response_model=ReadinessPublic)
def health() -> ReadinessPublic:
    report = _report()
    return ReadinessPublic(
        state=report.state,
        ready=report.state == SystemState.READY,
        degraded=report.state == SystemState.DEGRADED,
        report=report,
    )


@router.get("/health/config", response_model=HealthConfigPublic)
def health_config() -> HealthConfigPublic:
    report = _report()
    return HealthConfigPublic(
        environment=settings.ENVIRONMENT.value,
        demo_mode=settings.DEMO_MODE,
        allow_degraded_ai=settings.ALLOW_DEGRADED_AI,
        ai_mode=settings.effective_ai_mode,
        degraded_services=report.degraded_services,
    )


@router.post("/test-email", response_model=Message)
def test_email(_: SuperuserDep) -> Message:
    return Message(message="Test email queued (Phase 2).")

