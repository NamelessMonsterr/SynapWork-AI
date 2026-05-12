"""
app/services/recommendation/engine.py
────────────────────────────────────────
Rule-based project-fit recommendation engine.

Score = weighted overlap between:
  - Employee skill tags (from onboarding)
  - Employee evaluation criterion scores (from evaluations)
  - Project required_skills

No ML models. Pure rule-based. Explainable and fast.

Fit score = 0.0 → 1.0 (multiplied by 100 for display).
"""

from __future__ import annotations

import json
import logging

logger = logging.getLogger(__name__)

# Criterion → domain skill mapping
# Maps evaluation criterion names to skill domains they indicate strength in
CRITERION_DOMAIN_MAP: dict[str, list[str]] = {
    "Delivery Quality":       ["python", "fastapi", "django", "backend", "api", "quality"],
    "On-Time Delivery":       ["project management", "agile", "scrum", "delivery"],
    "Collaboration":          ["teamwork", "communication", "collaboration", "leadership"],
    "Initiative & Ownership": ["ownership", "initiative", "problem solving", "innovation"],
    "Learning & Growth":      ["learning", "adaptability", "growth", "new technologies"],
}

# Skills that indicate backend vs frontend vs data domains
BACKEND_SKILLS  = {"python", "fastapi", "django", "flask", "node", "java", "sql", "postgresql", "api", "backend"}
FRONTEND_SKILLS = {"react", "vue", "angular", "typescript", "javascript", "css", "html", "ui", "frontend"}
DATA_SKILLS     = {"pandas", "numpy", "ml", "machine learning", "data", "analytics", "power bi", "tableau"}
CLOUD_SKILLS    = {"aws", "azure", "gcp", "docker", "kubernetes", "devops", "cloud", "terraform"}


def _normalize(skills: list[str]) -> set[str]:
    return {s.strip().lower() for s in skills if s.strip()}


def compute_fit_score(
    project_skills: list[str],
    employee_skills: list[str],
    eval_scores: dict[str, float],   # {criterion_name: score 0.0-1.0}
) -> dict:
    """
    Returns: {
        fit_score: float,          # 0.0 – 1.0
        strengths: list[str],      # matched skills
        gaps: list[str],           # missing skills
        skill_overlap_score: float,
        eval_boost_score: float,
    }
    """
    proj_set = _normalize(project_skills)
    emp_set  = _normalize(employee_skills)

    if not proj_set:
        return {"fit_score": 0.5, "strengths": list(emp_set)[:3], "gaps": [], "skill_overlap_score": 0.5, "eval_boost_score": 0.5}

    # ── Skill overlap ─────────────────────────────────────────────
    matched = proj_set & emp_set
    skill_overlap = len(matched) / len(proj_set)

    # ── Evaluation boost ─────────────────────────────────────────
    # Check which criteria are relevant to this project's skill domain
    eval_boost = 0.0
    relevant_criteria = []
    for criterion, domains in CRITERION_DOMAIN_MAP.items():
        domain_set = set(domains)
        if domain_set & proj_set:   # domain overlaps with project skills
            score = eval_scores.get(criterion, 0.5)
            eval_boost += score
            relevant_criteria.append((criterion, score))

    if relevant_criteria:
        eval_boost = eval_boost / len(relevant_criteria)
    else:
        eval_boost = sum(eval_scores.values()) / max(len(eval_scores), 1)

    # ── Combined score (60% skill, 40% eval) ──────────────────────
    fit_score = round((skill_overlap * 0.60) + (eval_boost * 0.40), 3)
    fit_score = max(0.0, min(1.0, fit_score))

    gaps = sorted(proj_set - emp_set)[:5]           # top 5 missing skills
    strengths = sorted(matched)[:5]                  # top 5 matched skills

    return {
        "fit_score": fit_score,
        "strengths": strengths,
        "gaps": gaps,
        "skill_overlap_score": round(skill_overlap, 3),
        "eval_boost_score": round(eval_boost, 3),
    }


def generate_recommendation_rationale(
    employee_name: str,
    project_name: str,
    fit_score: float,
    strengths: list[str],
    gaps: list[str],
) -> str:
    """Generate AI rationale using Groq, with template fallback."""
    fallback = _template_rationale(employee_name, project_name, fit_score, strengths, gaps)

    try:
        from app.core.config import settings
        if not settings.GROQ_API_KEY or settings.GROQ_API_KEY.startswith("your-"):
            return fallback

        from groq import Groq
        client = Groq(api_key=settings.GROQ_API_KEY)
        strengths_str = ", ".join(strengths) or "general skills"
        gaps_str = ", ".join(gaps) or "none identified"

        resp = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a talent allocation AI. Write a 2-sentence professional rationale "
                        "for recommending an employee to a project. Be specific about strengths and gaps. "
                        "No greetings, no sign-offs."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Employee: {employee_name}\nProject: {project_name}\n"
                        f"Fit score: {int(fit_score * 100)}%\n"
                        f"Matched skills: {strengths_str}\nSkill gaps: {gaps_str}\n\n"
                        "Write the recommendation rationale:"
                    ),
                },
            ],
            max_tokens=150,
            temperature=0.4,
        )
        return resp.choices[0].message.content.strip()
    except Exception as exc:
        logger.warning(f"Groq rationale generation failed: {exc}")
        return fallback


def _template_rationale(
    employee_name: str,
    project_name: str,
    fit_score: float,
    strengths: list[str],
    gaps: list[str],
) -> str:
    strength_str = ", ".join(strengths[:3]) if strengths else "broad technical skills"
    pct = int(fit_score * 100)
    if pct >= 75:
        quality = "excellent"
    elif pct >= 50:
        quality = "good"
    else:
        quality = "partial"

    result = (
        f"{employee_name} is a {quality} fit for {project_name} ({pct}% match) "
        f"based on demonstrated strength in {strength_str}. "
    )
    if gaps:
        result += f"Skill development recommended in: {', '.join(gaps[:3])}."
    else:
        result += "No critical skill gaps identified."
    return result
