"""Demo in-app notifications for HR-to-employee updates."""

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, status
from pydantic import EmailStr
from sqlmodel import Field, SQLModel, select

from app.api.deps import CurrentUser, ManagerDep, SessionDep
from app.modules.users import crud as users_crud
from app.modules.users.models import User, UserRole

router = APIRouter(prefix="/notifications", tags=["notifications"])


class NotificationSend(SQLModel):
    employee_email: EmailStr
    subject: str = Field(min_length=3, max_length=120)
    message: str = Field(min_length=8, max_length=1000)


class NotificationPublic(SQLModel):
    id: uuid.UUID
    recipient_id: uuid.UUID
    recipient_email: EmailStr
    sender_id: uuid.UUID
    sender_name: str
    subject: str
    message: str
    created_at: datetime
    read: bool = False


class NotificationEmployeeOption(SQLModel):
    id: uuid.UUID
    email: EmailStr
    full_name: str | None
    job_title: str | None


_NOTIFICATIONS: list[NotificationPublic] = []


@router.get("/employees", response_model=list[NotificationEmployeeOption])
def list_employee_recipients(session: SessionDep, _: ManagerDep) -> list[NotificationEmployeeOption]:
    employees = session.exec(
        select(User).where(
            User.role == UserRole.EMPLOYEE,
            User.is_active == True,  # noqa: E712
        )
    ).all()
    return [
        NotificationEmployeeOption(
            id=employee.id,
            email=employee.email,
            full_name=employee.full_name,
            job_title=employee.job_title,
        )
        for employee in employees
    ]


@router.post("/send", response_model=NotificationPublic, status_code=status.HTTP_201_CREATED)
def send_employee_notification(
    body: NotificationSend,
    session: SessionDep,
    sender: ManagerDep,
) -> NotificationPublic:
    employee = users_crud.get_user_by_email(session=session, email=str(body.employee_email))
    if not employee or not employee.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found.")
    if employee.role != UserRole.EMPLOYEE:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Messages can only be sent to employees.")

    notification = NotificationPublic(
        id=uuid.uuid4(),
        recipient_id=employee.id,
        recipient_email=employee.email,
        sender_id=sender.id,
        sender_name=sender.full_name or sender.email.split("@")[0],
        subject=body.subject.strip(),
        message=body.message.strip(),
        created_at=datetime.now(timezone.utc),
    )
    _NOTIFICATIONS.insert(0, notification)
    return notification


@router.get("/me", response_model=list[NotificationPublic])
def list_my_notifications(current_user: CurrentUser) -> list[NotificationPublic]:
    return [item for item in _NOTIFICATIONS if item.recipient_id == current_user.id]


@router.patch("/{notification_id}/read", response_model=NotificationPublic)
def mark_notification_read(notification_id: uuid.UUID, current_user: CurrentUser) -> NotificationPublic:
    for index, item in enumerate(_NOTIFICATIONS):
        if item.id == notification_id and item.recipient_id == current_user.id:
            updated = item.model_copy(update={"read": True})
            _NOTIFICATIONS[index] = updated
            return updated
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found.")
