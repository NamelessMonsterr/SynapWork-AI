# Database Schema: SynapWork AI

## Tables & Relationships

### 1. User (`user`)
*   **id**: UUID (PK)
*   **email**: String (Unique)
*   **hashed_password**: String
*   **full_name**: String
*   **role**: Enum (admin, manager, employee)
*   **is_active**: Boolean
*   **Relationships**: Owns `Workflow`, `Evaluation`, `Document`.

### 2. Workflow (`workflow`)
*   **id**: UUID (PK)
*   **title**: String
*   **owner_id**: UUID (FK → User)
*   **status**: Enum (active, paused, completed)
*   **created_at**: DateTime (TZ)
*   **Relationships**: Has many `Task`, `WorkflowEvent`.

### 3. Task (`task`)
*   **id**: UUID (PK)
*   **workflow_id**: UUID (FK → Workflow)
*   **assignee_id**: UUID (FK → User)
*   **status**: Enum (todo, in_progress, done, blocked)
*   **priority**: Enum (low, medium, high, critical)

### 4. Document (`document`)
*   **id**: UUID (PK)
*   **owner_id**: UUID (FK → User)
*   **document_type**: Enum (aadhaar, pan, degree, resume)
*   **status**: Enum (pending, verified, flagged)
*   **extracted_data_json**: Text (Structured OCR results)
*   **verification_summary**: Text (AI rationale)

### 5. Project (`project`)
*   **id**: UUID (PK)
*   **title**: String
*   **required_skills_json**: Text (List of required tags)
*   **status**: Enum (active, completed)

### 6. ProjectRecommendation (`project_recommendation`)
*   **id**: UUID (PK)
*   **user_id**: UUID (FK → User)
*   **project_id**: UUID (FK → Project)
*   **fit_score**: Float (0.0 - 1.0)
*   **ai_rationale**: Text
*   **computed_at**: DateTime (TZ)

### 7. Evaluation (`evaluation`)
*   **id**: UUID (PK)
*   **evaluatee_id**: UUID (FK → User)
*   **overall_score**: Float
*   **shap_feature_scores_json**: Text (Pre-computed SHAP contributions)
*   **ai_explanation**: Text

---

## Onboarding Workflow Mapping
1.  **Stage 1 (Initial Data)**: `User` profile created.
2.  **Stage 2 (Guided Flow)**: `OnboardingSession` tracking (if implemented) or immediate `Workflow` generation.
3.  **Stage 3 (Verification)**: `Document` uploads linked to `User`.
4.  **Stage 4 (Evaluation)**: `Evaluation` records created by Manager.
5.  **Stage 5 (Allocation)**: `ProjectRecommendation` computed using `User` skill tags + `Evaluation` overall score.
