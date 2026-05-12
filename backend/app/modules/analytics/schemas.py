"""
app/modules/analytics/schemas.py
Pydantic schemas for analytics API responses.
All responses include privacy metadata so the UI can display the PrivacyBadge.
"""

import uuid
from datetime import datetime

from sqlmodel import SQLModel

from app.modules.analytics.models import MetricType, SnapshotScope


# ── Privacy Metadata ──────────────────────────────────────────────

class PrivacyMeta(SQLModel):
    """
    Included in every analytics response.
    Frontend PrivacyBadge component displays this to the user.
    """
    cohort_size: int
    min_cohort_required: int
    is_suppressed: bool  # True if cohort_size < min_cohort_required
    scope: SnapshotScope
    scope_id: str


# ── Trend Point (for charts) ──────────────────────────────────────

class TrendPoint(SQLModel):
    recorded_at: datetime
    value: float
    cohort_size: int


# ── Org Health Score ──────────────────────────────────────────────

class OrgHealthScore(SQLModel):
    """Composite health score for the whole org or a department."""
    score: float  # 0.0 - 1.0
    label: str    # "Healthy", "Needs Attention", "At Risk"
    breakdown: dict[str, float]  # e.g., {"velocity": 0.8, "eval_participation": 0.6}
    privacy: PrivacyMeta
    computed_at: datetime


# ── Metric Card ───────────────────────────────────────────────────

class MetricCard(SQLModel):
    metric_type: MetricType
    current_value: float
    previous_value: float | None
    delta_pct: float | None  # % change from previous period
    trend: list[TrendPoint]
    privacy: PrivacyMeta


# ── Team Analytics ────────────────────────────────────────────────

class TeamAnalytics(SQLModel):
    team_id: str
    metrics: list[MetricCard]
    privacy: PrivacyMeta


# ── Analytics Query Params ────────────────────────────────────────

class AnalyticsQuery(SQLModel):
    scope: SnapshotScope = SnapshotScope.ORG
    scope_id: str = "org"
    metric_types: list[MetricType] | None = None
    period_days: int = 30  # How many days back to compute
