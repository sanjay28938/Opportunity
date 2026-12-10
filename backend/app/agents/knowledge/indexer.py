"""Local Platform Knowledge Indexer for Permission-Filtered SQLite FTS5 + Vector RAG.

Indexes ONLY verified OpportunityAI documentation, code registries, curated playbooks,
active project rubrics, and published curriculum summaries (drafts restricted to head_admin).
Never indexes .env files, secrets, student PII, password hashes, or Pilot workspace files.
"""

from __future__ import annotations

import hashlib
import logging
import re
from pathlib import Path
from typing import Any

from sqlalchemy import delete, func, select, text
from sqlalchemy.orm import Session

from app.ai.local_client import LocalAIClient
from app.config import BACKEND_DIR
from app.curriculum.pedagogy_registry import CURATED_PEDAGOGY_REGISTRY
from app.curriculum.visualizer_registry import VISUALIZER_REGISTRY
from app.models.agent import AgentKnowledgeChunk, ensure_agent_fts_table
from app.models.curriculum import Concept, CurriculumDay, CurriculumWeek
from app.models.project import ProjectTemplate
from app.services.domain_registry import DOMAIN_REGISTRY

logger = logging.getLogger("opportunity.agents.indexer")

PROJECT_ROOT = BACKEND_DIR.parent
DOCS_DIR = PROJECT_ROOT / "docs"
PLAYBOOKS_DIR = Path(__file__).resolve().parent.parent / "playbooks"

_ALL_AGENT_ROLES = ["student", "college_admin", "head_admin"]
_ADMIN_ROLES = ["college_admin", "head_admin"]
_HEAD_ADMIN_ONLY = ["head_admin"]

_STATIC_ROUTE_DIRECTORY: list[tuple[str, list[str], str, str]] = [
    ("/dashboard", _ALL_AGENT_ROLES, "Student Dashboard", "Main learning hub: active roadmap, today's drill CTA, learning streak, diagnostic status, and active checkpoints."),
    ("/onboarding", ["student", "head_admin"], "Academic Onboarding", "Configure college invite code, BCA/MCA degree program, year of study, domain track, weekly study hours, and starting skills."),
    ("/today", ["student", "head_admin"], "Today's Drill", "Daily guided study session: prepare checklist, concept 4-pillar modal, quick-check MCQs, coding tasks, and wrap-up reflection."),
    ("/curriculum", ["student", "head_admin"], "Semester Plan & Roadmap", "26-week multi-semester curriculum progression, spaced retrieval review queue, and semester rollover controls."),
    ("/diagnostic", ["student", "head_admin"], "Diagnostic Skill Assessment", "30-question domain benchmark (4/3/2/1 grid per tier) or beginner check that calibrates your starting week and roadmap pattern."),
    ("/projects", ["student", "head_admin"], "Practical Engineering Projects", "Filterable catalog of real-world software engineering projects with workspace editor, hidden tests, fault-repair, and Socratic defense."),
    ("/portfolio", ["student", "head_admin"], "Portfolio & Credentials", "Completed projects, cryptographically HMAC-signed credentials (/verify/{id}), and competency badges."),
    ("/recruitment", ["student", "head_admin"], "Placements & Recruitment Hub", "8-tab student career hub: shortlisted roles, JD preparation roadmap, topic drills, project defense guides, mock interviews, consent-gated tailored resume, assessments, and interviews."),
    ("/ideas", ["student", "college_admin", "head_admin"], "Campus Idea Board", "Share startup/project ideas, react, comment, submit join requests, and collaborate in team spaces."),
    ("/community", ["student", "college_admin", "head_admin"], "Campus Community Q&A", "Ask coding questions, propose solutions, and mark accepted peer answers."),
    ("/profile", _ALL_AGENT_ROLES, "Profile & Domain Switcher", "Manage academic profile fields, skills, and domain switches."),
    ("/settings", _ALL_AGENT_ROLES, "Account & Security Settings", "Manage password, session security, and account deletion."),
    ("/assistant", _ALL_AGENT_ROLES, "OpportunityAI Multi-Agent Workspace", "Integrated local AI assistant with specialist routing, verified citations, tool execution history, and confirmation-gated actions."),
    ("/college/dashboard", _ADMIN_ROLES, "College Admin Dashboard", "Campus student placement roster, weak-concept bottlenecks, cohort health, audited student inspection modal, CSV export, and invite code copy."),
    ("/college/cohorts", _ADMIN_ROLES, "Cohorts & Test Calendar", "Manage student cohort groupings, cohort start requests (min 5 students), checkpoint rescheduling, and supervised exam mode."),
    ("/college/ideas", _ADMIN_ROLES, "College Idea Moderation", "Review abuse reports and moderate or feature campus ideas within your college."),
    ("/admin/shortlists", _ADMIN_ROLES, "Candidate Shortlists Review", "Review HR shortlists scoped strictly to your college (or cross-college for Head Admin)."),
    ("/admin", _HEAD_ADMIN_ONLY, "Head Admin Console Overview", "Cross-college platform KPIs, system health, read-only audited college dashboard inspection, and all-colleges CSV export."),
    ("/admin/syllabus", _HEAD_ADMIN_ONLY, "Roadmap & Domain Syllabus Studio", "Head Admin CRUD for domains, weeks, days, concepts, tasks, CSV blueprint import, cloning, batch synthesis, concept review, and week/domain publishing."),
    ("/admin/colleges", _HEAD_ADMIN_ONLY, "Colleges & Program Settings", "Create/edit colleges, toggle active status, provision college admins, regenerate invite codes, and configure BCA/MCA years_to_sets and tiers."),
    ("/admin/admins", _HEAD_ADMIN_ONLY, "College Administrators", "View platform-wide college admin accounts, toggle status, and issue temporary password resets."),
    ("/admin/approvals", _HEAD_ADMIN_ONLY, "Cohort & Checkpoint Approvals", "Approve or reject college cohort start requests and supervised checkpoint windows, or trigger the checkpoint scheduler."),
    ("/admin/milestones", _HEAD_ADMIN_ONLY, "Domain Milestone Exams", "Seed, edit, and manage 20-day domain milestone exams."),
    ("/admin/audit", _HEAD_ADMIN_ONLY, "Platform Audit Trail", "Filterable immutable AuditLog table tracking admin actions, inspections, approvals, and security events."),
    ("/admin/test-sets", _HEAD_ADMIN_ONLY, "Diagnostic Question Bank", "Inspect diagnostic 30-question test sets, activate sets, and approve/reject/edit individual questions."),
    ("/admin/hr-approvals", _HEAD_ADMIN_ONLY, "HR Recruiter Approvals", "Approve or reject pending HR registration requests."),
]


def _chunk_markdown(text_body: str, *, max_chars: int = 1200) -> list[tuple[str, str]]:
    """Splits markdown by level-1/2 headings and bounds chunk length for local 4K-ctx models."""
    sections: list[tuple[str, str]] = []
    current_title = "Overview"
    buf: list[str] = []

    for line in text_body.splitlines():
        if line.startswith("## ") or line.startswith("# "):
            if buf:
                joined = "\n".join(buf).strip()
                if joined:
                    sections.append((current_title, joined))
                buf = []
            current_title = line.lstrip("#").strip()[:180] or "Section"
        else:
            buf.append(line)
    if buf:
        joined = "\n".join(buf).strip()
        if joined:
            sections.append((current_title, joined))

    bounded: list[tuple[str, str]] = []
    for title, body in sections:
        if len(body) <= max_chars:
            bounded.append((title, body))
        else:
            start = 0
            part = 1
            while start < len(body):
                piece = body[start : start + max_chars].strip()
                if piece:
                    suffix = f" (Part {part})" if part > 1 else ""
                    bounded.append((f"{title}{suffix}"[:195], piece))
                start += max_chars
                part += 1
    return bounded


def _build_static_chunks() -> list[dict[str, Any]]:
    chunks: list[dict[str, Any]] = []

    # 1. Design System (Critical bright-only source of truth)
    design_path = PROJECT_ROOT / "DESIGN_SYSTEM.md"
    if design_path.exists():
        raw = design_path.read_text(encoding="utf-8", errors="ignore")
        for idx, (sec_title, body) in enumerate(_chunk_markdown(raw)):
            chunks.append({
                "doc_key": f"doc:DESIGN_SYSTEM:{idx}",
                "source_path": "DESIGN_SYSTEM.md",
                "section_title": f"Design System - {sec_title}",
                "category": "design_system",
                "content": body,
                "version_tag": "v1",
                "visibility_roles": _ALL_AGENT_ROLES,
                "sensitivity": "public_platform",
            })

    # 2. Core Platform Architecture & Security Docs
    doc_specs: list[tuple[str, list[str], str, str]] = [
        ("AGENT_SYSTEM_ARCHITECTURE.md", _ALL_AGENT_ROLES, "architecture", "public_platform"),
        ("AGENT_PLATFORM_KNOWLEDGE_MAP.md", _ALL_AGENT_ROLES, "platform_map", "public_platform"),
        ("AGENT_TOOL_PERMISSION_MATRIX.md", _ALL_AGENT_ROLES, "permissions", "public_platform"),
        ("LOCAL_AI_INFRASTRUCTURE.md", _ALL_AGENT_ROLES, "local_ai", "public_platform"),
        ("MODEL_SELECTION_REPORT.md", _ALL_AGENT_ROLES, "local_ai", "public_platform"),
        ("AI_RUNTIME_SETUP.md", _ALL_AGENT_ROLES, "local_ai", "public_platform"),
        ("MAIN_SECURITY_FINAL_COMPLETION_REPORT.md", _HEAD_ADMIN_ONLY, "security", "head_admin_only"),
        ("MAIN_SECURITY_PRODUCTION_DEPLOYMENT_GUIDE.md", _HEAD_ADMIN_ONLY, "security", "head_admin_only"),
    ]
    for filename, vis_roles, cat, sens in doc_specs:
        fp = DOCS_DIR / filename
        if not fp.exists():
            continue
        raw = fp.read_text(encoding="utf-8", errors="ignore")
        for idx, (sec_title, body) in enumerate(_chunk_markdown(raw)):
            chunks.append({
                "doc_key": f"doc:{filename}:{idx}",
                "source_path": f"docs/{filename}",
                "section_title": f"{filename} - {sec_title}"[:195],
                "category": cat,
                "content": body,
                "version_tag": "v1",
                "visibility_roles": vis_roles,
                "sensitivity": sens,
            })

    # 3. Verified Route Navigation Directory
    for idx, (route, vis_roles, label, desc) in enumerate(_STATIC_ROUTE_DIRECTORY):
        chunks.append({
            "doc_key": f"route:{idx}:{route}",
            "source_path": "frontend/src/lib/routeSecurity.ts",
            "section_title": f"Route {route} ({label})",
            "category": "navigation",
            "content": f"Route `{route}` ({label}). Allowed roles: {', '.join(vis_roles)}. Purpose: {desc}",
            "version_tag": "v1",
            "visibility_roles": vis_roles,
            "sensitivity": "public_platform" if vis_roles == _ALL_AGENT_ROLES else "role_scoped",
        })

    # 4. Domain Registry
    for d_id, entry in DOMAIN_REGISTRY.items():
        content = (
            f"Domain #{d_id}: {entry.name} (slug={entry.slug}, category={entry.category}). "
            f"Status: {entry.status.value}. Enrollable: {entry.is_enrollable}. Curriculum Ready: {entry.curriculum_ready}. "
            f"Description: {entry.description} Competencies: {', '.join(entry.suggested_competencies)}."
        )
        chunks.append({
            "doc_key": f"domain_registry:{d_id}",
            "source_path": "backend/app/services/domain_registry.py",
            "section_title": f"Career Domain: {entry.name} ({entry.status.value})",
            "category": "academic_domain",
            "content": content,
            "version_tag": "v1",
            "visibility_roles": _ALL_AGENT_ROLES,
            "sensitivity": "public_platform",
        })

    # 5. Visualizer Registry
    for vid, meta in VISUALIZER_REGISTRY.items():
        chunks.append({
            "doc_key": f"visualizer:{vid}",
            "source_path": "backend/app/curriculum/visualizer_registry.py",
            "section_title": f"Visualizer: {vid} ({meta.get('kind', 'trace')})",
            "category": "visualizer",
            "content": (
                f"Visualizer ID `{vid}` | kind={meta.get('kind')} | pack={meta.get('pack')}. "
                f"Description: {meta.get('description')}"
            ),
            "version_tag": "v1",
            "visibility_roles": _ALL_AGENT_ROLES,
            "sensitivity": "public_platform",
        })

    # 6. Curated 25-Concept Pedagogy Registry
    for cid, item in CURATED_PEDAGOGY_REGISTRY.items():
        misconceptions_text = "; ".join(
            f"Myth: {m.get('misconception')} -> Truth: {m.get('truth')}"
            for m in item.common_misconceptions[:2]
        )
        content = (
            f"Concept `{cid}` (Domain {item.domain_id}): {item.title}. "
            f"Definition: {item.definition} Analogy: {item.mental_model} "
            f"Key takeaways: {'; '.join(item.key_takeaways[:3])}. "
            f"Common misconceptions: {misconceptions_text}. Visualizer: {item.visualizer_kind}."
        )
        chunks.append({
            "doc_key": f"pedagogy:{cid}",
            "source_path": "backend/app/curriculum/pedagogy_registry.py",
            "section_title": f"Concept Guide: {item.title}",
            "category": "pedagogy",
            "content": content,
            "version_tag": "v1",
            "visibility_roles": _ALL_AGENT_ROLES,
            "sensitivity": "public_platform",
        })

    # 7. Curated Vetted Playbooks (ECC + UI/UX Pro Max + AAS + Paperclip governance)
    if PLAYBOOKS_DIR.exists():
        for md_file in sorted(PLAYBOOKS_DIR.glob("*.md")):
            slug = md_file.stem
            raw = md_file.read_text(encoding="utf-8", errors="ignore")
            # Strip YAML frontmatter for cleaner RAG chunks
            body = re.sub(r"^---\s*\n[\s\S]*?\n---\s*\n", "", raw, count=1).strip()
            if slug in ("ui-styling", "ui-ux-pro-max", "design-system"):
                body = (
                    "[OpportunityAI Rule Override: Always follow DESIGN_SYSTEM.md bright-only palette "
                    "#ffffff/#f8fafc, Lucide icons, zero dark mode, zero native dialogs.]\n\n" + body
                )
            vis = _ADMIN_ROLES if slug == "agent-control-plane-governance" else _ALL_AGENT_ROLES
            for idx, (sec_title, chunk_text) in enumerate(_chunk_markdown(body, max_chars=1100)[:6]):
                chunks.append({
                    "doc_key": f"playbook:{slug}:{idx}",
                    "source_path": f"backend/app/agents/playbooks/{md_file.name}",
                    "section_title": f"Playbook [{slug}] - {sec_title}"[:195],
                    "category": "playbook",
                    "content": chunk_text,
                    "version_tag": "v1",
                    "visibility_roles": vis,
                    "sensitivity": "public_platform",
                })

    return chunks


def _build_db_chunks(db: Session) -> list[dict[str, Any]]:
    chunks: list[dict[str, Any]] = []

    # Active Project Templates (never expose hidden test code)
    templates = db.execute(
        select(ProjectTemplate).where(ProjectTemplate.is_active == True)  # noqa: E712
    ).scalars().all()
    for tpl in templates:
        milestone_names = [
            f"M{i+1}: {m.get('title', 'Milestone')} ({m.get('milestone_type', '')})"
            for i, m in enumerate(tpl.milestones or [])
        ]
        content = (
            f"Project Template `{tpl.slug}`: {tpl.title} (Domain ID {tpl.domain_id}, "
            f"Difficulty={tpl.difficulty_level}, Tier={tpl.tier}, v{tpl.version}). "
            f"Summary: {tpl.summary} Milestones: {'; '.join(milestone_names)}."
        )
        chunks.append({
            "doc_key": f"project:{tpl.slug}",
            "source_path": f"db:project_templates:{tpl.slug}",
            "section_title": f"Project: {tpl.title}",
            "category": "projects",
            "content": content[:1400],
            "version_tag": f"v{tpl.version}",
            "visibility_roles": _ALL_AGENT_ROLES,
            "sensitivity": "public_platform",
        })

    # Published Curriculum Weeks (concise week-level summaries for fast RAG discovery)
    weeks = db.execute(
        select(CurriculumWeek).order_by(CurriculumWeek.domain_id.asc(), CurriculumWeek.week_number.asc())
    ).scalars().all()
    for wk in weeks[:120]:
        is_pub = wk.status == "published"
        vis = _ALL_AGENT_ROLES if is_pub else _HEAD_ADMIN_ONLY
        chunks.append({
            "doc_key": f"curriculum_week:{wk.domain_id}:w{wk.week_number}",
            "source_path": f"db:curriculum_weeks:domain_{wk.domain_id}:week_{wk.week_number}",
            "section_title": f"Domain {wk.domain_id} Week {wk.week_number}: {wk.title}"[:195],
            "category": "curriculum",
            "content": f"Domain {wk.domain_id}, Week {wk.week_number} ({wk.status}): {wk.title}. Goal: {wk.goal}",
            "version_tag": str(wk.version or "v1"),
            "visibility_roles": vis,
            "sensitivity": "public_platform" if is_pub else "head_admin_only",
        })

    return chunks


def get_knowledge_chunk_count(db: Session) -> int:
    return int(db.execute(select(func.count(AgentKnowledgeChunk.id))).scalar() or 0)


def reindex_platform_knowledge(
    db: Session,
    *,
    compute_embeddings: bool = False,
) -> dict[str, int]:
    """Rebuilds/updates local platform knowledge chunks and syncs SQLite FTS5 index."""
    conn = db.connection()
    ensure_agent_fts_table(conn)

    raw_items = _build_static_chunks() + _build_db_chunks(db)
    existing = {
        c.doc_key: c
        for c in db.execute(select(AgentKnowledgeChunk)).scalars().all()
    }
    seen_keys: set[str] = set()
    client = LocalAIClient() if compute_embeddings else None

    added = 0
    updated = 0
    embedded = 0

    for item in raw_items:
        doc_key = item["doc_key"]
        seen_keys.add(doc_key)
        content = item["content"].strip()
        c_hash = hashlib.sha256(
            f"{item['section_title']}\n{content}\n{item['visibility_roles']}".encode("utf-8")
        ).hexdigest()

        row = existing.get(doc_key)
        if row is None:
            vec = client.embed_text(f"{item['section_title']}\n{content}") if client else None
            if vec is not None:
                embedded += 1
            row = AgentKnowledgeChunk(
                doc_key=doc_key,
                source_path=item["source_path"],
                section_title=item["section_title"],
                category=item["category"],
                content=content,
                content_hash=c_hash,
                version_tag=item["version_tag"],
                visibility_roles_json=item["visibility_roles"],
                sensitivity=item["sensitivity"],
                embedding_json=vec,
            )
            db.add(row)
            added += 1
        elif row.content_hash != c_hash or (compute_embeddings and row.embedding_json is None):
            vec = row.embedding_json
            if client and (row.content_hash != c_hash or vec is None):
                new_vec = client.embed_text(f"{item['section_title']}\n{content}")
                if new_vec is not None:
                    vec = new_vec
                    embedded += 1
            row.source_path = item["source_path"]
            row.section_title = item["section_title"]
            row.category = item["category"]
            row.content = content
            row.content_hash = c_hash
            row.version_tag = item["version_tag"]
            row.visibility_roles_json = item["visibility_roles"]
            row.sensitivity = item["sensitivity"]
            row.embedding_json = vec
            updated += 1

    # Remove stale doc_keys no longer present
    stale_keys = [k for k in existing if k not in seen_keys]
    if stale_keys:
        db.execute(delete(AgentKnowledgeChunk).where(AgentKnowledgeChunk.doc_key.in_(stale_keys)))

    db.flush()

    # Sync SQLite FTS5 shadow table atomically
    if getattr(conn.dialect, "name", "") == "sqlite":
        db.execute(text("DELETE FROM agent_knowledge_fts"))
        all_rows = db.execute(select(AgentKnowledgeChunk)).scalars().all()
        for r in all_rows:
            db.execute(
                text(
                    "INSERT INTO agent_knowledge_fts(doc_key, section_title, content, category) "
                    "VALUES (:doc_key, :section_title, :content, :category)"
                ),
                {
                    "doc_key": r.doc_key,
                    "section_title": r.section_title,
                    "content": r.content,
                    "category": r.category,
                },
            )

    db.commit()
    total = get_knowledge_chunk_count(db)
    logger.info(
        "Agent knowledge reindex complete: total=%d added=%d updated=%d removed=%d embedded=%d",
        total, added, updated, len(stale_keys), embedded,
    )
    return {
        "total": total,
        "added": added,
        "updated": updated,
        "removed": len(stale_keys),
        "embedded": embedded,
    }
