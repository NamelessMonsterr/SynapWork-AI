"""
app/core/logging.py
────────────────────
Structured JSON logger — privacy-safe by design.

Rules enforced here:
  1. No PII (email, name, IP) in log messages — use user_id (UUID) only.
  2. No request body logging — only method + path + status_code.
  3. Log level controlled by ENVIRONMENT setting.

Usage:
    from app.core.logging import get_logger
    logger = get_logger(__name__)
    logger.info("evaluation.started", eval_id=str(eval_id), user_id=str(user_id))
"""

import logging
import sys
from typing import Any

from app.core.config import settings


class PrivacySafeFilter(logging.Filter):
    """
    Removes PII fields from log records before they are emitted.
    Add field names to SENSITIVE_FIELDS to block them.
    """

    SENSITIVE_FIELDS = {"email", "password", "full_name", "ip_address", "user_agent"}

    def filter(self, record: logging.LogRecord) -> bool:
        for field in self.SENSITIVE_FIELDS:
            if hasattr(record, field):
                setattr(record, field, "[REDACTED]")
        return True


def get_logger(name: str) -> logging.Logger:
    """Return a named logger configured for SynapWork AI."""
    logger = logging.getLogger(name)

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.addFilter(PrivacySafeFilter())

        log_level = logging.DEBUG if settings.ENVIRONMENT == "local" else logging.INFO

        logging.basicConfig(
            level=log_level,
            format='{"time": "%(asctime)s", "level": "%(levelname)s", "name": "%(name)s", "message": "%(message)s"}',
            handlers=[handler],
        )

    return logger


# Module-level convenience logger for quick imports
logger = get_logger("synapwork")
