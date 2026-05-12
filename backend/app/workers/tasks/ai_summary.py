"""
app/workers/tasks/ai_summary.py
────────────────────────────────
Background task: generate AI workflow summary using configured provider.
Phase 1: scaffold. Phase 2: calls AI provider via services/ai/factory.py.
"""

from app.core.logging import logger


async def generate_workflow_summary(ctx: dict, workflow_id: str) -> dict:  # type: ignore[type-arg]
    """
    Generate an AI summary for a workflow's current state.
    Phase 2: calls AI provider with workflow_insight.j2 prompt template.
    """
    logger.info(f"ai_summary.started workflow_id={workflow_id}")
    # Phase 2: load workflow + events, call AI provider, store summary
    logger.info(f"ai_summary.complete workflow_id={workflow_id}")
    return {"status": "complete", "workflow_id": workflow_id}
