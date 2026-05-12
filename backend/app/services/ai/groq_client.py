"""
app/services/ai/groq_client.py
AI explanation generator with template fallback.
Falls back to rule-based explanation when GROQ_API_KEY is not set.
"""

from __future__ import annotations

import statistics
from datetime import datetime, timedelta, timezone

from app.core.config import settings

_PROBE_TTL = timedelta(seconds=60)
_last_probe_at: datetime | None = None
_last_probe_result: tuple[bool, str] | None = None


def probe_groq_availability() -> tuple[bool, str]:
    global _last_probe_at, _last_probe_result

    now = datetime.now(timezone.utc)
    if (
        _last_probe_at is not None
        and _last_probe_result is not None
        and now - _last_probe_at < _PROBE_TTL
    ):
        return _last_probe_result

    if not settings.GROQ_API_KEY or settings.GROQ_API_KEY.startswith("your-"):
        result = (False, "Groq API key is missing or placeholder.")
    else:
        try:
            from groq import Groq

            client = Groq(api_key=settings.GROQ_API_KEY)
            client.chat.completions.create(
                model=settings.GROQ_MODEL,
                messages=[{"role": "user", "content": "ping"}],
                max_tokens=1,
                temperature=0,
            )
            result = (True, "Groq AI provider responded successfully.")
        except Exception as exc:
            result = (False, f"Groq probe failed: {exc}")

    _last_probe_at = now
    _last_probe_result = result
    return result


def _bias_risk_from_scores(scores: list[float]) -> str:
    """
    Rule-based bias risk: uses score variance.
    High variance = scores differ wildly = potential rater bias.
    """
    if len(scores) < 2:
        return "low"
    std = statistics.stdev(scores)
    if std > 0.25:
        return "high"
    if std > 0.12:
        return "medium"
    return "low"


def generate_eval_explanation(
    overall_score: float,
    bias_risk: str,
    top_criteria: list[dict],  # [{"name": str, "score": float, "contribution_pct": float}]
) -> str:
    """
    Generate a 2-3 sentence plain-language evaluation explanation.
    Tries Groq first; falls back to template if key not configured.
    """
    sorted_c = sorted(top_criteria, key=lambda x: x["contribution_pct"], reverse=True)
    strongest = sorted_c[0] if sorted_c else None
    weakest = sorted_c[-1] if len(sorted_c) > 1 else None

    score_label = "strong" if overall_score >= 0.75 else "developing" if overall_score >= 0.5 else "needs attention"
    template = f"This evaluation shows {score_label} performance with an overall score of {overall_score:.0%}. "
    if strongest:
        template += f"{strongest['name']} was the top contributor at {strongest['score']:.0%}, driving {strongest['contribution_pct']:.0%} of the final score. "
    if weakest and weakest != strongest:
        template += f"The biggest growth opportunity is {weakest['name']} ({weakest['score']:.0%}). "
    template += f"Bias risk is assessed as {bias_risk.upper()} based on score consistency across criteria."

    if not settings.GROQ_API_KEY or settings.GROQ_API_KEY.startswith("your-"):
        return template

    try:
        from groq import Groq
        client = Groq(api_key=settings.GROQ_API_KEY)
        criteria_text = "\n".join(
            f"- {c['name']}: {c['score']:.0%} (weight contribution: {c['contribution_pct']:.0%})"
            for c in sorted_c[:5]
        )
        resp = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an HR analytics AI. Write a 2-3 sentence professional, factual "
                        "performance evaluation summary. Be constructive. Never mention names or demographics. "
                        "Focus on observable patterns. Be concise."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Overall score: {overall_score:.0%}\nBias risk: {bias_risk}\n\n"
                        f"Criterion breakdown:\n{criteria_text}\n\n"
                        "Generate a 2-3 sentence explanation of what drove this score."
                    ),
                },
            ],
            max_tokens=180,
            temperature=0.3,
        )
        return resp.choices[0].message.content.strip()
    except Exception:
        return template
