"""
app/services/verification/engine.py
──────────────────────────────────────
Cross-document verification engine.
Detects name mismatches, date inconsistencies, missing critical documents.
Uses Groq to generate an HR-readable narrative summary.
No external API required — rule engine runs without Groq, summary falls back to template.
"""

from __future__ import annotations

import json
import logging

logger = logging.getLogger(__name__)

# Documents required before HR can approve onboarding
REQUIRED_DOC_TYPES = {"aadhaar", "pan", "degree"}

# Name fields per document type — used for consistency checks
NAME_FIELDS: dict[str, str] = {
    "aadhaar":           "full_name",
    "pan":               "full_name",
    "degree":            "full_name",
    "resume":            "full_name",
    "experience_letter": "employee_name",
    "offer_letter":      "candidate_name",
    "certification":     "holder_name",
}


def _get_name(extracted: dict, doc_type: str) -> str | None:
    field = NAME_FIELDS.get(doc_type)
    if not field:
        return None
    return (extracted.get(field) or "").strip().lower() or None


def run_verification(
    documents: list[dict],   # list of {document_type, extracted_data_json, filename}
) -> dict:
    """
    Run all verification checks.
    Returns {
        mismatch_alerts: list[str],
        missing_docs: list[str],
        fraud_signals: list[str],
        overall_risk: "low" | "medium" | "high",
    }
    """
    alerts: list[str] = []
    fraud_signals: list[str] = []

    # Parse extraction results
    doc_map: dict[str, dict] = {}
    for doc in documents:
        dtype = doc["document_type"]
        try:
            extracted = json.loads(doc.get("extracted_data_json") or "{}")
        except Exception:
            extracted = {}
        doc_map[dtype] = extracted

    # ── 1. Name consistency check ──────────────────────────────────
    names: dict[str, str] = {}
    for dtype, extracted in doc_map.items():
        name = _get_name(extracted, dtype)
        if name:
            names[dtype] = name

    unique_names = set(names.values())
    if len(unique_names) > 1:
        names_list = ", ".join(f"{k}: '{v}'" for k, v in names.items())
        alerts.append(f"⚠ Name mismatch across documents — {names_list}")

    # ── 2. Date of birth consistency ──────────────────────────────
    dobs: dict[str, str] = {}
    for dtype, extracted in doc_map.items():
        dob = (extracted.get("dob") or "").strip()
        if dob:
            dobs[dtype] = dob
    if len(set(dobs.values())) > 1:
        dob_list = ", ".join(f"{k}: '{v}'" for k, v in dobs.items())
        alerts.append(f"⚠ Date of birth mismatch — {dob_list}")

    # ── 3. Missing critical documents ─────────────────────────────
    uploaded_types = set(doc_map.keys())
    missing = REQUIRED_DOC_TYPES - uploaded_types
    missing_list = [m.replace("_", " ").title() for m in sorted(missing)]

    # ── 4. Experience timeline sanity ─────────────────────────────
    if "experience_letter" in doc_map and "degree" in doc_map:
        try:
            grad_year = int(doc_map["degree"].get("graduation_year") or 0)
            start_date = doc_map["experience_letter"].get("start_date") or ""
            if start_date and grad_year:
                exp_year = int(start_date[:4])
                if exp_year < grad_year:
                    fraud_signals.append(
                        f"⚠ Experience letter start ({exp_year}) is before graduation ({grad_year}) — timeline impossible"
                    )
        except Exception:
            pass

    # ── 5. Aadhaar number format check ────────────────────────────
    if "aadhaar" in doc_map:
        aadhaar_num = str(doc_map["aadhaar"].get("aadhaar_number") or "")
        if aadhaar_num and not any(c.isdigit() or c in "X-" for c in aadhaar_num):
            fraud_signals.append("⚠ Aadhaar number format appears invalid")

    # ── Overall risk ──────────────────────────────────────────────
    total_issues = len(alerts) + len(fraud_signals) + len(missing_list)
    if total_issues == 0:
        overall_risk = "low"
    elif total_issues <= 2:
        overall_risk = "medium"
    else:
        overall_risk = "high"

    return {
        "mismatch_alerts": alerts,
        "fraud_signals": fraud_signals,
        "missing_docs": missing_list,
        "overall_risk": overall_risk,
    }


def generate_hr_narrative(
    employee_name: str,
    verification_result: dict,
) -> str:
    """
    Generate an HR-readable summary using Groq.
    Falls back to a template string if Groq is unavailable.
    """
    alerts = verification_result.get("mismatch_alerts", [])
    fraud_signals = verification_result.get("fraud_signals", [])
    missing = verification_result.get("missing_docs", [])
    risk = verification_result.get("overall_risk", "medium")

    fallback = _template_narrative(employee_name, alerts, fraud_signals, missing, risk)

    try:
        from app.core.config import settings
        if not settings.GROQ_API_KEY or settings.GROQ_API_KEY.startswith("your-"):
            return fallback

        from groq import Groq
        client = Groq(api_key=settings.GROQ_API_KEY)
        issues = "\n".join(alerts + fraud_signals)
        missing_str = ", ".join(missing) if missing else "None"

        resp = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an HR verification assistant. Write a concise, professional "
                        "2-3 sentence summary of a candidate's document verification result. "
                        "Be factual and actionable. Do not add greetings or sign-offs."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Candidate: {employee_name}\n"
                        f"Risk level: {risk.upper()}\n"
                        f"Issues found:\n{issues or 'None'}\n"
                        f"Missing documents: {missing_str}\n\n"
                        "Write the HR verification summary:"
                    ),
                },
            ],
            max_tokens=200,
            temperature=0.3,
        )
        return resp.choices[0].message.content.strip()
    except Exception as exc:
        logger.warning(f"Groq narrative failed: {exc}")
        return fallback


def _template_narrative(
    name: str,
    alerts: list[str],
    fraud: list[str],
    missing: list[str],
    risk: str,
) -> str:
    if risk == "low":
        return (
            f"All submitted documents for {name} have been successfully verified with no issues detected. "
            "Name, date of birth, and experience timeline are consistent across all documents. "
            "Candidate is cleared for onboarding."
        )
    issues_summary = "; ".join(alerts + fraud) if (alerts or fraud) else "no critical issues"
    missing_summary = f"Missing: {', '.join(missing)}." if missing else ""
    return (
        f"Verification for {name} flagged a {risk.upper()} risk level. "
        f"Issues identified: {issues_summary}. {missing_summary} "
        "HR review is recommended before proceeding."
    )
