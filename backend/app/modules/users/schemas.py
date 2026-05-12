"""
app/modules/users/schemas.py
──────────────────────────────
Pydantic (non-table) schemas for user API I/O.

Convention:
  *Create   → incoming data for creating a record (includes password)
  *Update   → partial update payload (all fields optional)
  *Public   → safe response schema (never includes hashed_password)
  *Internal → internal service layer type (may include sensitive fields)
"""

import uuid
from datetime import datetime

from pydantic import EmailStr, field_validator
from sqlmodel import Field, SQLModel

from app.modules.users.models import UserRole


# ── Creation ──────────────────────────────────────────────────────

class UserCreate(SQLModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=255)
    role: UserRole = UserRole.EMPLOYEE
    department: str | None = Field(default=None, max_length=100)
    job_title: str | None = Field(default=None, max_length=100)
    is_superuser: bool = False

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v


class UserRegister(SQLModel):
    """Self-registration schema (no role elevation allowed)."""
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=255)


# ── Updates ───────────────────────────────────────────────────────

class UserUpdate(SQLModel):
    """Admin-level update (can change role, department)."""
    email: EmailStr | None = None
    full_name: str | None = Field(default=None, max_length=255)
    password: str | None = Field(default=None, min_length=8, max_length=128)
    role: UserRole | None = None
    department: str | None = Field(default=None, max_length=100)
    job_title: str | None = Field(default=None, max_length=100)
    is_active: bool | None = None


class UserUpdateMe(SQLModel):
    """Self-update schema — users can only change their own name/email."""
    full_name: str | None = Field(default=None, max_length=255)
    email: EmailStr | None = None
    job_title: str | None = Field(default=None, max_length=100)


class UpdatePassword(SQLModel):
    current_password: str = Field(min_length=8, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


# ── Responses ─────────────────────────────────────────────────────

class UserPublic(SQLModel):
    """Safe user representation returned by API. No password, no internal flags."""
    id: uuid.UUID
    email: EmailStr
    full_name: str | None
    role: UserRole
    department: str | None
    job_title: str | None
    is_active: bool
    is_superuser: bool
    created_at: datetime


class UsersPublic(SQLModel):
    data: list[UserPublic]
    count: int


# ── Token Schemas ─────────────────────────────────────────────────

class Token(SQLModel):
    access_token: str
    token_type: str = "bearer"


class TokenPayload(SQLModel):
    sub: str | None = None


class NewPassword(SQLModel):
    token: str
    new_password: str = Field(min_length=8, max_length=128)


# ── Generic ───────────────────────────────────────────────────────

class Message(SQLModel):
    message: str
