"""Permission-Aware Local Hybrid RAG Retriever (SQLite FTS5 + Optional Local Embeddings)."""

from __future__ import annotations

import math
import re
from typing import Any

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.agents.knowledge.indexer import get_knowledge_chunk_count, reindex_platform_knowledge
from app.agents.safety import AGENT_ALLOWED_ROLES
from app.agents.schemas import KnowledgeCitation
from app.ai.local_client import LocalAIClient
from app.models.agent import AgentKnowledgeChunk

_TOKEN_RE = re.compile(r"[a-zA-Z0-9_]{2,}")


def _tokenize_query(query: str) -> list[str]:
    seen: list[str] = []
    for tok in _TOKEN_RE.findall((query or "").lower()):
        if tok not in seen:
            seen.append(tok)
    return seen[:12]


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(float(x) * float(y) for x, y in zip(a, b))
    if not math.isfinite(dot):
        return 0.0
    return max(0.0, min(1.0, dot))


def ensure_indexed(db: Session) -> None:
    """Lazily builds FTS5 knowledge index if empty (zero external API required)."""
    if get_knowledge_chunk_count(db) == 0:
        reindex_platform_knowledge(db, compute_embeddings=False)


def retrieve_knowledge(
    db: Session,
    query: str,
    role: str,
    *,
    category: str | None = None,
    limit: int = 5,
    use_embeddings: bool = False,
) -> list[KnowledgeCitation]:
    """Retrieves verified platform knowledge filtered strictly by caller role."""
    if role not in AGENT_ALLOWED_ROLES:
        return []

    ensure_indexed(db)
    tokens = _tokenize_query(query)
    if not tokens:
        return []

    conn = db.connection()
    is_sqlite = getattr(conn.dialect, "name", "") == "sqlite"

    candidates: list[tuple[AgentKnowledgeChunk, float]] = []
    if is_sqlite:
        fts_query = " OR ".join(f'"{t}"' for t in tokens)
        sql = (
            "SELECT c.id, -bm25(agent_knowledge_fts) AS rank_score "
            "FROM agent_knowledge_fts f "
            "JOIN agent_knowledge_chunks c ON c.doc_key = f.doc_key "
            "WHERE agent_knowledge_fts MATCH :q "
        )
        params: dict[str, Any] = {"q": fts_query}
        if category:
            sql += "AND c.category = :cat "
            params["cat"] = category
        sql += "ORDER BY bm25(agent_knowledge_fts) ASC LIMIT 40"
        rows = db.execute(text(sql), params).fetchall()
        id_to_score = {int(r[0]): float(r[1]) for r in rows}
        if id_to_score:
            chunks = db.execute(
                select(AgentKnowledgeChunk).where(AgentKnowledgeChunk.id.in_(list(id_to_score.keys())))
            ).scalars().all()
            for ch in chunks:
                if role in (ch.visibility_roles_json or []):
                    candidates.append((ch, max(0.1, id_to_score.get(ch.id, 0.1))))

    # Fallback token scan if FTS returned nothing (or non-sqlite)
    if not candidates:
        stmt = select(AgentKnowledgeChunk)
        if category:
            stmt = stmt.where(AgentKnowledgeChunk.category == category)
        all_chunks = db.execute(stmt).scalars().all()
        for ch in all_chunks:
            if role not in (ch.visibility_roles_json or []):
                continue
            hay = f"{ch.section_title} {ch.content}".lower()
            hits = sum(1 for t in tokens if t in hay)
            if hits > 0:
                candidates.append((ch, float(hits) / len(tokens)))

    if not candidates:
        return []

    query_vec: list[float] | None = None
    if use_embeddings and any(c.embedding_json for c, _ in candidates):
        query_vec = LocalAIClient().embed_text(query)

    max_lex = max(score for _, score in candidates) or 1.0
    rescored: list[tuple[AgentKnowledgeChunk, float]] = []
    for ch, lex_score in candidates:
        lex_norm = min(1.0, lex_score / max_lex)
        if query_vec is not None and ch.embedding_json:
            sem = _cosine_similarity(query_vec, ch.embedding_json)
            combined = 0.65 * lex_norm + 0.35 * sem
        else:
            combined = lex_norm
        rescored.append((ch, round(combined, 4)))

    rescored.sort(key=lambda pair: pair[1], reverse=True)
    results: list[KnowledgeCitation] = []
    for ch, score in rescored[: max(1, min(limit, 10))]:
        excerpt = ch.content[:320].strip()
        if len(ch.content) > 320:
            excerpt += "..."
        results.append(
            KnowledgeCitation(
                doc_key=ch.doc_key,
                title=ch.section_title,
                source_path=ch.source_path,
                category=ch.category,
                excerpt=excerpt,
                verified_fact=True,
                score=score,
            )
        )
    return results
