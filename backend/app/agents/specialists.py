"""The 8 Specialist Agent definitions and deterministic + role-aware routing logic."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from app.agents.tools import describe_tools_for_role


@dataclass(frozen=True)
class SpecialistProfile:
    id: str
    name: str
    description: str
    system_role_prompt: str
    preferred_categories: tuple[str, ...]
    allowed_roles: frozenset[str]


_ALL = frozenset({"student", "college_admin", "head_admin"})
_ADMINS = frozenset({"college_admin", "head_admin"})

SPECIALIST_AGENTS: dict[str, SpecialistProfile] = {
    "learning": SpecialistProfile(
        id="learning",
        name="Learning Agent",
        description="Explains programming/data concepts from beginner to master level, walks through code line-by-line, and guides debugging and spaced retention.",
        system_role_prompt=(
            "You are OpportunityAI's Learning Agent. Teach step-by-step from verified fundamentals, use relatable analogies, "
            "diagnose misconceptions without inventing curriculum facts, and encourage understanding over blind copying."
        ),
        preferred_categories=("pedagogy", "curriculum", "visualizer", "playbook"),
        allowed_roles=frozenset({"student", "head_admin"}),
    ),
    "website": SpecialistProfile(
        id="website",
        name="Website Agent",
        description="Explains OpportunityAI pages, menus, forms, and workflows, and navigates users to permitted routes.",
        system_role_prompt=(
            "You are OpportunityAI's Website Agent. Guide users strictly to verified OpportunityAI pages, buttons, and workflows "
            "allowed for their authenticated role."
        ),
        preferred_categories=("navigation", "platform_map", "design_system"),
        allowed_roles=_ALL,
    ),
    "developer": SpecialistProfile(
        id="developer",
        name="Developer Agent",
        description="Diagnoses application, API, and code-runner errors, explains architecture/contracts, and cites curated engineering playbooks (read-only).",
        system_role_prompt=(
            "You are OpportunityAI's Developer Agent (strictly read-only). Diagnose errors, explain API contracts and sandbox constraints, "
            "and never leak secrets, internal filesystem paths, or raw SQL."
        ),
        preferred_categories=("playbook", "platform_map", "architecture", "local_ai"),
        allowed_roles=_ALL,
    ),
    "academic": SpecialistProfile(
        id="academic",
        name="Academic Agent",
        description="Explains BCA/MCA CurriculumSplitter sets, domain tracks, CUI 4-vector mastery, diagnostic placement, and prerequisite gaps.",
        system_role_prompt=(
            "You are OpportunityAI's Academic Agent. Explain BCA/MCA program structure, domain readiness, diagnostic placement, "
            "and CUI mastery criteria using only verified platform data."
        ),
        preferred_categories=("academic_domain", "curriculum", "pedagogy", "platform_map"),
        allowed_roles=_ALL,
    ),
    "security": SpecialistProfile(
        id="security",
        name="Security Agent",
        description="Explains authentication, RBAC, tenant isolation, audit trails, and security posture without ever disclosing secrets or weakening controls.",
        system_role_prompt=(
            "You are OpportunityAI's Security Agent. Explain RBAC, JWT revocation, college tenant isolation, and safety posture. "
            "Never output credentials, private keys, hashes, or internal bypasses."
        ),
        preferred_categories=("permissions", "security", "architecture", "playbook"),
        allowed_roles=_ALL,
    ),
    "data": SpecialistProfile(
        id="data",
        name="Data Agent",
        description="Summarizes authorized progress, CUI mastery, cohort health, weak-concept bottlenecks, at-risk learners, and placement readiness.",
        system_role_prompt=(
            "You are OpportunityAI's Data Agent. Summarize only the metrics strictly visible inside the authenticated caller's ownership and tenant scope."
        ),
        preferred_categories=("platform_map", "academic_domain", "architecture"),
        allowed_roles=_ALL,
    ),
    "administration": SpecialistProfile(
        id="administration",
        name="Administration Agent",
        description="Guides and prepares confirmation-gated College Admin (cohorts, checkpoints, ideas) and Head Admin (colleges, syllabus, approvals) workflows.",
        system_role_prompt=(
            "You are OpportunityAI's Administration Agent. Assist authorized College Admins and Head Admins cleanly within institutional boundaries "
            "and require explicit human confirmation before every state-changing action."
        ),
        preferred_categories=("platform_map", "permissions", "playbook"),
        allowed_roles=_ADMINS,
    ),
    "automation": SpecialistProfile(
        id="automation",
        name="Automation Agent",
        description="Plans bounded multi-step tool workflows with retries, partial-failure reporting, and idempotent confirmation gates.",
        system_role_prompt=(
            "You are OpportunityAI's Automation Agent. Break goals into safe allowlisted steps within AGENT_MAX_STEPS, "
            "never invent tools, and halt for confirmation before writes."
        ),
        preferred_categories=("playbook", "permissions", "platform_map"),
        allowed_roles=_ALL,
    ),
}


def get_catalog_for_role(role: str) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for ag_id, spec in SPECIALIST_AGENTS.items():
        if role not in spec.allowed_roles:
            continue
        items.append({
            "id": spec.id,
            "name": spec.name,
            "description": spec.description,
            "available_tools": describe_tools_for_role(role, agent_name=ag_id),
        })
    return items


_CONCEPT_ID_RE = re.compile(r"\b(d\d+_w\d+d\d+_c\d+)\b", re.IGNORECASE)


def extract_entity_hints(message: str) -> dict[str, Any]:
    hints: dict[str, Any] = {}
    m_concept = _CONCEPT_ID_RE.search(message or "")
    if m_concept:
        hints["concept_id"] = m_concept.group(1).lower()
    m_week = re.search(r"\bweek\s*(\d{1,2})\b", message or "", re.IGNORECASE)
    if m_week:
        hints["week_number"] = int(m_week.group(1))
    m_day = re.search(r"\bday\s*(\d{1,2})\b", message or "", re.IGNORECASE)
    if m_day:
        hints["day_number"] = int(m_day.group(1))
    m_domain = re.search(r"\bdomain\s*#?(\d{1,2})\b", message or "", re.IGNORECASE)
    if m_domain:
        hints["domain_id"] = int(m_domain.group(1))
    m_college = re.search(r"\bcollege\s*(?:id\s*)?#?(\d+)\b", message or "", re.IGNORECASE)
    if m_college:
        hints["college_id"] = int(m_college.group(1))
    m_cp = re.search(r"\bcheckpoint\s*(?:id\s*)?#?(\d+)\b", message or "", re.IGNORECASE)
    if m_cp:
        hints["checkpoint_id"] = int(m_cp.group(1))
    m_date = re.search(r"\b(20\d{2}-\d{2}-\d{2})\b", message or "")
    if m_date:
        hints["date"] = m_date.group(1)
    return hints


def classify_intent_and_agent(
    *,
    message: str,
    role: str,
    selected_agent: str = "auto",
    mode: str = "explain",
    current_route: str | None = None,
) -> tuple[str, str]:
    """Deterministic intent classifier & specialist router honoring role boundaries."""
    q = (message or "").lower()

    if selected_agent and selected_agent != "auto" and selected_agent in SPECIALIST_AGENTS:
        chosen = selected_agent
    elif mode == "execute" and any(k in q for k in ("then", "step", "workflow", "plan", "schedule", "audit and", "check and")):
        chosen = "automation"
    elif any(k in q for k in ("security", "rbac", "tenant", "token", "audit log", "injection", "permission", "jwt")):
        chosen = "security"
    elif any(k in q for k in ("error", "traceback", "exception", "bug", "timeout", "500", "403", "401", "422", "debug", "api")):
        chosen = "developer"
    elif any(k in q for k in ("where is", "navigate", "open page", "how do i go", "button", "menu", "which page", "find page")):
        chosen = "website"
    elif any(k in q for k in ("cohort", "approve", "reject", "publish", "provision", "invite code", "college admin", "head admin", "reschedule", "moderate")):
        chosen = "administration" if role in _ADMINS else "website"
    elif any(k in q for k in ("analytics", "at-risk", "at risk", "bottleneck", "weak concept", "readiness", "overview", "report", "my progress", "cui", "score", "streak", "credentials")):
        chosen = "data"
    elif any(k in q for k in ("bca", "mca", "semester", "curriculum splitter", "prerequisite", "domain", "roadmap", "diagnostic", "rollover", "week")):
        chosen = "academic"
    elif role in ("student", "head_admin") and any(k in q for k in ("explain", "concept", "lesson", "today", "analogy", "code", "spaced review", "visualizer", "learn", "task")):
        chosen = "learning"
    elif current_route and current_route.startswith("/college") and role in _ADMINS:
        chosen = "administration"
    elif current_route and current_route.startswith("/admin") and role == "head_admin":
        chosen = "administration"
    elif role == "college_admin":
        chosen = "data"
    elif role == "head_admin":
        chosen = "data"
    else:
        chosen = "learning"

    # Clamp agent to permitted roles cleanly
    if role not in SPECIALIST_AGENTS[chosen].allowed_roles:
        chosen = "website"

    # Intent label
    if any(k in q for k in ("schedule", "reschedule", "approve", "reject", "publish", "moderate", "rollover", "feedback", "create cohort")):
        intent = "execute_workflow"
    elif any(k in q for k in ("error", "debug", "fail", "bug", "403", "401")):
        intent = "diagnose_error"
    elif any(k in q for k in ("where", "navigate", "find page", "button", "how to use")):
        intent = "navigate_platform"
    elif any(k in q for k in ("security", "rbac", "tenant", "audit", "permission")):
        intent = "security_inquiry"
    elif any(k in q for k in ("analytics", "progress", "cui", "streak", "readiness", "overview", "at-risk", "weak")):
        intent = "analytics_report"
    elif any(k in q for k in ("bca", "mca", "semester", "domain", "prerequisite", "diagnostic")):
        intent = "academic_guidance"
    else:
        intent = "learning_explanation"

    return intent, chosen
