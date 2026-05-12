"""
app/workers/queue.py
─────────────────────
ARQ async worker configuration.

ARQ uses Redis as the task broker.
To run the worker: arq app.workers.queue.WorkerSettings

Adding a new task:
  1. Define the async function in app/workers/tasks/
  2. Import it here and add to WorkerSettings.functions
  3. Enqueue it from any route: await arq_pool.enqueue_job("function_name", args)
"""

from arq import cron
from arq.connections import RedisSettings

from app.core.config import settings
from app.workers.tasks.analytics_job import refresh_analytics_snapshots
from app.workers.tasks.eval_runner import run_evaluation_scoring
from app.workers.tasks.ai_summary import generate_workflow_summary


async def startup(ctx: dict) -> None:  # type: ignore[type-arg]
    """Called once when the worker process starts."""
    from app.core.logging import logger
    logger.info("ARQ worker starting up…")


async def shutdown(ctx: dict) -> None:  # type: ignore[type-arg]
    """Called once when the worker process shuts down."""
    from app.core.logging import logger
    logger.info("ARQ worker shutting down…")


class WorkerSettings:
    """
    ARQ worker configuration class.
    `arq` discovers this via: arq app.workers.queue.WorkerSettings
    """

    # Redis connection
    redis_settings = RedisSettings.from_dsn(settings.REDIS_URL)

    # Task functions registered with the worker
    functions = [
        run_evaluation_scoring,   # Triggered after evaluation submission
        refresh_analytics_snapshots,  # Scheduled — runs every 6 hours
        generate_workflow_summary,    # Triggered on demand from workflow routes
    ]

    # Scheduled tasks (cron-style)
    cron_jobs = [
        cron(refresh_analytics_snapshots, hour={0, 6, 12, 18}),  # Every 6 hours
    ]

    on_startup = startup
    on_shutdown = shutdown

    # Worker concurrency
    max_jobs = 10
    job_timeout = 300  # 5 min max per job
