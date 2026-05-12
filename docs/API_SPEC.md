# API Specification: SynapWork AI

Base URL: `/api/v1`

All endpoints except login require a bearer token. Role boundaries are part of the product model: employees can act on their own documents, assigned workflows, and project-fit view; HR/managers own verification, evaluations, analytics, and organization-level workflow administration.

## Authentication

| Method | Route | Access | Purpose |
| --- | --- | --- | --- |
| `POST` | `/auth/login` | Public | OAuth2 form login with `username` and `password`. |
| `GET` | `/auth/me` | Authenticated | Current user profile and role. |

## Health

| Method | Route | Access | Purpose |
| --- | --- | --- | --- |
| `GET` | `/utils/health` | Public | Runtime health with ready/degraded/failed semantics. |
| `GET` | `/utils/health/config` | Public | Operational configuration visibility without secrets. |

## Documents

| Method | Route | Access | Purpose |
| --- | --- | --- | --- |
| `GET` | `/documents/` | Authenticated | Current user's documents. |
| `POST` | `/documents/upload` | Authenticated | Upload onboarding evidence for extraction and verification. |
| `GET` | `/documents/queue` | Manager/Admin | HR exception queue for flagged or pending cases. |
| `POST` | `/documents/{document_id}/review` | Manager/Admin | Approve, reject, or flag a document with review context. |

## Workflows

| Method | Route | Access | Purpose |
| --- | --- | --- | --- |
| `GET` | `/workflows/` | Authenticated | Employees see assigned workflows only; managers can list owned/all workflows. |
| `POST` | `/workflows/` | Manager/Admin | Create a workflow for onboarding or project execution. |
| `GET` | `/workflows/{workflow_id}` | Member or Manager/Admin | Workflow detail. |
| `PATCH` | `/workflows/{workflow_id}` | Owner or Manager/Admin | Update workflow metadata/status. |
| `GET` | `/workflows/{workflow_id}/tasks` | Member or Manager/Admin | Employees see only their assigned tasks in that workflow. |
| `POST` | `/workflows/{workflow_id}/tasks` | Owner or Manager/Admin | Create a task. |
| `PATCH` | `/workflows/tasks/{task_id}` | Assignee or Manager/Admin | Employees may update status/actual hours; managers can update full task fields. |

## Evaluations and Merit

| Method | Route | Access | Purpose |
| --- | --- | --- | --- |
| `GET` | `/evaluations/my` | Authenticated | Current user's evaluation evidence. |
| `GET` | `/evaluations/cycles` | Manager/Admin | Merit/evaluation cycles. |
| `GET` | `/evaluations/cycles/{cycle_id}/evaluations` | Manager/Admin | Cycle leaderboard source data. |
| `GET` | `/evaluations/{eval_id}/detail` | Manager/Admin | Explainable criterion breakdown and evaluation evidence. |

Merit is not directly editable by HR. HR can add context and approve rewards, but the score must come from structured evidence.

## Project Fit

| Method | Route | Access | Purpose |
| --- | --- | --- | --- |
| `GET` | `/projects/` | Authenticated | Active projects. |
| `GET` | `/projects/recommend/{employee_id}` | Authenticated | Project-fit recommendations for an employee profile. |

## Analytics

| Method | Route | Access | Purpose |
| --- | --- | --- | --- |
| `GET` | `/analytics/summary` | Manager/Admin | Aggregated workforce summary. |
| `GET` | `/analytics/velocity-trend` | Manager/Admin | Aggregated operational velocity trend. |
| `GET` | `/analytics/eval-distribution` | Manager/Admin | Evaluation score distribution. |

Analytics are organization/team-level only. Employee-facing pages should not depend on these endpoints.
