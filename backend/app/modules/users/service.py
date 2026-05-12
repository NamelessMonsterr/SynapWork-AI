"""
app/modules/users/service.py
─────────────────────────────
Business logic for user management.
Routes call service functions; service functions call crud functions.
This layer is where "can I do this?" questions are answered.
"""

import uuid
from datetime import timedelta

from fastapi import HTTPException, status
from sqlmodel import Session

from app.core.config import settings
from app.core.security import create_access_token, create_password_reset_token
from app.modules.users import crud
from app.modules.users.models import User
from app.modules.users.schemas import UserCreate, UserRegister, UserUpdate


def register_user(*, session: Session, user_in: UserRegister) -> User:
    """
    Public self-registration.
    Blocks if email already exists.
    Forces role=EMPLOYEE (no privilege escalation via self-registration).
    """
    existing = crud.get_user_by_email(session=session, email=user_in.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email already exists.",
        )
    user_create = UserCreate(
        email=user_in.email,
        password=user_in.password,
        full_name=user_in.full_name,
    )
    return crud.create_user(session=session, user_create=user_create)


def create_user_by_admin(*, session: Session, user_in: UserCreate) -> User:
    """Admin-initiated user creation. Allows setting role + department."""
    existing = crud.get_user_by_email(session=session, email=user_in.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email already exists.",
        )
    return crud.create_user(session=session, user_create=user_in)


def deactivate_user(*, session: Session, user_id: uuid.UUID, current_user: User) -> User:
    """Deactivate a user account. Superusers cannot deactivate themselves."""
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot deactivate your own account.",
        )
    user = crud.get_user(session=session, user_id=user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    update = UserUpdate(is_active=False)
    return crud.update_user(session=session, db_user=user, user_in=update)


def login_user(
    *, session: Session, email: str, password: str
) -> tuple[User, str]:
    """
    Authenticate and return (user, access_token).
    Raises 401 for invalid credentials, 400 for inactive account.
    """
    user = crud.authenticate(session=session, email=email, password=password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This account has been deactivated.",
        )
    token = create_access_token(
        subject=str(user.id),
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
        extra_claims={"email": user.email, "role": user.role.value},
    )
    return user, token


def initiate_password_reset(*, session: Session, email: str) -> str | None:
    """
    Generate a password reset token if the email exists.
    Always returns success-like response to prevent email enumeration.
    Returns token internally; caller is responsible for emailing it.
    """
    user = crud.get_user_by_email(session=session, email=email)
    if not user or not user.is_active:
        return None  # Caller should still respond with 200
    return create_password_reset_token(email=email)
