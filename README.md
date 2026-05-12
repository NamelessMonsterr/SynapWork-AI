# SynapWork AI

Privacy-first onboarding intelligence, document verification, workflow execution, and explainable merit evaluation for modern workforce operations.

SynapWork AI is not a generic HR dashboard. It is an operational workforce intelligence platform built around one problem: after an offer letter is issued, companies still lose time manually verifying documents, checking credentials, assigning new joiners to the right project, and judging early contribution through subjective signals. SynapWork AI turns that process into a faster, auditable workflow while keeping HR as the final authority.

## What It Solves

After hiring, HR teams usually still need to:

- collect degree, identity, certification, and employment documents
- verify document completeness and authenticity signals
- chase missing or invalid uploads
- manually decide which flagged cases need review
- understand what role a new joiner is best suited for
- assign onboarding tasks connected to real project needs
- evaluate contribution without relying on biased manager preference

SynapWork AI compresses that flow into a structured system:

```text
Offer accepted
  -> employee uploads documents
  -> AI pre-verifies and extracts evidence
  -> uncertain cases go to HR review
  -> employee receives resubmission guidance
  -> onboarding readiness is calculated
  -> project fit is recommended
  -> workflows track real execution
  -> merit score is built from evidence, not surveillance
```

## Product Positioning

SynapWork AI is designed as:

- a privacy-first onboarding platform
- an AI-assisted verification system
- a project-aligned onboarding engine
- an explainable merit intelligence layer
- a decision support tool for HR and managers

It is intentionally not:

- employee surveillance software
- a keystroke or screen monitoring tool
- an AI replacement for HR
- a black-box performance scoring system
- a generic analytics dashboard

## Core Capabilities

### 1. Automated Onboarding Verification

Employees upload onboarding documents such as identity proof, degree certificates, resumes, certifications, and previous employment evidence.

The verification layer supports the product flow for:

- document completeness checks
- OCR-style text extraction
- invalid or blurry upload detection
- duplicate/mismatch detection concepts
- skill extraction from resumes and certificates
- confidence-based routing
- HR escalation for uncertain cases

AI handles the first pass. HR handles flagged exceptions.

### 2. HR Verification Queue

HR should not manually inspect every clean case. The queue focuses attention on cases where human judgment is needed:

- missing required document
- low confidence extraction
- unclear certificate evidence
- employment history contradiction
- manual reference confirmation
- legal or accountability review

This keeps the system fast without pretending AI has final legal authority.

### 3. Automated Email and Progress Updates

SynapWork should notify the right person when action is required. HR owns the sending/control side; employees receive the action updates.

- HR can trigger or approve emails for missing documents, invalid uploads, resubmission requests, approval decisions, and merit-cycle outcomes
- employees receive missing-document, invalid-upload, task-assignment, due-date, project-fit, and merit/reward updates
- managers receive project-readiness, workflow progress, blocker, and monthly merit-cycle updates

The demo implements this as an in-app notification channel from the HR dashboard. Production can connect the same triggers to SMTP, Resend, HRIS mail, Slack, or Teams.

### 4. Project Fit Recommendation

The project-fit module maps verified profile evidence and onboarding signals to active project needs.

A recommendation is expected to explain:

- best project match
- fit percentage
- required skills
- current project state
- last update context
- rationale for assignment
- evidence behind the decision

The goal is not just to show a score. The goal is to help HR answer:

> Which project should this new joiner contribute to first, and why?

### 5. Workflows

Workflows are the execution layer of the product.

They show:

- assigned project work
- task ownership
- active blockers
- task status
- expected completion windows
- review state
- work history

Workflows matter because the merit system needs evidence. Without workflow history, merit becomes a decorative score. With workflows, the system can show what work was assigned, when it was due, when it was completed, whether quality review passed, and how that affected contribution evidence.

### 6. Explainable Merit System

The merit system is the product differentiator.

It is designed to support:

- monthly employee recognition
- promotion-readiness evidence
- fairer task-based evaluation
- proof of consistency over time
- reduced subjective HR/manager bias

Merit is calculated from structured work evidence, not private behavior.

Recommended v1 score model:

| Factor | Weight | Source |
| --- | ---: | --- |
| Task Completion Reliability | 25 | Workflow completion history |
| Deadline Adherence | 15 | Expected vs actual completion timing |
| Quality / Review Outcome | 20 | Manager review and acceptance state |
| Collaboration | 10 | Structured team contribution evidence |
| Learning / Onboarding Progress | 10 | Training and onboarding milestones |
| Contribution Consistency | 10 | Rolling trend over time |
| Peer Recognition | 5 | Capped peer acknowledgement |
| Initiative / Ownership | 5 | Evidence-backed extra contribution |

Important governance rule:

> HR can provide context, but HR cannot directly edit the merit score.

HR can:

- create tasks
- set expected duration and task weight
- add structured notes
- approve rewards
- approve promotions
- request exception review

HR cannot:

- manually boost or reduce the merit score
- silently override leaderboard rank
- replace structured evidence with opinion

### 7. Rewards and Recognition

Merit can drive reward eligibility, but rewards should remain approval-based.

Examples:

- Employee of the Month
- half-day off
- one-day flex leave
- internal recognition
- learning budget priority
- promotion review eligibility
- high-impact project nomination

The score qualifies an employee for consideration. A human approves the final decision.

### 8. Promotion Readiness

Promotion decisions should not depend on one manager's memory or preference.

The product direction supports a promotion-readiness view based on:

- 30/60/90 day merit trend
- delivery reliability
- quality outcomes
- consistency index
- collaboration pattern
- project impact
- role-readiness gap
- evidence trail

This gives companies a defensible way to discuss promotion without turning employees into surveillance targets.

## Architecture

```text
Frontend
  React + TypeScript + Vite
  TanStack Router
  TanStack Query
  Tailwind CSS
  Nginx production shell with /api proxy

Backend
  FastAPI
  SQLModel / SQLAlchemy
  PostgreSQL
  Alembic migrations
  Groq-backed optional AI service
  Deterministic health and startup checks

Runtime
  Docker Compose
  PostgreSQL volume
  backend prestart migration + seed step
  frontend served on port 80
```

## Repository Structure

```text
synapwork-ai/
  backend/
    app/
      api/v1/              FastAPI route modules
      core/                config, security, DB, bootstrap, health semantics
      modules/             domain models, schemas, CRUD
      services/            AI, OCR, verification, recommendation services
      workers/             background task placeholders
    scripts/prestart.sh    migration + seed + bootstrap validation
    pyproject.toml
    Dockerfile

  frontend/
    src/
      components/          shared UI and layout components
      hooks/               auth and operational state hooks
      lib/                 API client and operational authority helpers
      routes/              TanStack Router pages
    package.json
    Dockerfile
    nginx.conf

  docs/
    MERIT_SYSTEM_V1.md     merit governance and scoring rules
    ARCHITECTURE.md        system architecture notes
    API_SPEC.md            API surface overview
    DEMO_FLOW.md           demo walkthrough

  compose.yml
  DEMO.md
  PROJECT_HANDOFF_SUMMARY.md
  .env.example
```

## Running Locally

### Prerequisites

- Docker Desktop
- Node.js 24.13+ only if running the frontend outside Docker
- Python 3.11 only if running the backend outside Docker

### 1. Configure Environment

Copy the example environment:

```powershell
Copy-Item .env.example .env
```

Update secrets in `.env`.

For a local demo, the seeded users are:

| Role | Email | Password |
| --- | --- | --- |
| Admin / HR | `admin@synapwork.demo` | `demo1234` |
| Manager | `james.okafor@synapwork.demo` | `demo1234` |
| Employee | `alex.kim@synapwork.demo` | `demo1234` |
| Employee | `maya.patel@synapwork.demo` | `demo1234` |

### 2. Start the Full Stack

```powershell
docker compose up --build -d
```

The prestart service waits for PostgreSQL, runs migrations, seeds demo data, and validates bootstrap health before the backend becomes ready.

### 3. Open the App

- Frontend: `http://127.0.0.1`
- Backend health: `http://127.0.0.1:8000/api/v1/utils/health`
- Backend docs: `http://127.0.0.1:8000/docs`

### 4. Stop the Stack

```powershell
docker compose down
```

To also remove the local PostgreSQL volume:

```powershell
docker compose down -v
```

## Demo Walkthrough

### Employee Flow

Login as `alex.kim@synapwork.demo`.

1. Open Dashboard  
   Show onboarding readiness, verification state, merit intelligence, workflows, and project fit.

2. Open Project Docs  
   Show project scope, role-specific guides, handoff notes, current assignment context, and project readiness material. Employee users do not see the internal HR upload/review queue here.

3. Open Workflows  
   Explain that workflows are the evidence source for merit scoring. Tasks should eventually carry expected duration, weight, due time, review outcome, and blockers.

4. Open Project Fit  
   Click a project recommendation and show project progress, last update, skill match, and assignment rationale.

Employee users do not receive HR review privileges. Onboarding administration, evaluations, verification queue, and analytics are manager/admin surfaces.

### HR Flow

Login as `admin@synapwork.demo`.

1. Open Documents  
   Show HR upload, employee targeting, upload history, verification status, and exception review. HR reviews flagged document cases while employee document pages stay focused on project material.

2. Open Evaluations  
   Show explainable scoring, skill dimensions, confidence, bias-aware signals, and the merit leaderboard preview.

3. Send an employee update  
   From the dashboard notification panel, send a structured message to an employee. The employee receives it in their dashboard inbox.

4. Open Analytics  
   Show aggregated-only workforce telemetry and the privacy boundary demo.

5. Discuss merit governance  
   HR can add context and approve rewards, but cannot directly manipulate the merit score.

## API Surface

Main API prefix:

```text
/api/v1
```

Key endpoints:

```text
POST /api/v1/auth/login
GET  /api/v1/auth/me

GET  /api/v1/utils/health
GET  /api/v1/utils/health/config

GET  /api/v1/documents/
GET  /api/v1/documents/all
POST /api/v1/documents/upload
GET  /api/v1/documents/queue

GET  /api/v1/workflows/
GET  /api/v1/workflows/{workflow_id}/tasks

GET  /api/v1/evaluations/my
GET  /api/v1/evaluations/cycles
GET  /api/v1/projects/recommend/{employee_id}

GET  /api/v1/analytics/summary
GET  /api/v1/analytics/individual/{user_id}

GET  /api/v1/notifications/employees
POST /api/v1/notifications/send
GET  /api/v1/notifications/me
POST /api/v1/notifications/{notification_id}/read
```

Exact route details are documented in `docs/API_SPEC.md`.

## Operational Semantics

The app distinguishes between:

- ready: core services are available
- degraded: core product works, optional service is impaired
- failed: required service or startup contract is broken

This matters because AI enrichment is optional. If Groq is down or misconfigured, the product should degrade honestly while preserving core onboarding, document, workflow, and evaluation flows.

## Privacy Model

SynapWork AI should only use structured evidence:

- assigned tasks
- submitted work
- review outcomes
- document verification state
- onboarding milestones
- explicit peer recognition
- structured HR notes

It should not use:

- keystroke tracking
- mouse movement
- screen capture
- always-on activity monitoring
- private behavioral surveillance

The demo includes a live privacy-boundary endpoint:

```text
GET /api/v1/analytics/individual/{user_id}
```

If the cohort is below the configured minimum, the backend rejects the request with `HTTP 403` at the API layer. This proves privacy suppression is not just a hidden frontend decision.

## Current Implementation Status

Implemented:

- Docker Compose runtime
- FastAPI backend
- PostgreSQL database
- Alembic baseline migration
- seeded demo users and domain data
- auth and role-based access
- document upload and verification surfaces
- role-specific document surfaces: HR gets onboarding verification; employees get project docs and handoff context
- workflows and tasks
- evaluations
- project-fit recommendations
- HR-to-employee in-app notifications
- analytics privacy suppression demo
- operational health semantics
- premium operational frontend shell
- merit-system specification

Partially implemented / next:

- full task-time merit engine
- reward eligibility workflow
- promotion-readiness scoring
- structured HR notes and exception review
- production email delivery integration
- persistent notification storage
- deeper evidence graph and audit trail
- richer seed refresh behavior

## Roadmap

### Phase 1: Demo-Ready Onboarding Intelligence

- Stabilize runtime startup
- Make document verification visible
- Show project-fit recommendations
- Present merit intelligence as the core differentiator

### Phase 2: Merit Engine

- add expected task duration
- add task weight and complexity
- calculate deadline adherence
- calculate quality-adjusted task score
- aggregate rolling 30/60/90 day merit
- generate monthly leaderboard

### Phase 3: Rewards and Promotion

- reward eligibility bands
- half-day / day-off approval flow
- Employee of the Month
- promotion-readiness panel
- evidence-backed promotion report

### Phase 4: Project Assignment Intelligence

- project roles
- role skill requirements
- project progress state
- last-work-done timeline
- new joiner role recommendation

### Phase 5: Auditability

- evidence graph
- decision trace
- exception notes
- HR action log
- fairness audit trail

## Development Notes

Install frontend dependencies:

```powershell
cd frontend
npm ci
```

Run frontend checks:

```powershell
npm run build
```

Run backend locally outside Docker only when you have PostgreSQL configured:

```powershell
cd backend
uv pip install --system -e .
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

## Security Notes

- Do not commit `.env`.
- Replace local placeholder secrets before any non-local deployment.
- Keep HR notes auditable and attributable.
- Do not allow direct manual merit-score edits.
- Treat AI output as decision support, not final authority.

## One-Line Pitch

SynapWork AI reduces post-offer onboarding delays by automating verification, escalating only uncertain cases to HR, assigning new joiners to project-relevant workflows, and producing privacy-safe merit intelligence from explainable evidence.
