"""
app/api/v1/documents.py
────────────────────────
Document upload, OCR extraction, and HR verification routes.

Endpoints:
  POST   /documents/upload               — employee uploads file
  GET    /documents/                     — employee sees own docs
  GET    /documents/all                  — HR sees all (manager/admin only)
  GET    /documents/summary/{employee_id}— cross-doc verification summary
  PATCH  /documents/{doc_id}/verify      — HR approves/flags/rejects
"""

import json
import os
import uuid
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from app.api.deps import CurrentUser, ManagerDep, SessionDep
from app.modules.documents import crud as doc_crud
from app.modules.documents.models import DocumentType, VerificationStatus
from app.modules.documents.schemas import (
    DocumentPublic,
    DocumentsPublic,
    DocumentUploadResponse,
    VerificationAction,
    VerificationSummary,
)
from app.services.ocr.extractor import extract_document
from app.services.verification.engine import generate_hr_narrative, run_verification
from app.modules.users.models import UserRole

router = APIRouter(prefix="/documents", tags=["documents"])

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def _to_public(doc) -> DocumentPublic:
    return DocumentPublic.model_validate(doc)


# ── Upload ────────────────────────────────────────────────────────

@router.post("/upload", response_model=DocumentUploadResponse, status_code=status.HTTP_201_CREATED)
def upload_document(
    session: SessionDep,
    current_user: CurrentUser,
    document_type: DocumentType = Form(...),
    file: UploadFile = File(...),
    employee_id: uuid.UUID | None = Form(default=None),
) -> DocumentUploadResponse:
    """
    Employee uploads a document file.
    Saves to disk, runs OCR synchronously (hackathon-safe), stores results.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided.")

    target_employee_id = current_user.id
    if employee_id is not None:
        if current_user.role not in (UserRole.ADMIN, UserRole.MANAGER) and not current_user.is_superuser:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only HR can upload on behalf of an employee.")
        target_employee_id = employee_id

    # Save file
    safe_name = f"{uuid.uuid4()}_{file.filename}"
    file_path = UPLOAD_DIR / safe_name
    content = file.file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    # Create DB record
    doc = doc_crud.create_document(
        session=session,
        employee_id=target_employee_id,
        document_type=document_type,
        filename=file.filename,
        file_path=str(file_path),
        mime_type=file.content_type or "application/octet-stream",
    )

    # Run OCR + extraction synchronously
    try:
        result = extract_document(str(file_path), document_type.value)
        extracted = result.get("extracted", {})

        # Detect basic fraud signals
        fraud_flags = []
        if not extracted or all(v is None for v in extracted.values()):
            fraud_flags.append("Could not extract any structured data — possible scanned image or blank document")

        doc = doc_crud.update_document_extraction(
            session=session,
            doc=doc,
            extracted_data_json=json.dumps(extracted),
            ai_summary=None,  # generated in summary endpoint
            fraud_flags_json=json.dumps(fraud_flags) if fraud_flags else None,
        )
    except Exception as exc:
        # Non-blocking — document is still saved, just stays PENDING
        pass

    return DocumentUploadResponse(
        id=doc.id,
        employee_id=doc.employee_id,
        document_type=doc.document_type,
        filename=doc.filename,
        status=doc.status,
        uploaded_at=doc.uploaded_at,
    )


# ── Employee: own documents ───────────────────────────────────────

@router.get("/", response_model=DocumentsPublic)
def list_my_documents(
    session: SessionDep,
    current_user: CurrentUser,
) -> DocumentsPublic:
    docs = doc_crud.get_documents_for_employee(session=session, employee_id=current_user.id)
    return DocumentsPublic(data=[_to_public(d) for d in docs], count=len(docs))


# ── HR: all documents ─────────────────────────────────────────────

@router.get("/all", response_model=DocumentsPublic)
def list_all_documents(
    session: SessionDep,
    _manager: ManagerDep,
    status_filter: str | None = None,
    skip: int = 0,
    limit: int = 50,
) -> DocumentsPublic:
    """Manager/Admin: see all uploaded documents with optional status filter."""
    status_enum = None
    if status_filter:
        try:
            status_enum = VerificationStatus(status_filter)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid status: {status_filter}")

    docs, count = doc_crud.get_all_documents(
        session=session, status=status_enum, skip=skip, limit=limit
    )
    return DocumentsPublic(data=[_to_public(d) for d in docs], count=count)


# ── Cross-document summary ────────────────────────────────────────

@router.get("/summary/{employee_id}", response_model=VerificationSummary)
def get_verification_summary(
    employee_id: uuid.UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> VerificationSummary:
    """
    Run cross-document verification checks for an employee.
    Returns mismatch alerts, missing docs, and AI HR narrative.
    Accessible by the employee themselves or managers.
    """
    # Employees can only see their own summary
    if (
        current_user.role.value == "employee"
        and current_user.id != employee_id
    ):
        raise HTTPException(status_code=403, detail="Access denied.")

    docs = doc_crud.get_documents_for_employee(session=session, employee_id=employee_id)

    doc_dicts = [
        {
            "document_type": doc.document_type.value,
            "extracted_data_json": doc.extracted_data_json,
            "filename": doc.filename,
        }
        for doc in docs
    ]

    verification = run_verification(doc_dicts)

    # Count statuses
    verified   = sum(1 for d in docs if d.status == VerificationStatus.VERIFIED)
    pending    = sum(1 for d in docs if d.status in (VerificationStatus.PENDING, VerificationStatus.EXTRACTED))
    flagged    = sum(1 for d in docs if d.status in (VerificationStatus.FLAGGED, VerificationStatus.REJECTED))

    # Get employee name from first doc's extracted data or fallback
    emp_name = employee_id.hex[:8]
    for doc in docs:
        try:
            ext = json.loads(doc.extracted_data_json or "{}")
            name = (
                ext.get("full_name") or ext.get("employee_name")
                or ext.get("candidate_name") or ext.get("holder_name")
            )
            if name:
                emp_name = name
                break
        except Exception:
            pass

    narrative = generate_hr_narrative(
        employee_name=emp_name,
        verification_result=verification,
    )

    all_flags = verification["mismatch_alerts"] + verification.get("fraud_signals", [])

    return VerificationSummary(
        employee_id=employee_id,
        total_docs=len(docs),
        verified_count=verified,
        pending_count=pending,
        flagged_count=flagged,
        mismatch_alerts=all_flags,
        ai_narrative=narrative,
    )


# ── HR: approve / flag / reject ───────────────────────────────────

@router.patch("/{doc_id}/verify", response_model=DocumentPublic)
def verify_document(
    doc_id: uuid.UUID,
    session: SessionDep,
    manager: ManagerDep,
    action: VerificationAction,
) -> DocumentPublic:
    """HR approves, flags, or rejects a document."""
    doc = doc_crud.get_document(session=session, doc_id=doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    status_map = {
        "verify":  VerificationStatus.VERIFIED,
        "flag":    VerificationStatus.FLAGGED,
        "reject":  VerificationStatus.REJECTED,
    }
    new_status = status_map.get(action.action)
    if not new_status:
        raise HTTPException(status_code=400, detail="action must be 'verify', 'flag', or 'reject'")

    doc = doc_crud.update_document_status(
        session=session,
        doc=doc,
        status=new_status,
        reviewed_by=manager.id,
        review_note=action.review_note,
    )
    return _to_public(doc)
