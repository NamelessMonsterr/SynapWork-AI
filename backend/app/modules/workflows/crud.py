"""app/modules/workflows/crud.py — fixed _log_event split-brain bug."""

import uuid
from sqlmodel import Session, select

from app.modules.workflows.models import (
    EventType, Task, TaskStatus, Workflow, WorkflowEvent, WorkflowStatus, utc_now,
)
from app.modules.workflows.schemas import TaskCreate, TaskUpdate, WorkflowCreate, WorkflowUpdate


def create_workflow(*, session: Session, workflow_in: WorkflowCreate, owner_id: uuid.UUID) -> Workflow:
    workflow = Workflow.model_validate(workflow_in, update={"owner_id": owner_id})
    event = WorkflowEvent(
        workflow_id=workflow.id,
        event_type=EventType.WORKFLOW_CREATED,
        actor_id=owner_id,
    )
    session.add(workflow)
    session.add(event)
    session.commit()  # single commit — both or neither
    session.refresh(workflow)
    return workflow


def get_workflow(*, session: Session, workflow_id: uuid.UUID) -> Workflow | None:
    return session.get(Workflow, workflow_id)


def get_workflows(
    *,
    session: Session,
    owner_id: uuid.UUID | None = None,
    assignee_id: uuid.UUID | None = None,
    skip: int = 0,
    limit: int = 50,
) -> tuple[list[Workflow], int]:
    stmt = select(Workflow)
    if owner_id:
        stmt = stmt.where(Workflow.owner_id == owner_id)
    if assignee_id:
        stmt = stmt.join(Task, Task.workflow_id == Workflow.id).where(Task.assignee_id == assignee_id).distinct()
    total = len(session.exec(stmt).all())
    rows = session.exec(stmt.offset(skip).limit(limit)).all()
    return list(rows), total


def update_workflow(*, session: Session, db_workflow: Workflow, workflow_in: WorkflowUpdate) -> Workflow:
    data = workflow_in.model_dump(exclude_unset=True)
    if data.get("status") == WorkflowStatus.COMPLETED:
        data["completed_at"] = utc_now()
    db_workflow.sqlmodel_update(data)
    session.add(db_workflow)
    session.commit()
    session.refresh(db_workflow)
    return db_workflow


def create_task(
    *, session: Session, task_in: TaskCreate, workflow_id: uuid.UUID, creator_id: uuid.UUID
) -> Task:
    task = Task.model_validate(task_in, update={"workflow_id": workflow_id})
    event = WorkflowEvent(
        workflow_id=workflow_id,
        event_type=EventType.TASK_CREATED,
        actor_id=creator_id,
        entity_id=task.id,
    )
    session.add(task)
    session.add(event)
    session.commit()
    session.refresh(task)
    return task


def get_task(*, session: Session, task_id: uuid.UUID) -> Task | None:
    return session.get(Task, task_id)


def get_tasks_for_workflow(*, session: Session, workflow_id: uuid.UUID) -> list[Task]:
    return list(session.exec(select(Task).where(Task.workflow_id == workflow_id)).all())


def update_task(*, session: Session, db_task: Task, task_in: TaskUpdate, actor_id: uuid.UUID) -> Task:
    old_status = db_task.status
    data = task_in.model_dump(exclude_unset=True)
    if data.get("status") == TaskStatus.DONE and old_status != TaskStatus.DONE:
        data["completed_at"] = utc_now()
    db_task.sqlmodel_update(data)
    session.add(db_task)
    if data.get("status") and data["status"] != old_status:
        event = WorkflowEvent(
            workflow_id=db_task.workflow_id,
            event_type=EventType.TASK_STATUS_CHANGED,
            actor_id=actor_id,
            entity_id=db_task.id,
            payload_json=f'{{"from": "{old_status}", "to": "{data["status"]}"}}',
        )
        session.add(event)
    session.commit()  # single commit for task + event
    session.refresh(db_task)
    return db_task
