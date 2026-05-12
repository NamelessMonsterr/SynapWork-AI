"""
app/workers/tasks/eval_runner.py
──────────────────────────────────
Background task: run evaluation scoring pipeline.
Phase 1: computes weighted scores (already done synchronously on submit).
Phase 2: will run SHAP analysis + AI explanation generation.

Enqueue from route: await ctx["redis"].enqueue_job("run_evaluation_scoring", eval_id=str(eval.id))
"""

import uuid

from app.core.logging import logger


async def run_evaluation_scoring(ctx: dict, eval_id: str) -> dict:  # type: ignore[type-arg]
    """
    Async evaluation scoring pipeline.
    Phase 1: No-op (scoring done synchronously in submit endpoint).
    Phase 2: SHAP feature scoring + AI bias detection + explanation generation.
    """
    logger.info(f"eval_runner.started eval_id={eval_id}")

    # Phase 2 placeholder:
    # 1. Load evaluation from DB
    # 2. Load criterion scores
    # 3. Run SHAP-concept scoring engine
    # 4. Run AI bias detection
    # 5. Generate AI plain-language explanation
    # 6. Update evaluation record with results
    # 7. Notify evaluatee (optional)

    logger.info(f"eval_runner.complete eval_id={eval_id}")
    return {"status": "complete", "eval_id": eval_id}
