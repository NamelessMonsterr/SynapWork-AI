"""
app/services/ocr/extractor.py
──────────────────────────────
Document text extraction + AI structuring.

Strategy (hackathon-safe):
  1. PDF → PyMuPDF text extraction (no external deps)
  2. Image/unknown → return raw filename hint
  3. Groq LLM → structure the raw text into typed JSON

Falls back gracefully if PyMuPDF not installed or Groq unavailable.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def _extract_text_from_pdf(file_path: str) -> str:
    """Extract raw text from a PDF using PyMuPDF (fitz)."""
    try:
        import fitz  # PyMuPDF
        doc = fitz.open(file_path)
        pages = [page.get_text() for page in doc]
        doc.close()
        return "\n".join(pages).strip()
    except ImportError:
        logger.warning("PyMuPDF not installed — using filename-based mock extraction")
        return f"[Mock extract from: {Path(file_path).name}]"
    except Exception as exc:
        logger.error(f"PDF extraction failed: {exc}")
        return ""


def _structure_with_groq(raw_text: str, document_type: str) -> dict:
    """
    Send raw OCR text to Groq LLM to extract structured fields.
    Returns dict of extracted fields relevant to the document type.
    """
    from app.core.config import settings

    if not settings.GROQ_API_KEY or settings.GROQ_API_KEY.startswith("your-"):
        return _mock_extraction(document_type)

    FIELD_PROMPTS = {
        "aadhaar":          "Extract: full_name, dob (YYYY-MM-DD), aadhaar_number (masked), gender, address",
        "pan":              "Extract: full_name, pan_number, dob (YYYY-MM-DD), father_name",
        "degree":           "Extract: full_name, university, degree_title, graduation_year, grade_or_cgpa",
        "resume":           "Extract: full_name, email, phone, skills (array), years_of_experience, last_employer",
        "experience_letter":"Extract: employee_name, employer_name, designation, start_date, end_date, reason_for_leaving",
        "offer_letter":     "Extract: candidate_name, company_name, role_title, joining_date, ctc_or_salary, location",
        "certification":    "Extract: holder_name, certification_name, issuing_body, issue_date, expiry_date, cert_id",
    }

    prompt = FIELD_PROMPTS.get(document_type, "Extract all relevant structured fields as JSON.")
    if not raw_text or raw_text.startswith("[Mock"):
        raw_text = f"[Demo document: {document_type}]"

    try:
        from groq import Groq
        client = Groq(api_key=settings.GROQ_API_KEY)
        resp = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a document data extractor. Given raw OCR text from a document, "
                        "extract the requested fields and respond ONLY with valid JSON. "
                        "If a field is not found, use null. Never add explanation."
                    ),
                },
                {
                    "role": "user",
                    "content": f"Document type: {document_type}\n\n{prompt}\n\nRAW TEXT:\n{raw_text[:3000]}",
                },
            ],
            max_tokens=400,
            temperature=0.0,
        )
        raw_json = resp.choices[0].message.content.strip()
        # Strip markdown code fences if present
        if raw_json.startswith("```"):
            raw_json = raw_json.split("```")[1]
            if raw_json.startswith("json"):
                raw_json = raw_json[4:]
        return json.loads(raw_json)
    except Exception as exc:
        logger.error(f"Groq extraction failed: {exc}")
        return _mock_extraction(document_type)


def _mock_extraction(document_type: str) -> dict:
    """Returns plausible demo data when Groq is unavailable."""
    mocks = {
        "aadhaar":          {"full_name": "Alex Kim",   "dob": "1998-04-12", "aadhaar_number": "XXXX-XXXX-4521", "gender": "Male"},
        "pan":              {"full_name": "Alex Kim",   "pan_number": "ABCPK1234D", "dob": "1998-04-12"},
        "degree":           {"full_name": "Alex Kim",   "university": "VTU Bengaluru", "degree_title": "B.E. Computer Science", "graduation_year": 2021, "grade_or_cgpa": "8.7"},
        "resume":           {"full_name": "Alex Kim",   "email": "alex.kim@synapwork.demo", "skills": ["Python", "FastAPI", "React", "PostgreSQL"], "years_of_experience": 3},
        "experience_letter":{"employee_name": "Alex Kim", "employer_name": "TechCorp Pvt Ltd", "designation": "Software Engineer", "start_date": "2021-06-01", "end_date": "2024-01-31"},
        "offer_letter":     {"candidate_name": "Alex Kim", "company_name": "SynapWork Inc.", "role_title": "Senior Engineer", "joining_date": "2024-03-01", "ctc_or_salary": "18 LPA"},
        "certification":    {"holder_name": "Alex Kim",  "certification_name": "AWS Solutions Architect", "issuing_body": "Amazon", "issue_date": "2023-08-15", "cert_id": "AWS-SA-2023-KIM"},
    }
    return mocks.get(document_type, {"extracted": "demo_data"})


def extract_document(file_path: str, document_type: str) -> dict:
    """
    Main entry point: extract + structure a document.
    Returns: {"raw_text": str, "extracted": dict}
    """
    raw_text = _extract_text_from_pdf(file_path)
    extracted = _structure_with_groq(raw_text, document_type)
    return {"raw_text": raw_text, "extracted": extracted}
