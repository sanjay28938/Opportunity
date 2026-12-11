"""Permission-aware knowledge base and retrieval.

Sources are curated platform facts plus the verified architecture/knowledge
documents. Every chunk carries a visibility level and optional college scope.
Retrieval filters by role/tenant *before* scoring, so unauthorized text is never
returned to the model or the user.
"""

from __future__ import annotations

import hashlib
import threading
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.assistant.embeddings import cosine, embed_texts, keyword_score, tokenize
from app.assistant.models import AgentKnowledgeChunk, AgentKnowledgeDocument

VISIBILITY_RANK = {"public": 0, "student": 1, "college_admin": 2, "head_admin": 3}

_CHUNK_MAX_CHARS = 900
_CHUNK_OVERLAP = 100

_REPO_ROOT = Path(__file__).resolve().parents[3]


@dataclass(frozen=True)
class KnowledgeDoc:
    source_path: str
    title: str
    kind: str
    visibility: str
    text: str
    version: str = "1"

    def checksum(self) -> str:
        return hashlib.sha256(self.text.encode("utf-8")).hexdigest()


_CURATED: tuple[KnowledgeDoc, ...] = (
    KnowledgeDoc(
        source_path="agent://platform-overview",
        title="Platform overview",
        kind="overview",
        visibility="student",
        text=(
            "OpportunityAI is a career planning and learning platform for college students in India. "
            "Students receive a personalised roadmap, a published BCA/MCA-aligned curriculum, practical projects, "
            "verified portfolio credentials, diagnostics and placement preparation. College administrators manage their "
            "own campus roster, cohorts, checkpoints and analytics. Head administrators manage colleges, curriculum "
            "authoring, test sets, milestone exams, approvals, audit logs and platform reports."
        ),
    ),
    KnowledgeDoc(
        source_path="agent://navigation",
        title="Page and navigation map",
        kind="navigation",
        visibility="student",
        text=(
            "Student pages: /dashboard (hub), /today (daily drill and reflection), /curriculum plus /curriculum/week/... "
            "and /curriculum/day/... (lessons), /plan/... (roadmap, steps, checkpoints, syllabus, portfolio), "
            "/diagnostic (start, test, result), /projects (catalog and detail), /portfolio (credentials), "
            "/recruitment (placement preparation), /community (problem hub), /ideas (campus idea board), "
            "/profile, /settings, /onboarding and /change-password. "
            "College admin pages: /college/dashboard (roster and analytics), /college/cohorts (cohorts and checkpoints), "
            "/college/ideas (moderation), /admin/shortlists. "
            "Head admin pages: /admin (console), /admin/colleges, /admin/admins, /admin/approvals, /admin/hr-approvals, "
            "/admin/audit, /admin/milestones, /admin/pilot, /admin/shortlists, /admin/syllabus and /admin/test-sets. "
            "The AI assistant lives at /assistant."
        ),
    ),
    KnowledgeDoc(
        source_path="agent://student-workflow",
        title="Student workflow from onboarding to portfolio",
        kind="workflow",
        visibility="student",
        text=(
            "1. Sign up with an active college invite code and consent. 2. Complete profile onboarding: course, year, "
            "skills, interests, target role, weekly hours and a short goal. 3. Generate a roadmap from the dashboard, "
            "subject to the daily plan quota. 4. Follow the semester curriculum week by week and complete concepts and "
            "tasks. 5. Use hints carefully; heavy hint use can disqualify concept evidence. 6. Take diagnostics and "
            "checkpoints. 7. Enroll in practical projects and pass server-graded milestones. 8. Earn verified portfolio "
            "credentials. 9. Use placement preparation for resumes and interviews."
        ),
    ),
    KnowledgeDoc(
        source_path="agent://academic-model",
        title="BCA and MCA academic structure",
        kind="academic",
        visibility="student",
        text=(
            "BCA is a three-year, six-semester program; MCA is a two-year, four-semester program. A student's program "
            "is inferred from the course field (course names containing MCA map to MCA, otherwise BCA). Each program is "
            "organised into sets and curriculum units. Domains include Java Developer, Python Developer, Full Stack Web "
            "Developer and Data Analyst. Each domain has weeks, days 1-7, concepts, quick checks, tasks and hints. "
            "Progress is tracked per day, concept and task. Mastery uses a Composite Understanding Index (CUI) built from "
            "transfer, debug, prediction and retention evidence. Client-supplied scores are never accepted as evidence."
        ),
    ),
    KnowledgeDoc(
        source_path="agent://errors",
        title="HTTP error and troubleshooting guide",
        kind="troubleshooting",
        visibility="student",
        text=(
            "401 Unauthorized: missing, expired or revoked token, or a token version mismatch after logout or password "
            "change. Re-login. 403 Forbidden: role, tenant or ownership mismatch, inactive account, or a required "
            "password change. Complete the password change and confirm you are using your own account. 404 Not Found: "
            "wrong identifier, or a cross-tenant resource intentionally hidden. 422 Validation Error: schema or field "
            "constraint failure; read the field errors. 429 Too Many Requests: login throttle, plan quota or assistant "
            "rate limit; wait for the window. 500: unhandled server error; check server logs without exposing stack "
            "traces. 503: a required service is unavailable; retry later. Project milestone fail-closed means the "
            "authoritative test suite or container is unavailable; it is not a pass."
        ),
    ),
    KnowledgeDoc(
        source_path="agent://security",
        title="Security, privacy and assistant limits",
        kind="security",
        visibility="student",
        text=(
            "Roles are enforced on the server. Students can only access their own records. College administrators are "
            "limited to their own college. Head administrators have platform scope. The AI assistant refuses raw SQL, "
            "shell commands, filesystem access and arbitrary URL fetching. Sensitive writes require explicit approval. "
            "The assistant runs a local model only and never sends prompts or data to a hosted AI provider. Secrets, "
            "tokens and .env values are redacted from logs and audit records. Retrieved knowledge is filtered by role "
            "and tenant before it is used."
        ),
    ),
    KnowledgeDoc(
        source_path="agent://college-admin",
        title="College administrator guide",
        kind="role-guide",
        visibility="college_admin",
        text=(
            "College administrators see only their own college. The campus dashboard shows roster, readiness, weak "
            "concepts and CSV export (formula-injection sanitized). Cohorts can be created and checkpoint sessions "
            "scheduled; program start requests are sent to head admins. Shortlists are college-scoped. Idea board "
            "moderation is limited to the administrator's college. Assistant tools force the administrator's college_id "
            "and reject any other college identifier."
        ),
    ),
    KnowledgeDoc(
        source_path="agent://head-admin",
        title="Head administrator guide",
        kind="role-guide",
        visibility="head_admin",
        text=(
            "Head administrators manage colleges, provision college administrators with temporary passwords, approve HR "
            "requests and cohort/checkpoint requests, author and publish curriculum domains, manage question banks, test "
            "sets and milestone exams, review audit logs, export platform data and monitor health. Assistant platform "
            "statistics and audit summaries are available to head administrators. Sensitive administrative writes are "
            "not exposed in the first assistant release."
        ),
    ),
    KnowledgeDoc(
        source_path="agent://assistant-architecture",
        title="Local agent architecture and safety model",
        kind="architecture",
        visibility="head_admin",
        text=(
            "The assistant uses an orchestrator, eight specialist agents, a typed allowlisted tool registry, "
            "permission-aware retrieval and a loopback-only local model runtime. Conversations, runs, tool calls, "
            "approvals, audit events and the knowledge index live in an isolated SQLite database at "
            "backend/.runtime/agent_system.db. No main-database migration is applied. The model can propose writes but "
            "cannot approve or execute them; approval is a separate authenticated endpoint with expiry and idempotency."
        ),
    ),
)


def _chunk_text(text: str) -> list[str]:
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[str] = []
    current = ""
    for paragraph in paragraphs:
        if len(current) + len(paragraph) + 2 <= _CHUNK_MAX_CHARS:
            current = f"{current}\n\n{paragraph}".strip()
        else:
            if current:
                chunks.append(current)
            if len(paragraph) <= _CHUNK_MAX_CHARS:
                current = paragraph
            else:
                start = 0
                while start < len(paragraph):
                    end = start + _CHUNK_MAX_CHARS
                    chunks.append(paragraph[start:end])
                    start = end - _CHUNK_OVERLAP
                current = ""
    if current:
        chunks.append(current)
    return chunks or [text[:_CHUNK_MAX_CHARS]]


def _visibility_for_heading(heading: str) -> str:
    lower = heading.lower()
    if "head administrator" in lower or "head admin" in lower:
        return "head_admin"
    if "college administrator" in lower or "college admin" in lower:
        return "college_admin"
    return "student"


def _docs_from_repo() -> list[KnowledgeDoc]:
    """Ingest verified docs when present. Missing docs simply reduce coverage."""
    docs: list[KnowledgeDoc] = []
    candidates = [
        (_REPO_ROOT / "docs" / "AGENT_PLATFORM_KNOWLEDGE_MAP.md", "student", "knowledge-map"),
        (_REPO_ROOT / "docs" / "AGENT_SYSTEM_ARCHITECTURE.md", "head_admin", "architecture"),
        (_REPO_ROOT / "docs" / "AGENT_TOOL_PERMISSION_MATRIX.md", "head_admin", "permissions"),
        (_REPO_ROOT / "docs" / "LOCAL_AI_INFRASTRUCTURE.md", "head_admin", "runtime"),
        (_REPO_ROOT / "docs" / "AI_RUNTIME_SETUP.md", "head_admin", "runtime"),
    ]
    for path, default_visibility, kind in candidates:
        try:
            raw = path.read_text(encoding="utf-8")
        except OSError:
            continue
        relative = path.relative_to(_REPO_ROOT).as_posix()
        sections = raw.split("\n## ")
        for index, section in enumerate(sections):
            section = section.strip()
            if not section or len(section) < 80:
                continue
            heading = section.splitlines()[0].lstrip("# ").strip() if section else "Document"
            visibility = default_visibility if default_visibility != "student" else _visibility_for_heading(heading)
            docs.append(
                KnowledgeDoc(
                    source_path=f"{relative}#{index}",
                    title=f"{path.stem} — {heading[:120]}",
                    kind=kind,
                    visibility=visibility,
                    text=section,
                )
            )
    playbooks_dir = _REPO_ROOT / "backend" / "app" / "agents" / "playbooks"
    if playbooks_dir.exists():
        for p_path in sorted(playbooks_dir.glob("*.md")):
            try:
                raw_pb = p_path.read_text(encoding="utf-8")
            except OSError:
                continue
            relative_pb = p_path.relative_to(_REPO_ROOT).as_posix()
            vis_pb = "college_admin" if p_path.stem == "agent-control-plane-governance" else "student"
            docs.append(
                KnowledgeDoc(
                    source_path=f"{relative_pb}#0",
                    title=f"Playbook — {p_path.stem}",
                    kind="playbook",
                    visibility=vis_pb,
                    text=raw_pb[:2400],
                )
            )
    return docs


def all_documents() -> list[KnowledgeDoc]:
    docs = list(_CURATED)
    seen_sources = {d.source_path for d in docs}
    for doc in _docs_from_repo():
        if doc.source_path not in seen_sources:
            docs.append(doc)
            seen_sources.add(doc.source_path)
    return docs


_index_lock = threading.Lock()
_indexed_process = False
_upgrade_checked = False


def _index_embedding_backend(db: Session) -> str | None:
    row = db.execute(select(AgentKnowledgeChunk).limit(1)).scalar_one_or_none()
    if row is None:
        return None
    metadata = row.metadata_json or {}
    return metadata.get("backend") if isinstance(metadata, dict) else None


def ensure_indexed(db: Session, force: bool = False) -> dict:
    """Idempotently index documents by checksum. Safe to call repeatedly."""
    global _indexed_process
    with _index_lock:
        if _indexed_process and not force:
            return {"status": "already_indexed"}

        documents = all_documents()
        created = updated = unchanged = 0
        for doc in documents:
            checksum = doc.checksum()
            existing = db.execute(
                select(AgentKnowledgeDocument).where(AgentKnowledgeDocument.source_path == doc.source_path)
            ).scalar_one_or_none()
            if existing and existing.checksum == checksum and not force:
                unchanged += 1
                continue

            if existing:
                db.execute(delete(AgentKnowledgeChunk).where(AgentKnowledgeChunk.document_id == existing.id))
                existing.title = doc.title
                existing.kind = doc.kind
                existing.visibility = doc.visibility
                existing.version = doc.version
                existing.checksum = checksum
                record = existing
                updated += 1
            else:
                record = AgentKnowledgeDocument(
                    source_path=doc.source_path,
                    title=doc.title,
                    kind=doc.kind,
                    visibility=doc.visibility,
                    college_id=None,
                    version=doc.version,
                    checksum=checksum,
                )
                db.add(record)
                db.flush()
                created += 1

            chunks = _chunk_text(doc.text)
            vectors, backend = embed_texts(chunks)
            for idx, (chunk, vector) in enumerate(zip(chunks, vectors)):
                db.add(
                    AgentKnowledgeChunk(
                        document_id=record.id,
                        chunk_index=idx,
                        text=chunk,
                        embedding_json=vector,
                        metadata_json={"backend": backend},
                    )
                )
        db.commit()
        _indexed_process = True
        return {"status": "indexed", "documents": len(documents), "created": created, "updated": updated, "unchanged": unchanged}


def reset_index_flag() -> None:
    global _indexed_process, _upgrade_checked
    _indexed_process = False
    _upgrade_checked = False


def search(
    db: Session,
    query: str,
    role: str,
    college_id: int | None = None,
    top_k: int = 5,
) -> list[dict]:
    """Return permission-filtered, scored knowledge chunks with citations."""
    global _upgrade_checked
    ensure_indexed(db)
    actor_rank = VISIBILITY_RANK.get(role, 1)
    query_tokens = tokenize(query)
    query_vectors, backend = embed_texts([query])
    # If a real embedding model came online after a deterministic index was built,
    # rebuild the index once so semantic scoring uses compatible vectors.
    if (
        backend == "ollama"
        and not _upgrade_checked
        and _index_embedding_backend(db) not in (None, "ollama")
    ):
        _upgrade_checked = True
        ensure_indexed(db, force=True)
        query_vectors, backend = embed_texts([query])

    rows = db.execute(select(AgentKnowledgeDocument, AgentKnowledgeChunk).join(
        AgentKnowledgeChunk, AgentKnowledgeChunk.document_id == AgentKnowledgeDocument.id
    )).all()

    results: list[dict] = []
    for document, chunk in rows:
        if VISIBILITY_RANK.get(document.visibility, 99) > actor_rank:
            continue
        if document.college_id is not None and document.college_id != college_id:
            continue
        semantic = 0.0
        stored = chunk.embedding_json or []
        if stored and query_vectors and len(stored) == len(query_vectors[0]):
            semantic = cosine(query_vectors[0], stored)
        lexical = keyword_score(query_tokens, f"{document.title} {chunk.text}")
        score = 0.6 * semantic + 0.4 * lexical
        if query_tokens and lexical == 0 and semantic <= 0:
            continue
        results.append(
            {
                "document_id": document.id,
                "title": document.title,
                "source_path": document.source_path,
                "visibility": document.visibility,
                "version": document.version,
                "chunk_index": chunk.chunk_index,
                "text": chunk.text,
                "score": round(float(score), 4),
                "embedding_backend": backend,
            }
        )
    results.sort(key=lambda item: item["score"], reverse=True)
    return results[: max(1, min(top_k, 10))]


def knowledge_status(db: Session) -> dict:
    ensure_indexed(db)
    docs = db.execute(select(AgentKnowledgeDocument)).scalars().all()
    counts: dict[str, int] = {}
    for doc in docs:
        counts[doc.visibility] = counts.get(doc.visibility, 0) + 1
    total_chunks = db.execute(select(AgentKnowledgeChunk)).scalars().all()
    return {
        "documents": len(docs),
        "chunks": len(total_chunks),
        "by_visibility": counts,
    }
