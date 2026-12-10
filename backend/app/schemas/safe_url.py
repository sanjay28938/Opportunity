"""Shared URL protocol validation helpers for backend API request schemas (SEC-010)."""

import html
import re
from urllib.parse import unquote, urlsplit

_CONTROL_CHARS_RE = re.compile(r"[\x00-\x1f\x7f-\x9f]")
_WHITESPACE_RE = re.compile(r"\s")
_SCHEME_PREFIX_RE = re.compile(r"^([a-zA-Z][a-zA-Z0-9+.-]*):")
_DANGEROUS_SCHEMES = frozenset({"javascript", "vbscript", "data", "file", "blob", "about"})


def _contains_obfuscated_unsafe_scheme(raw: str) -> bool:
    """Checks raw, HTML-unescaped, and percent-decoded variants for dangerous URI schemes."""
    variants = [raw]
    decoded = raw
    for _ in range(2):
        next_dec = html.unescape(unquote(decoded))
        if next_dec == decoded:
            break
        variants.append(next_dec)
        decoded = next_dec

    for candidate in variants:
        collapsed = _CONTROL_CHARS_RE.sub("", _WHITESPACE_RE.sub("", candidate)).lower()
        m = _SCHEME_PREFIX_RE.match(collapsed)
        if m and m.group(1) in _DANGEROUS_SCHEMES:
            return True
    return False


def validate_safe_http_url(
    value: str | None,
    *,
    field_name: str = "URL",
    allow_empty: bool = False,
) -> str | None:
    """Enforces explicit http:// or https:// URL schemes while rejecting control/whitespace/encoded bypasses."""
    if value is None:
        return None
    if _CONTROL_CHARS_RE.search(value):
        raise ValueError(f"{field_name} must not contain control characters.")

    cleaned = value.strip()
    if not cleaned:
        if allow_empty:
            return None
        raise ValueError(f"{field_name} cannot be empty.")

    if _WHITESPACE_RE.search(cleaned):
        raise ValueError(f"{field_name} must be a valid http:// or https:// URL without embedded whitespace.")

    if _contains_obfuscated_unsafe_scheme(cleaned):
        raise ValueError(f"{field_name} uses a prohibited URL scheme; only http:// and https:// are permitted.")

    parsed = urlsplit(cleaned)
    scheme = (parsed.scheme or "").lower()
    if scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError(f"{field_name} must be a valid http:// or https:// URL.")

    return cleaned


def validate_meeting_link_or_location(value: str | None, mode: str | None) -> str | None:
    """Validates interview meeting links strictly against http/https when online or URL-like."""
    if value is None:
        return None
    if _CONTROL_CHARS_RE.search(value):
        raise ValueError("meeting_link_or_location must not contain control characters.")

    cleaned = value.strip()
    if not cleaned:
        raise ValueError("meeting_link_or_location cannot be empty.")

    if _contains_obfuscated_unsafe_scheme(cleaned):
        raise ValueError("meeting_link_or_location uses a prohibited URL scheme; only http:// and https:// are permitted.")

    normalized_mode = (mode or "online").strip().lower()
    is_url_like = "://" in cleaned or bool(_SCHEME_PREFIX_RE.match(_WHITESPACE_RE.sub("", cleaned)))
    if normalized_mode == "online" or is_url_like:
        return validate_safe_http_url(cleaned, field_name="meeting_link_or_location", allow_empty=False)

    return cleaned
