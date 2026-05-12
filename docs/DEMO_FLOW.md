# Demo Flow: SynapWork AI

## Theme: "The Intelligent Onboarding Journey"

### 1. The Welcome Experience (Employee)
**Persona**: Alex Kim (New Hire)
*   **Step**: Navigate to `/onboarding`.
*   **Action**: Choose "Engineer" → Select "Python, FastAPI, React" → Select "Mid-level".
*   **AI interaction**: Observe the 30-day roadmap generation.
*   **Talking Point**: *"Instead of a static PDF, the onboarding guide creates a role-specific plan based on the skills the employee actually brings."*

### 2. The Knowledge Assistant (RAG)
**Persona**: Alex Kim
*   **Step**: Scroll to "Company Knowledge Assistant".
*   **Action**: Ask *"What is the leave policy?"* or *"How do I get GitHub access?"*.
*   **Result**: AI responds with specific details and cites the document source (e.g., `employee_handbook.pdf`).
*   **Talking Point**: *"We use RAG to ensure the AI doesn't hallucinate. It only answers using approved company documentation."*

### 3. Verification Automation (Employee + HR)
**Persona**: Alex Kim + Admin
*   **Step 1 (Alex)**: Go to `/documents` and upload an Aadhaar PDF.
*   **Step 2 (Admin)**: Login as `admin@synapwork.demo` and go to `/admin/verification`.
*   **Action**: View the extraction results. Note the flagged "Maya Patel" record if using the seed data.
*   **Talking Point**: *"The AI extracts structured data from IDs and certificates, highlighting mismatches so HR can focus on exceptions rather than routine checks."*

### 4. Project-Fit Recommendation (Employee)
**Persona**: Alex Kim
*   **Step**: Go to `/recommendation`.
*   **Action**: View the top-rated project (e.g., "Banking API Platform").
*   **Result**: See the 86% match score and the AI explanation of why Alex's FastAPI skills are a perfect fit.
*   **Talking Point**: *"We use a 60/40 weighted heuristic — skill matching plus onboarding performance — to ensure the right person is on the right project from Day 30."*

### 5. Explainable Analytics (Manager)
**Persona**: Admin/Manager
*   **Step**: Go to `/analytics`.
*   **Action**: View the bias risk and team performance charts.
*   **Talking Point**: *"Our analytics are aggregated to protect individual privacy. Every score is explainable via SHAP values, ensuring no black-box bias in the onboarding process."*
