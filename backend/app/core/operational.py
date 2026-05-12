"""Operational semantics shared across config, bootstrap, and health."""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class Environment(str, Enum):
    LOCAL = "local"
    DEV = "dev"
    STAGING = "staging"
    PROD = "prod"


class FailureCategory(str, Enum):
    CONFIG_ERROR = "CONFIG_ERROR"
    DATABASE_UNAVAILABLE = "DATABASE_UNAVAILABLE"
    MIGRATION_OUTDATED = "MIGRATION_OUTDATED"
    SEED_INVALID = "SEED_INVALID"
    OPTIONAL_SERVICE_DEGRADED = "OPTIONAL_SERVICE_DEGRADED"
    FRONTEND_BUILD_MISMATCH = "FRONTEND_BUILD_MISMATCH"


class Severity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


class BootstrapPhase(str, Enum):
    CONFIG_VALIDATION = "config_validation"
    DATABASE_VALIDATION = "database_validation"
    MIGRATION_VALIDATION = "migration_validation"
    SEED_VALIDATION = "seed_validation"
    OPTIONAL_SERVICES = "optional_services"


class PhaseStatus(str, Enum):
    PASSED = "passed"
    DEGRADED = "degraded"
    FAILED = "failed"


class SystemState(str, Enum):
    READY = "ready"
    DEGRADED = "degraded"
    FAILED = "failed"


class OperationalEvent(BaseModel):
    phase: BootstrapPhase
    status: PhaseStatus
    category: FailureCategory | None = None
    severity: Severity
    detail: str
    impact: str | None = None
    remediation: str | None = None
    contract_version: str = Field(default="1")

