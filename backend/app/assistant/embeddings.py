"""Embedding helpers with a deterministic offline fallback.

Uses a local embedding model when available (Ollama). If not, a deterministic
hashed bag-of-words embedding keeps retrieval functional without any downloads.
"""

from __future__ import annotations

import hashlib
import math
import re
import threading
import time
import urllib.request
import json

from app.assistant.settings import assistant_settings

_DIM = 256
# Keep each Ollama request short enough for the per-call timeout. A full
# knowledge index (~100 chunks) takes far longer than a single small batch.
_EMBED_BATCH_SIZE = 24
_TOKEN_RE = re.compile(r"[a-z0-9]+", re.I)
_STOPWORDS = frozenset(
    "a an the and or but if then else of to in on for with without at by from is are was were be been "
    "this that these those it its as i you we they he she them us our your my me do does did how what "
    "why when where which who can could should would will shall may might".split()
)

_embed_lock = threading.Lock()
_embed_state: dict = {"checked_at": 0.0, "available": None}


def tokenize(text: str) -> list[str]:
    tokens = [t.lower() for t in _TOKEN_RE.findall(text or "")]
    return [t for t in tokens if t not in _STOPWORDS and len(t) > 1]


def deterministic_embedding(text: str) -> list[float]:
    """Stable hashed embedding. Same text always yields the same vector."""
    vec = [0.0] * _DIM
    tokens = tokenize(text)
    if not tokens:
        return vec
    for token in tokens:
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        idx = int.from_bytes(digest[:4], "big") % _DIM
        sign = 1.0 if digest[4] % 2 == 0 else -1.0
        vec[idx] += sign
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def _ollama_embed(texts: list[str]) -> list[list[float]] | None:
    url = f"{assistant_settings.model_base_url}/api/embed"
    payload = {"model": assistant_settings.EMBEDDING_MODEL, "input": texts}
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=min(15.0, assistant_settings.REQUEST_TIMEOUT_S)) as resp:  # noqa: S310
        data = json.loads(resp.read().decode("utf-8", errors="replace"))
    embeddings = data.get("embeddings")
    if isinstance(embeddings, list) and len(embeddings) == len(texts):
        return [[float(x) for x in vec] for vec in embeddings]
    return None


def embed_texts(texts: list[str]) -> tuple[list[list[float]], str]:
    """Return (vectors, backend). Falls back deterministically on any failure."""
    if not texts:
        return [], "deterministic"
    if (assistant_settings.MODEL_PROVIDER or "").lower() == "deterministic":
        return [deterministic_embedding(t) for t in texts], "deterministic"

    with _embed_lock:
        available = _embed_state["available"]
        checked_at = _embed_state["checked_at"]
        if available is False and (time.monotonic() - checked_at) < 60:
            return [deterministic_embedding(t) for t in texts], "deterministic"
    try:
        vectors: list[list[float]] = []
        for start in range(0, len(texts), _EMBED_BATCH_SIZE):
            batch = texts[start:start + _EMBED_BATCH_SIZE]
            partial = _ollama_embed(batch)
            if not partial:
                vectors = []
                break
            vectors.extend(partial)
        if len(vectors) == len(texts):
            with _embed_lock:
                _embed_state.update({"checked_at": time.monotonic(), "available": True})
            return vectors, "ollama"
    except Exception:
        pass
    with _embed_lock:
        _embed_state.update({"checked_at": time.monotonic(), "available": False})
    return [deterministic_embedding(t) for t in texts], "deterministic"


def embedding_status() -> dict:
    with _embed_lock:
        available = _embed_state["available"]
    return {
        "model": assistant_settings.EMBEDDING_MODEL,
        "backend": "ollama" if available else "deterministic",
        "model_available": bool(available),
    }


def cosine(a: list[float], b: list[float]) -> float:
    if not a or not b:
        return 0.0
    length = min(len(a), len(b))
    dot = sum(a[i] * b[i] for i in range(length))
    na = math.sqrt(sum(x * x for x in a[:length]))
    nb = math.sqrt(sum(x * x for x in b[:length]))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def keyword_score(query_tokens: list[str], text: str) -> float:
    if not query_tokens:
        return 0.0
    tokens = set(tokenize(text))
    if not tokens:
        return 0.0
    matched = sum(1 for t in query_tokens if t in tokens)
    return matched / (len(query_tokens) ** 0.5)
