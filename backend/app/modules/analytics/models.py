"""
app/modules/analytics/models.py
Removed AnalyticsSnapshot and AggregatedMetric tables.
Analytics are now computed on-the-fly from workflow/evaluation data.
Only enum types kept for response schemas.
"""

from enum import Enum


class SnapshotScope(str, Enum):
    ORG = "org"
    DEPARTMENT = "department"
    TEAM = "team"


class MetricType(str, Enum):
    VELOCITY = "velocity"
    COMPLETION_RATE = "completion_rate"
    BLOCKED_RATE = "blocked_rate"
    AVG_EVAL_SCORE = "avg_eval_score"
    EVAL_PARTICIPATION_RATE = "eval_participation_rate"
    BIAS_RISK_COUNT = "bias_risk_count"
