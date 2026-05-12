"""
app/core/security.py
─────────────────────
JWT token creation/decoding + password hashing.
Uses Argon2 via pwdlib.
Constant-time password verification prevents timing attacks.
"""

from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher

from app.core.config import settings

# ── Password Hasher ───────────────────────────────────────────────
# Argon2 is the single runtime hasher and matches the declared dependency set.
pwd_context = PasswordHash(hashers=[Argon2Hasher()])

ALGORITHM = "HS256"


# ── JWT ───────────────────────────────────────────────────────────

def create_access_token(
    subject: str | Any,
    expires_delta: timedelta,
    extra_claims: dict[str, Any] | None = None,
) -> str:
    """Create a signed JWT access token."""
    expire = datetime.now(timezone.utc) + expires_delta
    to_encode = {"exp": expire, "sub": str(subject)}
    if extra_claims:
        to_encode.update(extra_claims)
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=ALGORITHM)


def create_password_reset_token(email: str) -> str:
    """Create a short-lived token for password reset emails."""
    delta = timedelta(hours=settings.EMAIL_RESET_TOKEN_EXPIRE_HOURS)
    return create_access_token(subject=email, expires_delta=delta)


def verify_password_reset_token(token: str) -> str | None:
    """Decode password reset token. Returns email or None if invalid/expired."""
    try:
        decoded = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
        return str(decoded["sub"])
    except jwt.InvalidTokenError:
        return None


# ── Password Hashing ──────────────────────────────────────────────

def get_password_hash(password: str) -> str:
    """Hash a plaintext password using Argon2."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> tuple[bool, str | None]:
    """
    Verify password and return (is_valid, updated_hash_or_None).
    updated_hash is returned when the hasher decides the stored hash
    should be rehashed (e.g., parameters changed) — caller should update DB.
    """
    valid, updated_hash = pwd_context.verify_and_update(plain_password, hashed_password)
    return valid, updated_hash
