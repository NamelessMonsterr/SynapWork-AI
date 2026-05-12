"""
app/modules/analytics/crud.py
Data-access layer for analytics — aggregation queries.
All queries aggregate by scope (team/dept/org). Never return individual rows.
"""

import uuid
from datetime import datetime, timedelta, timezone

from sqlmodel import Session, col, func, select

from app.core.config import settings
from app.modules.analytics.models import (
    AggregatedMetric,
    AnalyticsSnapshot,
    MetricType,
    SnapshotScope,
)


def get_metric_trend(
    *,
    session: Session,
    metric_type: MetricType,
    scope: SnapshotScope,
    scope_id: str,
    period_days: int = 30,
) -> list[AggregatedMetric]:
    """
    Return time-series data points for a metric, filtered by scope.
    Suppresses any points where cohort_size < ANALYTICS_MIN_COHORT_SIZE.
    """
    since = datetime.now(timezone.utc) - timedelta(days=period_days)
    return list(
        session.exec(
            select(AggregatedMetric)
            .where(
                AggregatedMetric.metric_type == metric_type,
                AggregatedMetric.scope == scope,
                AggregatedMetric.scope_id == scope_id,
                AggregatedMetric.recorded_at >= since,
                # Privacy enforcement: suppress small cohorts
                AggregatedMetric.cohort_size >= settings.ANALYTICS_MIN_COHORT_SIZE,
            )
            .order_by(col(AggregatedMetric.recorded_at).asc())
        ).all()
    )


def get_latest_snapshot(
    *,
    session: Session,
    scope: SnapshotScope,
    scope_id: str,
) -> AnalyticsSnapshot | None:
    """Return the most recent snapshot for a given scope, or None if cohort too small."""
    snapshot = session.exec(
        select(AnalyticsSnapshot)
        .where(
            AnalyticsSnapshot.scope == scope,
            AnalyticsSnapshot.scope_id == scope_id,
            AnalyticsSnapshot.cohort_size >= settings.ANALYTICS_MIN_COHORT_SIZE,
        )
        .order_by(col(AnalyticsSnapshot.computed_at).desc())
    ).first()
    return snapshot


def upsert_metric_point(
    *,
    session: Session,
    metric_type: MetricType,
    scope: SnapshotScope,
    scope_id: str,
    value: float,
    cohort_size: int,
) -> AggregatedMetric | None:
    """
    Insert a new aggregated metric point.
    Returns None (and does NOT insert) if cohort_size < minimum.
    This is the PRIMARY privacy enforcement point.
    """
    if cohort_size < settings.ANALYTICS_MIN_COHORT_SIZE:
        return None  # Silently suppress — do not raise; this is expected behavior
    point = AggregatedMetric(
        metric_type=metric_type,
        scope=scope,
        scope_id=scope_id,
        value=value,
        cohort_size=cohort_size,
    )
    session.add(point)
    session.commit()
    session.refresh(point)
    return point


def save_snapshot(
    *,
    session: Session,
    scope: SnapshotScope,
    scope_id: str,
    cohort_size: int,
    metrics_json: str,
    period_start: datetime,
    period_end: datetime,
) -> AnalyticsSnapshot | None:
    """Save a full metrics snapshot. Returns None if cohort too small."""
    if cohort_size < settings.ANALYTICS_MIN_COHORT_SIZE:
        return None
    snapshot = AnalyticsSnapshot(
        scope=scope,
        scope_id=scope_id,
        cohort_size=cohort_size,
        metrics_json=metrics_json,
        period_start=period_start,
        period_end=period_end,
    )
    session.add(snapshot)
    session.commit()
    session.refresh(snapshot)
    return snapshot
