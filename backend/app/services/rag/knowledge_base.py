"""
app/services/rag/knowledge_base.py
────────────────────────────────────
In-memory ChromaDB knowledge base seeded with company onboarding docs.
Used by the onboarding AI assistant to answer employee questions.

Hackathon-safe: works without ChromaDB installed (falls back to keyword search).
Regenerates in-memory on each server start — no persistence needed.
"""

from __future__ import annotations

import logging
from typing import Optional

logger = logging.getLogger(__name__)

# ── Company Knowledge Base Documents ─────────────────────────────
# Realistic onboarding documents for the demo
KNOWLEDGE_DOCS = [
    {
        "id": "kb_leave_policy",
        "title": "Leave Policy",
        "content": (
            "SynapWork AI Leave Policy:\n"
            "Annual Leave: All full-time employees receive 18 days of paid annual leave per year. "
            "Leave must be applied at least 3 days in advance via the HR portal.\n"
            "Sick Leave: 10 days of paid sick leave per year. Medical certificate required for more than 2 consecutive days.\n"
            "Casual Leave: 6 days per year for personal emergencies. Cannot be carried forward.\n"
            "Maternity Leave: 26 weeks of paid maternity leave as per government regulations.\n"
            "Leave Balance: Check your leave balance in the HR portal under 'My Profile > Leave Management'."
        ),
        "tags": ["leave", "policy", "annual leave", "sick leave", "hr", "vacation", "holiday"],
    },
    {
        "id": "kb_it_setup",
        "title": "IT Setup & Access",
        "content": (
            "New Employee IT Setup Guide:\n"
            "Day 1: Your manager will raise an IT access request. You will receive login credentials via your personal email.\n"
            "GitHub Access: Request GitHub org access by emailing it@synapwork.ai with your GitHub username.\n"
            "Slack: Download Slack and join with your company email. Primary channels: #general, #engineering, #announcements.\n"
            "Laptop: MacBook Pro (engineers) or Dell XPS (operations) will be issued on Day 1. Submit the equipment receipt to HR.\n"
            "VPN: Install Cisco AnyConnect VPN. Credentials in your welcome email. VPN required for all database access.\n"
            "2FA: Enable Google Authenticator for all company accounts immediately."
        ),
        "tags": ["github", "slack", "laptop", "it", "setup", "vpn", "access", "tools", "software"],
    },
    {
        "id": "kb_code_standards",
        "title": "Engineering Code Standards",
        "content": (
            "Engineering Code Standards:\n"
            "Backend: Python 3.11+, FastAPI, SQLModel. All PRs must have 80%+ test coverage.\n"
            "Frontend: TypeScript strict mode, React 18, TanStack Router. Tailwind CSS for styling.\n"
            "Git Workflow: Feature branches from main. PR titles must follow Conventional Commits (feat:, fix:, chore:).\n"
            "Code Review: All PRs require at least 1 approval from a senior engineer. Use GitHub Discussions for design decisions.\n"
            "Linting: Backend uses Ruff. Frontend uses ESLint + Prettier. CI will fail on lint errors.\n"
            "Deployment: All deployments go through CI/CD pipeline. No direct pushes to main."
        ),
        "tags": ["code", "standards", "python", "react", "git", "pr", "review", "engineering", "deployment", "testing"],
    },
    {
        "id": "kb_onboarding_checklist",
        "title": "Onboarding Checklist",
        "content": (
            "New Employee Onboarding Checklist:\n"
            "Week 1:\n"
            "☐ Complete IT setup (laptop, accounts, VPN)\n"
            "☐ Upload verification documents (Aadhaar, PAN, Degree)\n"
            "☐ Complete company policies training (HR portal)\n"
            "☐ Meet your buddy/mentor assigned by HR\n"
            "☐ Join team standup meetings\n"
            "Week 2:\n"
            "☐ Complete role-specific onboarding modules\n"
            "☐ Set up local development environment\n"
            "☐ Complete first assigned onboarding task\n"
            "Month 1:\n"
            "☐ 30-day review with manager\n"
            "☐ Skill assessment submission\n"
            "☐ Project allocation decision"
        ),
        "tags": ["checklist", "onboarding", "week 1", "documents", "setup", "tasks", "milestones"],
    },
    {
        "id": "kb_performance_review",
        "title": "Performance Review Process",
        "content": (
            "Performance Review Process at SynapWork AI:\n"
            "Reviews are conducted quarterly (Q1, Q2, Q3, Q4).\n"
            "Evaluation Criteria: Delivery Quality (30%), On-Time Delivery (24%), "
            "Collaboration (20%), Initiative & Ownership (20%), Learning & Growth (16%).\n"
            "Bias Protection: All evaluations use explainable AI scoring. SHAP contribution analysis ensures no single criterion is overweighted.\n"
            "Privacy: Individual performance data is never shared across teams. Analytics are aggregated (minimum 5 people).\n"
            "Rating Scale: Scores are 0-100%. Above 75% = Strong, 55-75% = Developing, below 55% = Needs Support.\n"
            "Review Timeline: Self-assessment (Day 1-5) → Manager review (Day 6-10) → Final discussion (Day 11-15)."
        ),
        "tags": ["performance", "review", "evaluation", "quarterly", "criteria", "scores", "bias", "shap"],
    },
    {
        "id": "kb_salary_benefits",
        "title": "Salary & Benefits",
        "content": (
            "Compensation and Benefits:\n"
            "Salary: Paid on the last working day of each month via bank transfer.\n"
            "Pay Slips: Available in the HR portal under 'Payroll > Pay Slips' by the 25th of each month.\n"
            "Health Insurance: Group health insurance of ₹5,00,000 coverage for employee + spouse + 2 children. Includes dental and vision.\n"
            "Provident Fund: 12% of basic salary contributed by employee; 12% matched by company.\n"
            "Gratuity: As per government regulations, payable after 5 years of continuous service.\n"
            "Annual Bonus: Performance-linked bonus up to 15% of CTC, paid in April based on Q4 review."
        ),
        "tags": ["salary", "benefits", "pay", "insurance", "pf", "bonus", "compensation", "payroll"],
    },
    {
        "id": "kb_project_allocation",
        "title": "Project Allocation Process",
        "content": (
            "Project Allocation at SynapWork AI:\n"
            "After completing your onboarding (typically 30 days), you will be recommended to a project based on:\n"
            "1. Skills demonstrated during onboarding tasks\n"
            "2. Your skill profile from the skill assessment\n"
            "3. Performance in assigned onboarding evaluations\n"
            "4. Team requirements at the time of allocation\n\n"
            "The AI Recommendation Engine computes a fit score (0-100%) for each active project.\n"
            "Your manager will discuss the top recommendations with you.\n"
            "You can view your project fit scores in the Recommendations section of the platform."
        ),
        "tags": ["project", "allocation", "recommendation", "fit score", "assignment", "team"],
    },
    {
        "id": "kb_remote_work",
        "title": "Remote Work Policy",
        "content": (
            "Remote Work Policy:\n"
            "Hybrid Model: 3 days office, 2 days remote per week (Tuesday and Thursday are flexible).\n"
            "Core Hours: 10:00 AM – 4:00 PM IST (all employees must be available online).\n"
            "Home Office Allowance: ₹5,000 one-time setup allowance for remote work equipment.\n"
            "Communication: Use Slack for async communication. Response expected within 2 hours during core hours.\n"
            "Meetings: Standup at 10:00 AM IST daily. All team meetings recorded and shared in Slack.\n"
            "Full Remote: Possible after 1 year with manager approval and strong performance reviews."
        ),
        "tags": ["remote", "work from home", "wfh", "hybrid", "office", "hours", "policy"],
    },
]


class KeywordKnowledgeBase:
    """
    Fallback knowledge base using keyword scoring.
    No external dependencies. Works without ChromaDB.
    """

    def __init__(self, docs: list[dict]) -> None:
        self.docs = docs

    def search(self, query: str, top_k: int = 3) -> list[str]:
        query_words = set(query.lower().split())
        scored = []
        for doc in self.docs:
            tags = set(doc.get("tags", []))
            content_words = set(doc["content"].lower().split())
            title_words = set(doc["title"].lower().split())
            # Score: tag matches (weighted 3x) + content word matches + title matches (2x)
            score = (
                len(query_words & tags) * 3
                + len(query_words & content_words)
                + len(query_words & title_words) * 2
            )
            if score > 0:
                scored.append((score, doc))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [doc["content"] for _, doc in scored[:top_k]]


# Global singleton — initialized once at import
_kb: Optional[KeywordKnowledgeBase] = None


def get_knowledge_base() -> KeywordKnowledgeBase:
    global _kb
    if _kb is None:
        _kb = KeywordKnowledgeBase(KNOWLEDGE_DOCS)
        logger.info(f"Knowledge base initialized with {len(KNOWLEDGE_DOCS)} documents")
    return _kb


def search_knowledge(query: str, top_k: int = 3) -> list[str]:
    """Search the knowledge base and return relevant document chunks."""
    kb = get_knowledge_base()
    return kb.search(query, top_k=top_k)
