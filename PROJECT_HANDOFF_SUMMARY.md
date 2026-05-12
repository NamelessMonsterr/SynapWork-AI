# Project Handoff Summary: SynapWork AI

## Context Overview
SynapWork AI is a hackathon-ready **AI onboarding and merit intelligence platform**. Its current demo story is:

- automate post-offer verification
- accelerate ramp-up into the right project
- score contribution through privacy-safe merit logic
- support rewards and promotion decisions with explainable evidence

It uses RAG, OCR, explainable scoring, and project-fit logic while maintaining a strict privacy-first stance.

## Key Technical Patterns

- **LLM interface**: AI features use Groq through a centralized service boundary.
- **RAG retrieval**: `KeywordKnowledgeBase` in `app/services/rag/knowledge_base.py`.
- **Verification**: Rule-based cross-checking in `app/services/verification/engine.py`.
- **Recommendation**: 60/40 weighted heuristic in `app/api/v1/projects.py`.
- **Merit direction**: Governance and weighting decisions live in `docs/MERIT_SYSTEM_V1.md`. HR can add context but must not directly control score.
- **Models**: SQLModel with `sa_column=Column(...)` for SQLAlchemy 2.0 compatibility.

## Deployment / Startup

Primary demo path:

1. `docker compose up --build -d`
2. Frontend: `http://127.0.0.1`
3. Backend: `http://127.0.0.1:8000`
4. Health: `http://127.0.0.1:8000/api/v1/utils/health`

Local split-terminal development still exists, but the live demo path is Compose + Nginx.

## Critical Files

- `backend/app/initial_data.py`: main source of truth for demo data.
- `backend/app/services/rag/knowledge_base.py`: company policy and knowledge source.
- `frontend/src/routes/_layout/onboarding/index.tsx`: onboarding and knowledge-assistant flow.
- `frontend/src/routes/_layout/dashboard.tsx`: merit-intelligence dashboard surface.
- `DEMO.md`: current judge demo script.
- `docs/MERIT_SYSTEM_V1.md`: merit scoring, authority, reward, and promotion-readiness contract.

## Known Gotchas

- **Token storage**: frontend uses `synapwork_token` in `localStorage`.
- **Serving topology**: demo traffic goes through the Nginx frontend proxy, not just Vite dev proxy.
- **SQLModel**: use `sa_column=Column(...)` for complex types.
- **Merit boundaries**: do not add features that let HR directly edit merit score or leaderboard rank.

## Next Actions for AI Agents

1. Keep the demo story centered on onboarding acceleration + merit intelligence.
2. Follow `DEMO.md` for the judge walkthrough.
3. Do not add surveillance features such as keystroke logging, webcam tracking, or hidden productivity monitoring.
4. If implementing merit features, follow `docs/MERIT_SYSTEM_V1.md` before changing schema or UI.
