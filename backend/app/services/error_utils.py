"""Centralized safe HTTP error construction and internal-detail scrubbing (SEC-014)."""

from __future__ import annotations

import logging
import re
from fastapi import HTTPException

_SENSITIVE_DETAIL_PATTERNS = (
    re.compile(r"[a-zA-Z]:\\", re.IGNORECASE),
    re.compile(r"/(app|backend|src|users|var|tmp|etc)/", re.IGNORECASE),
    re.compile(r"\b(traceback|sqlalchemy|sqlite3|select\s+.+\s+from|insert\s+into|integrityerror|operationalerror)\b", re.IGNORECASE),
    re.compile(r"\b(secret_key|bearer\s+|eyJ[a-zA-Z0-9_-]{8,})", re.IGNORECASE),
    re.compile(r"\bline\s+\d+\b", re.IGNORECASE),
)


def safe_http_exception(
    status_code: int,
    public_detail: str,
    exc: Exception,
    *,
    logger: logging.Logger,
    context: str,
) -> HTTPException:
    """Logs exception diagnostics server-side and returns a static, non-leaking HTTPException."""
    if status_code >= 500:
        logger.error("%s [%s]: %s", context, type(exc).__name__, str(exc)[:300])
    else:
        logger.warning("%s [%s]: %s", context, type(exc).__name__, str(exc)[:300])
    return HTTPException(status_code=status_code, detail=public_detail)


def safe_validation_detail(
    exc: Exception,
    *,
    fallback: str,
    logger: logging.Logger,
    context: str,
    max_len: int = 200,
) -> str:
    """Returns a client-safe domain validation message, replacing any internal/path/SQL/stack text with fallback."""
    raw = str(exc).strip()
    if not raw or len(raw) > max_len or "\n" in raw or "\r" in raw:
        logger.warning("%s suppressed unsafe/multiline validation error [%s]", context, type(exc).__name__)
        return fallback
    for pat in _SENSITIVE_DETAIL_PATTERNS:
        if pat.search(raw):
            logger.warning("%s suppressed internal detail pattern [%s]", context, type(exc).__name__)
            return fallback
    return raw
