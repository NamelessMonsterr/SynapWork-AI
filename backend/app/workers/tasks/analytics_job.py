"""
app/workers/tasks/analytics_job.py
────────────────────────────────────
Scheduled background task: refresh analytics snapshots.
Runs every 6 hours (configured in workers/queue.py cron_jobs).
Aggregates workflow + evaluation data into analytics tables.
Privacy enforcement: cohort check in analytics.crud.upsert_metric_point().
"""

from app.core.logging import logger


async def refresh_analytics_snapshots(ctx: dict) -> dict:  # type: ignore[type-arg]
    """
    Recompute and persist analytics snapshots for all scopes.
    Phase 1: scaffold only.
    Phase 2: queries workflow + evaluation data, computes metrics,
             saves via analytics.crud (with cohort enforcement).
    """
    logger.info("analytics_job.started")

    # Phase 2 implementation plan:
    # 1. Get distinct team_ids and departments from workflow/user tables
    # 2. For each scope:
    #    a. Count cohort_size
    #    b. Skip if cohort_size < ANALYTICS_MIN_COHORT_SIZE
    #    c. Compute: velocity, cycle_time, blocked_rate, completion_rate
    #    d. Compute: avg_eval_score, eval_participation_rate
    #    e. Compute: onboarding_completion_rate, avg_readiness_score
    #    f. Save via analytics.crud.save_snapshot()
    # 3. Compute org-level aggregation as well

    logger.info("analytics_job.complete")
    return {"status": "complete", "scopes_refreshed": 0}
