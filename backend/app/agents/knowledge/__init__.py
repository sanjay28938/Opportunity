"""Local permission-filtered RAG knowledge indexer and retriever."""

from app.agents.knowledge.indexer import reindex_platform_knowledge, get_knowledge_chunk_count
from app.agents.knowledge.retriever import ensure_indexed, retrieve_knowledge

__all__ = [
    "reindex_platform_knowledge",
    "get_knowledge_chunk_count",
    "ensure_indexed",
    "retrieve_knowledge",
]
