# SynapWork AI - Demo Run-Book

> **Hackathon Pitch**: *"We cut post-offer onboarding time by automating verification, assigning new hires toward the right project faster, and scoring contribution through a privacy-safe merit system that HR cannot manipulate directly."*

---

## Quick-Start (Docker Compose)

```bash
# from repo root
cp .env.example .env
docker compose up --build -d
```

Primary URLs:

- Frontend app: `http://127.0.0.1`
- Backend API: `http://127.0.0.1:8000`
- Health: `http://127.0.0.1:8000/api/v1/utils/health`
- API docs: `http://127.0.0.1:8000/docs`

> Local dev with separate `uvicorn` + Vite terminals still exists for development, but the current demo stack is Compose-driven and served through Nginx.

---

## Demo Accounts

| Role     | Email                         | Password   |
|----------|-------------------------------|------------|
| Admin/HR | `admin@synapwork.demo`        | `demo1234` |
| Manager  | `james.okafor@synapwork.demo` | `demo1234` |
| Employee | `alex.kim@synapwork.demo`     | `demo1234` |
| Employee | `maya.patel@synapwork.demo`   | `demo1234` |

---

## Demo Story (Judge Walkthrough)

### Scene 1 - New Employee Starts From a Clear Operating View (2 min)
**Login as:** `alex.kim@synapwork.demo`

1. Open **Dashboard**
2. Show readiness, flagged verification count, merit status, assigned workflows, and project fit
3. Open **My Documents**
4. Show extracted evidence and verification status
5. Open **Workflows**
6. Show assigned onboarding/project tasks and explain that workflow evidence feeds merit later

**What to say:** *"The employee sees only the surfaces they should act on: documents, assigned work, and project-fit guidance. HR-only review and evaluation controls are intentionally hidden."*

---

### Scene 2 - Document Verification (2 min)
**Stay logged in as Alex (or switch to Maya for the mismatch demo)**

1. Sidebar -> **My Documents**
2. Upload any PDF and pick a document type
3. Watch extraction and structured evidence populate
4. Expand extracted evidence to show machine-readable fields

**Then switch to HR view:**  
Login as `admin@synapwork.demo` -> Sidebar -> **Verification Queue**

5. Show Maya Patel's flagged degree mismatch
6. Explain that HR reviews exceptions instead of manually checking every file

**What to say:** *"Traditional onboarding burns time on document checking. We extract, cross-check, and surface only the exceptions. HR reviews anomalies, not every file."*

---

### Scene 3 - Project Fit Recommendation (2 min)
**Login as:** `alex.kim@synapwork.demo`

1. Sidebar -> **Project Fit**
2. Show the top recommendation and fit percentage
3. Open strengths, gaps, and AI rationale
4. Explain that this is not generic placement - it is role-fit backed by onboarding and evaluation evidence

**What to say:** *"We do not throw new hires into projects based on manager intuition alone. We combine verified credentials, onboarding evidence, and role-fit logic to show where this employee can contribute fastest and why."*

---

### Scene 4 - Merit Intelligence, Rewards, and Promotion Readiness (2 min)
**Login as:** `alex.kim@synapwork.demo` or `admin@synapwork.demo`

1. Open **Dashboard**
2. Point to the **Merit Intelligence** section
3. Explain that merit is computed from structured factors, not manual HR judgment
4. Show the score basis:
   - reliability
   - deadline adherence
   - quality / review outcome
   - collaboration
   - learning / onboarding progress
   - consistency
   - recognition
   - initiative
5. Explain that HR can add contextual notes, but cannot directly edit merit score
6. Explain the downstream use cases:
   - monthly leaderboard
   - employee-of-the-month eligibility
   - reward eligibility like half-day or day-off approval
   - promotion readiness support from long-term consistency

**What to say:** *"This is the differentiator. HR cannot secretly boost or reduce merit. The score comes from visible work evidence, while managers can only add context and approve rewards or promotion decisions transparently."*

---

### Scene 5 - Analytics & Privacy (1 min)
**Login as:** `admin@synapwork.demo`

1. Sidebar -> **Analytics**
2. Show bias risk distribution and evaluation explainability
3. Point out the privacy-first stance

**What to say:** *"Every evaluation is explainable. No black boxes. No surveillance. We explicitly reject keystroke logging, webcam monitoring, and hidden productivity tracking."*

---

## Feature Map

```text
Offer Letter Signed
        |
Document Upload -> OCR Extraction -> AI Verification
        |
HR Exception Review Only
        |
AI Onboarding Guide + Company Knowledge Assistant
        |
Workflow Assignment + Evaluation Evidence
        |
Project Fit Recommendation
        |
Merit Intelligence + Reward / Promotion Support
        |
Privacy-Safe Analytics
```

---

## Environment Variables (`.env`)

```env
# repo root .env
POSTGRES_SERVER=localhost
POSTGRES_DB=synapwork
POSTGRES_USER=postgres
POSTGRES_PASSWORD=yourpassword

GROQ_API_KEY=gsk_your_key_here
SECRET_KEY=your-secret-key-here
FIRST_SUPERUSER=admin@synapwork.demo
FIRST_SUPERUSER_PASSWORD=demo1234
```

> The system works without a Groq key through deterministic fallback behavior, but the richer AI surfaces are better with a valid key.

---

## Architecture

```text
Frontend (React + TanStack Router)
    |  Nginx-served frontend -> proxies /api/v1 to backend:8000 in Compose
    v
FastAPI Backend
    |- /onboarding/   -> guided onboarding + knowledge assistant
    |- /documents/    -> OCR + verification engine
    |- /projects/     -> role-fit recommendation engine
    |- /evaluations/  -> explainable evaluation surfaces
    |- /workflows/    -> assigned-work execution tracking
    `- /analytics/    -> privacy-safe operational metrics
          |
      PostgreSQL
```

---

## Key Differentiators for Judges

| Feature | Typical approach | SynapWork AI |
|---------|------------------|--------------|
| Onboarding support | Static checklist | Guided onboarding + company knowledge answers |
| Document verification | Manual HR review | OCR + cross-document consistency checks |
| Project allocation | Manager intuition | Explainable fit from verified skills + readiness |
| Merit / promotion signal | Subjective manager judgment | Evidence-based score with transparent factors, governed notes, and no direct HR score control |
| Privacy | Often vague | Explicitly rejects surveillance inputs |

---

## Troubleshooting

**Backend won't start:** Check root `.env` and Postgres connection settings.

**Tables missing:** The seed path creates tables for hackathon safety; rerun the stack or backend seed flow.

**Groq errors:** The app can degrade gracefully, but use a valid model and API key for the strongest demo.

**Frontend blank page:** Use the Compose-served app at `http://127.0.0.1` first. If using local Vite dev, ensure route generation and `/api/v1` proxying are correct.
