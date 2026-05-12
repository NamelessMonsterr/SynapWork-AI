"""
app/modules/documents/crud.py
──────────────────────────────
CRUD operations for the Document table.
All OCR/verification logic lives in the services layer, not here.
"""

import uuid
from datetime import datetime, timezone

from sqlmodel import Session, select

from app.modules.documents.models import Document, DocumentType, VerificationStatus


def create_document(
    session: Session,
    employee_id: uuid.UUID,
    document_type: DocumentType,
    filename: str,
    file_path: str,
    mime_type: str = "application/pdf",
) -> Document:
    doc = Document(
        employee_id=employee_id,
        document_type=document_type,
        filename=filename,
        file_path=file_path,
        mime_type=mime_type,
        status=VerificationStatus.PENDING,
    )
    session.add(doc)
    session.commit()
    session.refresh(doc)
    return doc


def get_document(session: Session, doc_id: uuid.UUID) -> Document | None:
    return session.get(Document, doc_id)


def get_documents_for_employee(
    session: Session, employee_id: uuid.UUID
) -> list[Document]:
    return list(
        session.exec(
            select(Document)
            .where(Document.employee_id == employee_id)
            .order_by(Document.uploaded_at.desc())  # type: ignore[arg-type]
        ).all()
    )


def get_all_documents(
    session: Session,
    status: VerificationStatus | None = None,
    skip: int = 0,
    limit: int = 50,
) -> tuple[list[Document], int]:
    q = select(Document)
    if status:
        q = q.where(Document.status == status)
    q = q.order_by(Document.uploaded_at.desc())  # type: ignore[arg-type]
    all_docs = list(session.exec(q).all())
    return all_docs[skip : skip + limit], len(all_docs)


def update_document_extraction(
    session: Session,
    doc: Document,
    extracted_data_json: str,
    ai_summary: str | None = None,
    fraud_flags_json: str | None = None,
) -> Document:
    doc.extracted_data_json = extracted_data_json
    doc.ai_summary = ai_summary
    doc.fraud_flags_json = fraud_flags_json
    doc.status = VerificationStatus.EXTRACTED
    session.add(doc)
    session.commit()
    session.refresh(doc)
    return doc


def update_document_status(
    session: Session,
    doc: Document,
    status: VerificationStatus,
    reviewed_by: uuid.UUID,
    review_note: str | None = None,
) -> Document:
    doc.status = status
    doc.reviewed_by = reviewed_by
    doc.review_note = review_note
    if status == VerificationStatus.VERIFIED:
        doc.verified_at = datetime.now(timezone.utc)
    session.add(doc)
    session.commit()
    session.refresh(doc)
    return doc
