"""
app/core/db.py
──────────────
SQLAlchemy engine + session factory.
All modules import SessionDep from app.api.deps — never use engine directly
in route code. The engine is only used here and in Alembic env.py.
"""

from sqlmodel import Session, SQLModel, create_engine, select

from app.core.config import settings

# ── Engine ────────────────────────────────────────────────────────
# pool_pre_ping=True: validates connections before use (avoids stale conn errors)
engine = create_engine(
    str(settings.SQLALCHEMY_DATABASE_URI),
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
    connect_args={"connect_timeout": 5},
)


def init_db(session: Session) -> None:
    """
    Seed the database with initial data.
    Called by initial_data.py during prestart.

    Tables are created via Alembic migrations (not SQLModel.metadata.create_all).
    This function only seeds data, not schema.
    """
    # Import here to ensure all models are registered before any query.
    # Each module's models.py must be imported for SQLModel to know about them.
    from app.modules.users.models import User  # noqa: F401
    from app.modules.users.schemas import UserCreate
    from app.modules.users import crud as users_crud

    user = session.exec(
        select(User).where(User.email == settings.FIRST_SUPERUSER)
    ).first()

    if not user:
        user_in = UserCreate(
            email=settings.FIRST_SUPERUSER,
            password=settings.FIRST_SUPERUSER_PASSWORD,
            full_name="SynapWork Admin",
            is_superuser=True,
        )
        users_crud.create_user(session=session, user_create=user_in)
