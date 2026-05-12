"""
app/modules/users/models.py
────────────────────────────
SQLModel table definitions for authentication and user identity.

Design notes:
- User roles are stored as an enum column (not a separate table) for simplicity.
  Extend to a user_role join table if RBAC becomes more complex.
- Department is a simple string FK target; a Department table can be added
  in a future migration without breaking this schema.
- No behavioral tracking fields — only identity + access control.
"""

import uuid
from datetime import datetime, timezone
from enum import Enum

from sqlmodel import Field, Relationship, SQLModel
from sqlalchemy import Column, DateTime, String
from sqlalchemy import Column, Enum as SAEnum


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


# ── Role Enum ─────────────────────────────────────────────────────
class UserRole(str, Enum):
    ADMIN = "admin"
    MANAGER = "manager"
    EMPLOYEE = "employee"


# ── User (DB Table) ───────────────────────────────────────────────
class User(SQLModel, table=True):
    """
    Core user identity record.
    Linked to all other modules via user_id foreign keys.
    No behavioral data stored here — only auth + role + org placement.
    """

    __tablename__ = "user"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    email: str = Field(unique=True, index=True, max_length=255)
    hashed_password: str
    full_name: str | None = Field(default=None, max_length=255)
    is_active: bool = Field(default=True)
    is_superuser: bool = Field(default=False)
    role: UserRole = Field(
        default=UserRole.EMPLOYEE,
        sa_column=Column(SAEnum(UserRole, name="userrole")),
    )
    department: str | None = Field(default=None, max_length=100)
    job_title: str | None = Field(default=None, max_length=100)

    created_at: datetime = Field(
        default_factory=utc_now,
        sa_column=Column(DateTime(timezone=True)),
    )
    updated_at: datetime = Field(
        default_factory=utc_now,
        sa_column=Column(DateTime(timezone=True)),
    )

    # ── Relationships ─────────────────────────────────────────────
    # Declared here, back-populated in child module models
    # onboarding_sessions: list["OnboardingSession"] = Relationship(back_populates="user")
