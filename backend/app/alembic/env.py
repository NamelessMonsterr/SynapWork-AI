"""app/alembic/env.py — updated to reflect removed tables."""

from logging.config import fileConfig
from alembic import context
from sqlalchemy import engine_from_config, pool
from sqlmodel import SQLModel

# Import ALL tables that should be managed by Alembic
from app.modules.users.models import User  # noqa: F401
from app.modules.onboarding.models import OnboardingSession, OnboardingStep, SkillAssessment  # noqa: F401
from app.modules.workflows.models import Workflow, Task, WorkflowEvent, TeamVelocitySnapshot  # noqa: F401
from app.modules.evaluations.models import EvalCycle, EvalCriterion, Evaluation, EvalCriterionScore  # noqa: F401
from app.modules.documents.models import Document  # noqa: F401
from app.modules.projects.models import Project, ProjectRecommendation  # noqa: F401
# NOTE: AnalyticsSnapshot, AggregatedMetric, ShapFeatureScore removed — computed on-the-fly

from app.core.config import settings

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

config.set_main_option("sqlalchemy.url", str(settings.SQLALCHEMY_DATABASE_URI))
target_metadata = SQLModel.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(url=url, target_metadata=target_metadata, literal_binds=True, compare_type=True)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata, compare_type=True)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
