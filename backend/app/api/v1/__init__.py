"""
app/api/v1/__init__.py
Exports the v1 api_router used by main.py.
To add a new module: import its router and call api_router.include_router().
"""

from fastapi import APIRouter

from app.api.v1 import analytics, auth, evaluations, notifications, onboarding, users, utils
from app.api.v1 import workflows, documents, projects

api_router = APIRouter()

# ── Core ──────────────────────────────────────────────────────────
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(utils.router)

# ── Modules ───────────────────────────────────────────────────────
api_router.include_router(onboarding.router)
api_router.include_router(workflows.router)
api_router.include_router(evaluations.router)
api_router.include_router(analytics.router)
api_router.include_router(notifications.router)

# ── New Modules ───────────────────────────────────────────────────
api_router.include_router(documents.router)
api_router.include_router(projects.router)
