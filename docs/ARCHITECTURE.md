# Architecture: SynapWork AI

## Overview
SynapWork AI uses a modern full-stack decoupled architecture with a focus on modularity and privacy-safe data processing.

---

## 1. Backend Architecture (FastAPI)
The backend is structured by domain modules. Each module in `app/modules` is self-contained with its own models, schemas, and CRUD logic.

### Module Structure
*   `analytics/`: Aggregated metric computation and cohort-size enforcement.
*   `auth/`: JWT-based OAuth2 authentication.
*   `documents/`: OCR processing and verification engine.
*   `evaluations/`: SHAP-based performance scoring logic.
*   `onboarding/`: RAG chatbot and roadmap generation.
*   `projects/`: Project-fit recommendation engine.
*   `users/`: User profile management.
*   `workflows/`: Kanban-style task tracking and audit logging.

### Data Flow
1.  **Request**: Frontend sends authenticated request via JWT.
2.  **API Layer**: `app/api/v1` routers handle validation and dependency injection (current user/manager gating).
3.  **Service/CRUD Layer**: Business logic interacts with SQLModel models.
4.  **AI Layer**: Calls to Groq (via `groq-sdk`) or local Python libraries (PyMuPDF, SHAP).
5.  **Persistence**: Data saved to PostgreSQL via SQLAlchemy 2.0.

---

## 2. Frontend Architecture (React + Vite)
The frontend is built for speed and type safety, using a centralized routing and state management pattern.

*   **Routing**: `TanStack Router` (Type-safe routes defined in `src/routes`).
*   **State Management**: `TanStack Query` (Server state caching and mutations).
*   **API Client**: Centralized `apiClient` in `src/lib/api.ts` with automatic auth header injection.
*   **Styling**: Vanilla CSS (Tailwind compatible) for premium aesthetics and glassmorphism.

---

## 3. Core AI Pipelines

### A. RAG Knowledge Pipeline
*   **Input**: User query + Role.
*   **Retrieval**: `KeywordKnowledgeBase` searches 8 company SOPs for keyword overlap.
*   **Augmentation**: Context from matched documents is injected into the prompt.
*   **Generation**: Groq (Llama-3) generates a conversational response with source citations.
*   **Privacy**: Raw chat transcripts are NOT stored in the database.

### B. Verification Engine Flow
*   **Ingestion**: PDF uploaded to `/api/v1/documents/upload`.
*   **OCR**: `PyMuPDF` extracts text blocks.
*   **Extraction**: LLM extracts structured entities (Name, DOB, Doc #).
*   **Validation**: Rule-based engine checks consistency across the document set (e.g., ID name vs. User name).
*   **Output**: Structured `verification_summary` (JSON) stored in `Document` record.

### C. Recommendation Engine Flow (60/40 Heuristic)
*   **Inputs**:
    *   **60% Weight**: Match between Employee Skill Tags and Project Requirements.
    *   **40% Weight**: Average score from Onboarding Evaluations.
*   **Computation**: `ProjectRecommendationService` computes a normalized 0-100 fit score.
*   **Rationale**: LLM generates a human-readable explanation for the match based on the top 3 overlapping skills.

---

## 4. Relationship Diagram (High Level)
```mermaid
graph TD
    User[User/Browser] -->|Auth JWT| API[FastAPI API]
    API -->|Auth/Users| DB[(PostgreSQL)]
    
    subgraph "AI Services"
        API -->|Query| RAG[RAG Knowledge Base]
        API -->|Upload| OCR[OCR + Verification]
        API -->|Eval Data| SHAP[SHAP Explainer]
        API -->|Skills| Fit[Recommendation Engine]
    end
    
    RAG -->|LLM| Groq[Groq API]
    OCR -->|LLM| Groq
    Fit -->|LLM| Groq
```

---

## 5. Privacy Safeguards
*   **Database Constraints**: Foreign keys often point to User ID but never store PII (like plain-text SSN or full chat logs).
*   **Metric Gating**: Analytics service returns `None` if the cohort size is < 5 to prevent manager inference.
*   **Explainability**: Every SHAP chart in the frontend is generated from pre-computed feature contributions stored on the evaluation record.
