"""
app/modules/documents/models.py
──────────────────────────────
Document upload, OCR extraction, and verification tracking.
Supports: Aadhaar, PAN, Degree, Resume, Experience Letter, Offer Letter.
"""

import uuid
from datetime import datetime, timezone
from enum import Enum

from sqlalchemy import Column, DateTime, Text
from sqlalchemy import Column, Enum as SAEnum
from sqlmodel import Field, Relationship, SQLModel


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class DocumentType(str, Enum):
    AADHAAR        = "aadhaar"
    PAN            = "pan"
    DEGREE         = "degree"
    RESUME         = "resume"
    EXPERIENCE     = "experience_letter"
    OFFER_LETTER   = "offer_letter"
    CERTIFICATION  = "certification"


class VerificationStatus(str, Enum):
    PENDING   = "pending"
    EXTRACTED = "extracted"   # OCR done, awaiting HR review
    VERIFIED  = "verified"    # HR approved
    FLAGGED   = "flagged"     # Mismatch / fraud signal
    REJECTED  = "rejected"


class Document(SQLModel, table=True):
    __tablename__ = "document"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    employee_id: uuid.UUID = Field(foreign_key="user.id", index=True)

    document_type: DocumentType = Field(
        sa_column=Column(SAEnum(DocumentType, name="documenttype"))
    )
    filename: str = Field(max_length=255)
    file_path: str = Field(max_length=512)              # local storage path
    mime_type: str = Field(default="application/pdf", max_length=100)

    # OCR / AI extraction results (stored as JSON string)
    extracted_data_json: str | None = Field(
        default=None, sa_column=Column(Text)
    )

    # AI-generated fields
    ai_summary: str | None = Field(default=None, sa_column=Column(Text))
    fraud_flags_json: str | None = Field(default=None, sa_column=Column(Text))

    status: VerificationStatus = Field(
        default=VerificationStatus.PENDING,
        sa_column=Column(SAEnum(VerificationStatus, name="verificationstatus")),
    )
    reviewed_by: uuid.UUID | None = Field(default=None)  # HR user ID
    review_note: str | None = Field(default=None, sa_column=Column(Text))

    uploaded_at: datetime = Field(
        default_factory=utc_now,
        sa_column=Column(DateTime(timezone=True)),
    )
    verified_at: datetime | None = Field(
        default=None,
        sa_column=Column(DateTime(timezone=True)),
    )
