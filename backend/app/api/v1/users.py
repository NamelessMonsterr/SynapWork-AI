"""
app/api/v1/users.py
────────────────────
User management routes (admin CRUD + self-update).
"""

import uuid

from fastapi import APIRouter, HTTPException, status

from app.api.deps import CurrentUser, SessionDep, SuperuserDep
from app.modules.users import crud as users_crud
from app.modules.users import service as users_service
from app.modules.users.schemas import (
    Message,
    UpdatePassword,
    UserCreate,
    UserPublic,
    UserUpdate,
    UserUpdateMe,
    UsersPublic,
)

router = APIRouter(prefix="/users", tags=["users"])


# ── Self-management ────────────────────────────────────────────────

@router.patch("/me", response_model=UserPublic)
def update_me(
    session: SessionDep,
    current_user: CurrentUser,
    user_in: UserUpdateMe,
) -> UserPublic:
    """Update the current user's own profile (name, email, job_title only)."""
    if user_in.email:
        existing = users_crud.get_user_by_email(session=session, email=user_in.email)
        if existing and existing.id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already in use.",
            )
    updated = users_crud.update_user(
        session=session,
        db_user=current_user,
        user_in=UserUpdate(**user_in.model_dump(exclude_unset=True)),
    )
    return UserPublic.model_validate(updated)


@router.patch("/me/password", response_model=Message)
def change_my_password(
    session: SessionDep,
    current_user: CurrentUser,
    body: UpdatePassword,
) -> Message:
    """Change own password after verifying current password."""
    from app.core.security import verify_password
    valid, _ = verify_password(body.current_password, current_user.hashed_password)
    if not valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect.",
        )
    users_crud.update_user(
        session=session,
        db_user=current_user,
        user_in=UserUpdate(password=body.new_password),
    )
    return Message(message="Password changed successfully.")


# ── Admin CRUD ────────────────────────────────────────────────────

@router.get("/", response_model=UsersPublic)
def list_users(
    session: SessionDep,
    _: SuperuserDep,
    skip: int = 0,
    limit: int = 100,
) -> UsersPublic:
    """List all users. Superuser only."""
    users, count = users_crud.get_users(session=session, skip=skip, limit=limit)
    return UsersPublic(
        data=[UserPublic.model_validate(u) for u in users],
        count=count,
    )


@router.post("/", response_model=UserPublic, status_code=status.HTTP_201_CREATED)
def create_user(
    session: SessionDep,
    _: SuperuserDep,
    user_in: UserCreate,
) -> UserPublic:
    """Create a new user with explicit role assignment. Superuser only."""
    user = users_service.create_user_by_admin(session=session, user_in=user_in)
    return UserPublic.model_validate(user)


@router.get("/{user_id}", response_model=UserPublic)
def get_user(
    user_id: uuid.UUID,
    session: SessionDep,
    _: SuperuserDep,
) -> UserPublic:
    """Get a user by ID. Superuser only."""
    user = users_crud.get_user(session=session, user_id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")
    return UserPublic.model_validate(user)


@router.patch("/{user_id}", response_model=UserPublic)
def update_user(
    user_id: uuid.UUID,
    session: SessionDep,
    current_user: SuperuserDep,
    user_in: UserUpdate,
) -> UserPublic:
    """Update any user. Superuser only."""
    db_user = users_crud.get_user(session=session, user_id=user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found.")
    updated = users_crud.update_user(session=session, db_user=db_user, user_in=user_in)
    return UserPublic.model_validate(updated)


@router.delete("/{user_id}", response_model=Message)
def deactivate_user(
    user_id: uuid.UUID,
    session: SessionDep,
    current_user: SuperuserDep,
) -> Message:
    """Deactivate (soft-delete) a user. Superuser only."""
    users_service.deactivate_user(
        session=session, user_id=user_id, current_user=current_user
    )
    return Message(message="User deactivated.")
