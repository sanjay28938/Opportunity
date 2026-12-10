"""Shared tools available to Student, College Admin, and Head Admin (role-filtered internally)."""

from __future__ import annotations

from typing import Any
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.agents.knowledge.retriever import retrieve_knowledge
from app.agents.tools.registry import ToolSpec, register_tool
from app.models.user import User

_ALL_ROLES = frozenset({"student", "college_admin", "head_admin"})

_ROUTE_CATALOG: list[dict[str, Any]] = [
    {"route": "/dashboard", "label": "Student Dashboard", "roles": {"student", "head_admin"}, "keywords": ["dashboard", "home", "overview", "streak", "plan"]},
    {"route": "/onboarding", "label": "Onboarding & Program Setup", "roles": {"student", "head_admin"}, "keywords": ["onboarding", "college code", "bca", "mca", "setup", "semester"]},
    {"route": "/today", "label": "Today's Guided Drill", "roles": {"student", "head_admin"}, "keywords": ["today", "daily", "drill", "lesson", "quiz", "reflection"]},
    {"route": "/curriculum", "label": "Curriculum Roadmap", "roles": {"student", "head_admin"}, "keywords": ["curriculum", "weeks", "roadmap", "spaced review", "rollover"]},
    {"route": "/diagnostic", "label": "Diagnostic Benchmark Test", "roles": {"student", "head_admin"}, "keywords": ["diagnostic", "assessment", "benchmark", "level", "test"]},
    {"route": "/projects", "label": "Practical Projects Catalog", "roles": {"student", "head_admin"}, "keywords": ["project", "catalog", "workspace", "milestone", "defense"]},
    {"route": "/portfolio", "label": "Portfolio & Verified Credentials", "roles": {"student", "head_admin"}, "keywords": ["portfolio", "credential", "badge", "certificate", "verify"]},
    {"route": "/recruitment", "label": "Placements & Recruitment Hub", "roles": {"student", "head_admin"}, "keywords": ["placement", "recruitment", "resume", "mock interview", "shortlist", "job"]},
    {"route": "/ideas", "label": "Campus Idea Board", "roles": {"student", "college_admin", "head_admin"}, "keywords": ["idea", "startup", "team", "join request"]},
    {"route": "/community", "label": "Campus Community Q&A", "roles": {"student", "college_admin", "head_admin"}, "keywords": ["community", "forum", "question", "problem", "peer"]},
    {"route": "/profile", "label": "Profile & Domain Switch", "roles": {"student", "college_admin", "head_admin"}, "keywords": ["profile", "skills", "change domain"]},
    {"route": "/settings", "label": "Security & Account Settings", "roles": {"student", "college_admin", "head_admin"}, "keywords": ["settings", "password", "security", "delete account"]},
    {"route": "/assistant", "label": "AI Multi-Agent Workspace", "roles": {"student", "college_admin", "head_admin"}, "keywords": ["assistant", "agent", "help", "chat"]},
    {"route": "/college/dashboard", "label": "College Admin Dashboard", "roles": {"college_admin", "head_admin"}, "keywords": ["college", "campus", "roster", "placement", "weak concepts", "csv", "invite code"]},
    {"route": "/college/cohorts", "label": "Cohorts & Test Calendar", "roles": {"college_admin", "head_admin"}, "keywords": ["cohort", "checkpoint", "schedule", "supervised", "reschedule"]},
    {"route": "/college/ideas", "label": "College Idea Moderation", "roles": {"college_admin", "head_admin"}, "keywords": ["moderate", "report", "feature idea"]},
    {"route": "/admin/shortlists", "label": "Candidate Shortlists", "roles": {"college_admin", "head_admin"}, "keywords": ["shortlist", "candidate review"]},
    {"route": "/admin", "label": "Head Admin Console", "roles": {"head_admin"}, "keywords": ["admin", "head admin", "overview", "system health", "all colleges"]},
    {"route": "/admin/syllabus", "label": "Syllabus & Domain Studio", "roles": {"head_admin"}, "keywords": ["syllabus", "domain", "publish", "week", "concept", "blueprint"]},
    {"route": "/admin/colleges", "label": "Colleges & BCA/MCA Settings", "roles": {"head_admin"}, "keywords": ["college", "provision admin", "program setting", "years_to_sets"]},
    {"route": "/admin/admins", "label": "College Administrators", "roles": {"head_admin"}, "keywords": ["administrators", "reset password", "admin status"]},
    {"route": "/admin/approvals", "label": "Cohort & Checkpoint Approvals", "roles": {"head_admin"}, "keywords": ["approve cohort", "approve checkpoint", "scheduler"]},
    {"route": "/admin/milestones", "label": "Milestone Exams", "roles": {"head_admin"}, "keywords": ["milestone", "exam", "seed exam"]},
    {"route": "/admin/audit", "label": "Platform Audit Trail", "roles": {"head_admin"}, "keywords": ["audit", "audit log", "history", "security event"]},
    {"route": "/admin/test-sets", "label": "Diagnostic Question Bank", "roles": {"head_admin"}, "keywords": ["question bank", "test set", "approve question"]},
    {"route": "/admin/hr-approvals", "label": "HR Recruiter Approvals", "roles": {"head_admin"}, "keywords": ["hr", "recruiter", "hr approval"]},
]


class SearchKnowledgeArgs(BaseModel):
    query: str = Field(..., min_length=2, max_length=200)
    category: str | None = Field(default=None, max_length=48)
    limit: int = Field(default=4, ge=1, le=8)


class NavigationTargetArgs(BaseModel):
    goal: str = Field(..., min_length=2, max_length=160)


def _handle_search_knowledge(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = SearchKnowledgeArgs.model_validate(args)
    citations = retrieve_knowledge(
        db,
        parsed.query,
        user.role,
        category=parsed.category,
        limit=parsed.limit,
    )
    return {
        "count": len(citations),
        "citations": [c.model_dump(mode="json") for c in citations],
    }


def _handle_get_navigation_target(db: Session, user: User, args: BaseModel) -> dict[str, Any]:
    parsed = NavigationTargetArgs.model_validate(args)
    q = parsed.goal.lower()
    tokens = [t for t in q.replace("/", " ").split() if len(t) >= 2]
    scored: list[tuple[int, dict[str, Any]]] = []
    for item in _ROUTE_CATALOG:
        if user.role not in item["roles"]:
            continue
        hay = f"{item['route']} {item['label']} {' '.join(item['keywords'])}".lower()
        score = sum(2 if kw in q else 0 for kw in item["keywords"]) + sum(1 for t in tokens if t in hay)
        if score > 0:
            scored.append((score, {"route": item["route"], "label": item["label"]}))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    if not scored:
        default_route = "/admin" if user.role == "head_admin" else ("/college/dashboard" if user.role == "college_admin" else "/dashboard")
        return {"matches": [{"route": default_route, "label": "Home Workspace"}]}
    return {"matches": [item for _, item in scored[:4]]}


register_tool(ToolSpec(
    name="search_platform_knowledge",
    description="Search verified OpportunityAI documentation, domain specs, visualizers, curriculum, and playbooks filtered by caller role.",
    args_schema=SearchKnowledgeArgs,
    allowed_roles=_ALL_ROLES,
    agents=("learning", "website", "developer", "academic", "security", "data", "administration", "automation"),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=3.0,
    rate_limit_hint="30/min",
    handler=_handle_search_knowledge,
))

register_tool(ToolSpec(
    name="get_navigation_target",
    description="Find the exact OpportunityAI page route permitted for the current user's role.",
    args_schema=NavigationTargetArgs,
    allowed_roles=_ALL_ROLES,
    agents=("website", "automation"),
    read_or_write="read",
    requires_confirmation=False,
    timeout_seconds=1.0,
    rate_limit_hint="30/min",
    handler=_handle_get_navigation_target,
))
