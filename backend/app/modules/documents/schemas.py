"""
app/modules/documents/schemas.py
─────────────────────────────────
Pydantic schemas for document upload and verification API I/O.
"""

import uuid
from datetime import datetime

from sqlmodel import SQLModel

from app.modules.documents.models import DocumentType, VerificationStatus


class DocumentUploadResponse(SQLModel):
    """Returned immediately after a file is saved + OCR queued."""
    id: uuid.UUID
    employee_id: uuid.UUID
    document_type: DocumentType
    filename: str
    status: VerificationStatus
    uploaded_at: datetime


class DocumentPublic(SQLModel):
    """Full document record — includes extracted data and AI summary."""
    id: uuid.UUID
    employee_id: uuid.UUID
    document_type: DocumentType
    filename: str
    status: VerificationStatus
    extracted_data_json: str | None   # raw JSON string; frontend parses
    ai_summary: str | None
    fraud_flags_json: str | None
    review_note: str | None
    reviewed_by: uuid.UUID | None
    uploaded_at: datetime
    verified_at: datetime | None


class DocumentsPublic(SQLModel):
    data: list[DocumentPublic]
    count: int


class VerificationAction(SQLModel):
    """HR approval / rejection payload."""
    action: str           # "verify" | "flag" | "reject"
    review_note: str | None = None


class VerificationSummary(SQLModel):
    """
    Cross-document summary shown on HR dashboard.
    Lists which docs are verified, pending, or flagged.
    Includes AI-generated mismatch alerts.
    """
    employee_id: uuid.UUID
    total_docs: int
    verified_count: int
    pending_count: int
    flagged_count: int
    mismatch_alerts: list[str]   # e.g. ["Name mismatch: PAN vs Degree"]
    ai_narrative: str | None     # Groq-generated overall summary
