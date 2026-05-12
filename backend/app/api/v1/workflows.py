"""
app/api/v1/workflows.py
────────────────────────
Workflow Intelligence Dashboard routes.
"""

import uuid

from fastapi import APIRouter, HTTPException, status

from app.api.deps import CurrentUser, ManagerDep, SessionDep
from app.modules.users.models import User, UserRole
from app.modules.workflows import crud as workflows_crud
from app.modules.workflows.models import Task, Workflow
from app.modules.workflows.schemas import (
    TaskCreate,
    TaskPublic,
    TaskUpdate,
    WorkflowCreate,
    WorkflowPublic,
    WorkflowsPublic,
    WorkflowUpdate,
)

router = APIRouter(prefix="/workflows", tags=["workflows"])


def _is_workflow_manager(user: User, workflow: Workflow) -> bool:
    return user.is_superuser or user.role in {UserRole.ADMIN, UserRole.MANAGER} or workflow.owner_id == user.id


def _is_workflow_member(user: User, workflow: Workflow) -> bool:
    if _is_workflow_manager(user, workflow):
        return True
    return any(task.assignee_id == user.id for task in (workflow.tasks or []))


def _ensure_workflow_visible(user: User, workflow: Workflow) -> None:
    if not _is_workflow_member(user, workflow):
        raise HTTPException(status_code=403, detail="Access denied.")


def _ensure_workflow_managed(user: User, workflow: Workflow) -> None:
    if not _is_workflow_manager(user, workflow):
        raise HTTPException(status_code=403, detail="Manager access required.")


def _ensure_task_update_allowed(user: User, task: Task) -> None:
    workflow = task.workflow
    if workflow and _is_workflow_manager(user, workflow):
        return
    if task.assignee_id != user.id:
        raise HTTPException(status_code=403, detail="Access denied.")


def _ensure_employee_task_update_is_limited(task_in: TaskUpdate) -> None:
    requested = set(task_in.model_dump(exclude_unset=True))
    allowed = {"status", "actual_hours"}
    if requested - allowed:
        raise HTTPException(
            status_code=403,
            detail="Employees can only update their assigned task status and actual hours.",
        )


# ── Workflows ─────────────────────────────────────────────────────

@router.post("/", response_model=WorkflowPublic, status_code=status.HTTP_201_CREATED)
def create_workflow(
    session: SessionDep,
    current_user: ManagerDep,
    workflow_in: WorkflowCreate,
) -> WorkflowPublic:
    """Create a new workflow owned by an HR/manager user."""
    workflow = workflows_crud.create_workflow(
        session=session, workflow_in=workflow_in, owner_id=current_user.id
    )
    tasks = workflow.tasks or []
    return WorkflowPublic(
        **workflow.model_dump(),
        task_count=len(tasks),
        completed_task_count=sum(1 for t in tasks if t.completed_at),
    )


@router.get("/", response_model=WorkflowsPublic)
def list_workflows(
    session: SessionDep,
    current_user: CurrentUser,
    skip: int = 0,
    limit: int = 50,
    mine_only: bool = True,
) -> WorkflowsPublic:
    """List workflows. Employees always see only assigned workflows."""
    if current_user.role == UserRole.EMPLOYEE and not current_user.is_superuser:
        owner_filter = None
        assignee_filter = current_user.id
    else:
        owner_filter = current_user.id if mine_only else None
        assignee_filter = None
    workflows, count = workflows_crud.get_workflows(
        session=session, owner_id=owner_filter, assignee_id=assignee_filter, skip=skip, limit=limit
    )
    return WorkflowsPublic(
        data=[
            WorkflowPublic(
                **w.model_dump(),
                task_count=len(w.tasks or []),
                completed_task_count=sum(1 for t in (w.tasks or []) if t.completed_at),
            )
            for w in workflows
        ],
        count=count,
    )


@router.get("/{workflow_id}", response_model=WorkflowPublic)
def get_workflow(
    workflow_id: uuid.UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> WorkflowPublic:
    wf = workflows_crud.get_workflow(session=session, workflow_id=workflow_id)
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow not found.")
    _ensure_workflow_visible(current_user, wf)
    tasks = wf.tasks or []
    return WorkflowPublic(
        **wf.model_dump(),
        task_count=len(tasks),
        completed_task_count=sum(1 for t in tasks if t.completed_at),
    )


@router.patch("/{workflow_id}", response_model=WorkflowPublic)
def update_workflow(
    workflow_id: uuid.UUID,
    session: SessionDep,
    current_user: CurrentUser,
    workflow_in: WorkflowUpdate,
) -> WorkflowPublic:
    wf = workflows_crud.get_workflow(session=session, workflow_id=workflow_id)
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow not found.")
    _ensure_workflow_managed(current_user, wf)
    updated = workflows_crud.update_workflow(
        session=session, db_workflow=wf, workflow_in=workflow_in
    )
    tasks = updated.tasks or []
    return WorkflowPublic(
        **updated.model_dump(),
        task_count=len(tasks),
        completed_task_count=sum(1 for t in tasks if t.completed_at),
    )


# ── Tasks ─────────────────────────────────────────────────────────

@router.post("/{workflow_id}/tasks", response_model=TaskPublic, status_code=status.HTTP_201_CREATED)
def create_task(
    workflow_id: uuid.UUID,
    session: SessionDep,
    current_user: CurrentUser,
    task_in: TaskCreate,
) -> TaskPublic:
    wf = workflows_crud.get_workflow(session=session, workflow_id=workflow_id)
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow not found.")
    _ensure_workflow_managed(current_user, wf)
    task = workflows_crud.create_task(
        session=session,
        task_in=task_in,
        workflow_id=workflow_id,
        creator_id=current_user.id,
    )
    return TaskPublic.model_validate(task)


@router.get("/{workflow_id}/tasks", response_model=list[TaskPublic])
def list_tasks(
    workflow_id: uuid.UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> list[TaskPublic]:
    wf = workflows_crud.get_workflow(session=session, workflow_id=workflow_id)
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow not found.")
    _ensure_workflow_visible(current_user, wf)
    tasks = workflows_crud.get_tasks_for_workflow(session=session, workflow_id=workflow_id)
    if current_user.role == UserRole.EMPLOYEE and not current_user.is_superuser:
        tasks = [task for task in tasks if task.assignee_id == current_user.id]
    return [TaskPublic.model_validate(t) for t in tasks]


@router.patch("/tasks/{task_id}", response_model=TaskPublic)
def update_task(
    task_id: uuid.UUID,
    session: SessionDep,
    current_user: CurrentUser,
    task_in: TaskUpdate,
) -> TaskPublic:
    task = workflows_crud.get_task(session=session, task_id=task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")
    _ensure_task_update_allowed(current_user, task)
    if current_user.role == UserRole.EMPLOYEE and not current_user.is_superuser:
        _ensure_employee_task_update_is_limited(task_in)
    updated = workflows_crud.update_task(
        session=session, db_task=task, task_in=task_in, actor_id=current_user.id
    )
    return TaskPublic.model_validate(updated)
