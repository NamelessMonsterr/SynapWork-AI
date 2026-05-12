"""
app/api/v1/auth.py
───────────────────
Authentication routes: login, password recovery, password reset, signup.
Routes are thin — delegate to users.service for all business logic.
"""

from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Body, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from app.api.deps import CurrentUser, SessionDep
from app.core.config import settings
from app.core.security import (
    create_access_token,
    create_password_reset_token,
    get_password_hash,
    verify_password_reset_token,
)
from app.modules.users import crud as users_crud
from app.modules.users import service as users_service
from app.modules.users.schemas import (
    Message,
    NewPassword,
    Token,
    UserPublic,
    UserRegister,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=Token)
def login(
    session: SessionDep,
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
) -> Token:
    """
    OAuth2-compatible login endpoint.
    Returns JWT access token on success.
    """
    user, token = users_service.login_user(
        session=session,
        email=form_data.username,
        password=form_data.password,
    )
    return Token(access_token=token)


@router.post("/signup", response_model=UserPublic, status_code=status.HTTP_201_CREATED)
def signup(session: SessionDep, user_in: UserRegister) -> UserPublic:
    """Public self-registration. Assigns EMPLOYEE role by default."""
    user = users_service.register_user(session=session, user_in=user_in)
    return UserPublic.model_validate(user)


@router.post("/password-recovery/{email}", response_model=Message)
def recover_password(email: str, session: SessionDep) -> Message:
    """
    Initiate password recovery.
    Always returns 200 to prevent email enumeration.
    In production: send the token via email.
    """
    token = users_service.initiate_password_reset(session=session, email=email)
    if token and settings.ENVIRONMENT == "local":
        # In local dev, return token directly for testing
        return Message(message=f"[DEV ONLY] Reset token: {token}")
    return Message(message="If that email exists, a reset link has been sent.")


@router.post("/reset-password", response_model=Message)
def reset_password(session: SessionDep, body: NewPassword) -> Message:
    """Apply a new password using the reset token from the recovery email."""
    email = verify_password_reset_token(token=body.token)
    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token.",
        )
    user = users_crud.get_user_by_email(session=session, email=email)
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found or inactive.",
        )
    from app.modules.users.schemas import UserUpdate
    users_crud.update_user(
        session=session,
        db_user=user,
        user_in=UserUpdate(password=body.new_password),
    )
    return Message(message="Password updated successfully.")


@router.get("/me", response_model=UserPublic)
def get_me(current_user: CurrentUser) -> UserPublic:
    """Return the currently authenticated user's profile."""
    return UserPublic.model_validate(current_user)
