"""Shared CSV export formatting and formula-injection sanitization utilities (SEC-012)."""

import csv
import io
import math
import re
import unicodedata
from typing import Any, Iterable, Sequence

_FORMULA_PREFIX_CHARS = frozenset({"=", "+", "-", "@"})
_DANGEROUS_DIRECT_PREFIX_CHARS = frozenset({"=", "+", "-", "@", "\t", "\r", "\n"})
# Matches plain negative decimal/integer literals only (never formulas like -1+1 or -SUM(1,2))
_PLAIN_NEGATIVE_NUMBER_RE = re.compile(r"^-\d+(?:\.\d+)?$")


def _is_whitespace_or_control(ch: str) -> bool:
    return ch.isspace() or unicodedata.category(ch) in ("Cc", "Cf")


def sanitize_csv_cell(value: Any) -> Any:
    """Neutralizes spreadsheet formula payloads while preserving numbers, dates, IDs, and plain text.

    Prefixes any string starting with dangerous formula triggers ('=', '+', '-', '@', '\\t', '\\r', '\\n')
    — including after leading whitespace or Unicode/ASCII control/format characters — with a single
    quote ('), while leaving true numeric ints/floats and plain finite negative number strings untouched.
    """
    if value is None:
        return ""
    if isinstance(value, bool):
        return value
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return value if math.isfinite(value) else ""

    text = str(value)
    if not text:
        return text

    if _PLAIN_NEGATIVE_NUMBER_RE.fullmatch(text):
        return text

    if text[0] in _DANGEROUS_DIRECT_PREFIX_CHARS:
        return "'" + text

    # Inspect first non-whitespace, non-control character to catch obfuscated triggers (" =CMD", "\x0b+1", "\ufeff=1")
    for ch in text:
        if _is_whitespace_or_control(ch):
            continue
        if ch in _FORMULA_PREFIX_CHARS:
            return "'" + text
        break
    else:
        # String consists solely of whitespace/control chars; quote if control chars present
        if any(unicodedata.category(c) in ("Cc", "Cf") for c in text):
            return "'" + text

    return text


def sanitize_csv_row(row: Sequence[Any]) -> list[Any]:
    """Applies sanitize_csv_cell to every value in a CSV row."""
    return [sanitize_csv_cell(cell) for cell in row]


def write_sanitized_csv(headers: Sequence[str], rows: Iterable[Sequence[Any]]) -> str:
    """Serializes headers and sanitized data rows using standard Excel CSV quoting."""
    output = io.StringIO(newline="")
    writer = csv.writer(output, dialect="excel", quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
    writer.writerow(sanitize_csv_row(headers))
    for row in rows:
        writer.writerow(sanitize_csv_row(row))
    return output.getvalue()
