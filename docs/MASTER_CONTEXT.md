# Master Context: SynapWork AI

## Product Vision
SynapWork AI is a privacy-first, AI-powered employee onboarding and workforce intelligence platform. It transforms the traditionally static and manual onboarding process into a dynamic, guided journey that leverages RAG (Retrieval-Augmented Generation) and automated verification to ensure a smooth, transparent, and efficient start for every new hire.

## Problem Statement
*   **Onboarding Friction**: New hires are overwhelmed by static documentation and manual tasks.
*   **Verification Bottlenecks**: HR spends excessive time manually verifying identity and educational documents.
*   **Poor Project Alignment**: New employees are often assigned to projects based on intuition rather than a clear mapping of their skills and onboarding performance.
*   **Privacy Concerns**: Traditional "workforce intelligence" often borders on surveillance, leading to employee distrust.

## Final Feature Scope
1.  **AI Onboarding Assistant**: A RAG-powered chatbot that answers company-specific questions using a curated knowledge base.
2.  **Automated Verification**: AI-driven OCR and cross-document validation for IDs and certificates.
3.  **Personalized Roadmaps**: Dynamic 30-day onboarding plans tailored to role, skills, and experience.
4.  **Project-Fit Recommendations**: A weighted scoring engine that matches onboarding success and skills to active project needs.
5.  **Explainable Evaluations**: Performance evaluations with SHAP-based visual explanations to prevent black-box bias.
6.  **Privacy-First Analytics**: Team-level aggregated metrics without individual surveillance or PII exposure.

## Privacy-First Positioning
*   **No Surveillance**: We explicitly reject keystroke logging, webcam tracking, or individual activity monitoring.
*   **Structured Data Only**: Conversations are processed into structured skill/performance tags; raw transcripts are not stored.
*   **Aggregated Analytics**: Manager-level insights are enforced via a minimum cohort size to prevent "de-anonymization" of individual performance.
*   **Explainable AI**: Every score has a "Why?" explanation, ensuring transparency for the employee.

## Core Workflows
1.  **Guided Onboarding**: Role Selection → Skill Assessment → Experience Level → 30-Day Roadmap Generation.
2.  **Document Lifecycle**: Upload → OCR Extraction → AI Cross-Check → HR Approval/Flagging.
3.  **Project Matching**: Skill Tags + Evaluation Scores → 60/40 Weighted Fit Engine → Recommendation with Rationale.

## Tech Stack
*   **Frontend**: React (Vite), TanStack Router, TanStack Query, Tailwind CSS, Lucide Icons.
*   **Backend**: FastAPI, SQLModel (SQLAlchemy 2.0 compatible), PostgreSQL.
*   **AI/ML**: Groq (Llama-3) for LLM, PyMuPDF (Fitz) for OCR, SHAP for explainability.
*   **RAG**: In-memory `KeywordKnowledgeBase` (Keyword-based semantic search fallback).

## Demo Narrative
"From Day 0 to Day 30: How Alex Kim joined SynapWork."
*   **Scene 1**: Alex interacts with the AI Assistant to get instant, sourced answers about leave policy and IT setup.
*   **Scene 2**: Alex uploads documents; HR (Admin) instantly sees a verification summary and flags a name mismatch on a degree.
*   **Scene 3**: Alex completes onboarding; the system recommends the "Banking API" project because his FastAPI skills match the 86% requirement.
*   **Scene 4**: Admin views team analytics, seeing clear bias-free performance metrics.

## Constraints
*   **Hackathon Safety**: Fallback template answers if Groq API is unavailable.
*   **Dependency-Free RAG**: Keyword-based search to avoid complex vector DB setup for local demos.
*   **In-Memory Logic**: Some AI-heavy metrics are computed on-the-fly to keep the database lightweight.

## Immediate Priorities
1.  **Database Connection**: Fix PostgreSQL timeout issues on `localhost:5432`.
2.  **Final Polish**: Ensure conversational feedback matches the "Privacy-First" brand voice.
3.  **Verification Demo**: Ensure the seeded "Flagged" document correctly displays the mismatch reason in the HR UI.
