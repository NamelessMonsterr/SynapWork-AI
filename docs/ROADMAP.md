# Roadmap: SynapWork AI

## 1. Completed Features (Hackathon MVP)
*   **Core Auth**: JWT-based login with role-gating (Admin/Manager/Employee).
*   **AI Assistant**: RAG-powered Q&A with company knowledge base (Keyword search).
*   **Onboarding Setup**: Guided role/skill/experience flow with 30-day roadmap.
*   **Verification Engine**: OCR extraction (PyMuPDF) and structured data validation.
*   **Project Fit**: 60/40 weighted recommendation engine with AI rationale.
*   **Privacy Guard**: Aggregated analytics and SHAP-based explainable AI.
*   **Seeding**: Idempotent demo data seeder.

## 2. Current Sprint (Polish & Stability)
*   **DB Connection**: Resolving PostgreSQL timeout on `localhost:5432`.
*   **UX Consistency**: Finalizing "Privacy-First" badge and brand voice across all UI components.
*   **Error States**: Adding graceful UI fallbacks for failed LLM calls.

## 3. Future Improvements (Post-Hackathon)
*   **Vector Search**: Upgrade `KeywordKnowledgeBase` to ChromaDB/Pinecone for semantic similarity.
*   **Native OCR**: Move from PDF text extraction to full image-based OCR (Tesseract/AWS Textract) for scanned IDs.
*   **Advanced Bias Detection**: Implement automated flagging of biased language in performance notes.
*   **Integrations**: Direct connections to Slack/Teams for onboarding notifications.

## 4. Long-Term Vision
*   **SynapWork Enterprise**: Multi-tenant support for large-scale enterprise deployments.
*   **Predictive Retention**: AI-driven detection of onboarding disengagement based on workflow patterns.
