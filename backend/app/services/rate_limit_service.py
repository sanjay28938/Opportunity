"""Persistent multi-worker login throttling backed by local SQLite (SEC-014 / SEC-014A).

Uses stdlib sqlite3 in WAL mode with BEGIN IMMEDIATE locking so multiple Uvicorn
worker processes share state reliably across restarts without modifying the Main
application database schema or introducing paid/external services.

IP Policy:
- IPv4 addresses canonicalize to exact host (/32).
- IPv4-mapped IPv6 addresses unwrap to canonical IPv4 (/32).
- Loopback IPv6 (::1) canonicalizes to exact '::1'.
- Routable IPv6 addresses group by canonical /64 network prefix to block SLAAC
  interface-ID rotation bypasses while isolating distinct /64 allocations.
"""

from __future__ import annotations

import hashlib
import ipaddress
import json
import logging
import os
import sqlite3
import time
import unicodedata
from pathlib import Path
from fastapi import Request

from app.config import settings

logger = logging.getLogger("opportunity.rate_limit")

MAX_LOGIN_FAILURES_PER_PAIR = 5
MAX_LOGIN_FAILURES_PER_IP = 20
LOGIN_LOCKOUT_SECONDS = 300
MAX_THROTTLE_ROWS = 10000
HARD_MAX_THROTTLE_ROWS = 20000


class ThrottleUnavailableError(RuntimeError):
    """Raised when the persistent login throttle store cannot safely enforce limits."""


def normalize_email_identifier(email: str) -> str:
    """Safely Unicode-normalizes and lowercases an email identifier."""
    return unicodedata.normalize("NFKC", email or "").strip().lower()


def _hash_identifier(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()[:32]


def canonicalize_client_ip(raw_ip: str) -> str:
    """Canonicalizes IPv4, IPv4-mapped IPv6, and IPv6 addresses into consistent throttle identifiers."""
    cleaned = (raw_ip or "").strip()
    if cleaned.startswith("[") and "]" in cleaned:
        cleaned = cleaned[1 : cleaned.index("]")]
    if "%" in cleaned:
        cleaned = cleaned.split("%", 1)[0]
    if not cleaned:
        return "unknown"

    try:
        addr = ipaddress.ip_address(cleaned)
    except ValueError:
        return cleaned.lower()[:64] or "unknown"

    if isinstance(addr, ipaddress.IPv6Address):
        if addr.ipv4_mapped is not None:
            return addr.ipv4_mapped.compressed
        if addr.is_loopback:
            return "::1"
        net64 = ipaddress.IPv6Network(f"{addr.compressed}/64", strict=False)
        return str(net64)

    return addr.compressed


def _is_trusted_proxy_ip(raw_host: str) -> bool:
    configured = [item.strip() for item in (settings.TRUSTED_PROXY_IPS or "").split(",") if item.strip()]
    if not configured:
        return False

    host_clean = (raw_host or "").strip()
    if host_clean.startswith("[") and "]" in host_clean:
        host_clean = host_clean[1 : host_clean.index("]")]
    if "%" in host_clean:
        host_clean = host_clean.split("%", 1)[0]

    try:
        peer_addr = ipaddress.ip_address(host_clean)
        if isinstance(peer_addr, ipaddress.IPv6Address) and peer_addr.ipv4_mapped is not None:
            peer_addr = peer_addr.ipv4_mapped
    except ValueError:
        return host_clean.lower() in {c.lower() for c in configured}

    for entry in configured:
        try:
            if "/" in entry:
                if peer_addr in ipaddress.ip_network(entry, strict=False):
                    return True
            else:
                proxy_addr = ipaddress.ip_address(entry)
                if isinstance(proxy_addr, ipaddress.IPv6Address) and proxy_addr.ipv4_mapped is not None:
                    proxy_addr = proxy_addr.ipv4_mapped
                if peer_addr == proxy_addr:
                    return True
        except ValueError:
            continue
    return False


def extract_client_ip(request: Request) -> str:
    """Extracts and canonicalizes client IP, honoring X-Forwarded-For only from trusted proxies."""
    direct_host = (request.client.host if request.client and request.client.host else "") or "unknown"
    if settings.TRUST_PROXY_HEADERS and _is_trusted_proxy_ip(direct_host):
        forwarded_for = request.headers.get("x-forwarded-for", "")
        if forwarded_for:
            hops = [h.strip() for h in forwarded_for.split(",") if h.strip()]
            # Walk right-to-left skipping trusted proxies to avoid client-spoofed leftmost entries
            for hop in reversed(hops):
                hop_clean = hop[1 : hop.index("]")] if hop.startswith("[") and "]" in hop else hop
                if "%" in hop_clean:
                    hop_clean = hop_clean.split("%", 1)[0]
                try:
                    ipaddress.ip_address(hop_clean)
                except ValueError:
                    continue
                if not _is_trusted_proxy_ip(hop_clean):
                    return canonicalize_client_ip(hop_clean)
    return canonicalize_client_ip(direct_host)


def _restrict_file_permissions(path: Path, mode: int) -> None:
    if os.name == "nt":
        return
    try:
        if path.exists():
            os.chmod(path, mode)
    except OSError:
        pass


def _get_db_path() -> Path:
    try:
        path = Path(settings.resolved_auth_throttle_db_path)
    except ValueError as exc:
        logger.error("Invalid throttle DB path configuration: %s", exc)
        raise ThrottleUnavailableError("Invalid throttle configuration.") from exc

    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        _restrict_file_permissions(path.parent, 0o700)
    except OSError as exc:
        logger.error("Failed preparing throttle DB directory: %s", type(exc).__name__)
        raise ThrottleUnavailableError("Throttle storage unavailable.") from exc
    return path


_INITIALIZED_DB_PATHS: set[str] = set()


def _connect(db_path: Path) -> sqlite3.Connection:
    resolved = str(db_path.resolve())
    try:
        conn = sqlite3.connect(resolved, timeout=10.0, isolation_level=None)
        conn.execute("PRAGMA busy_timeout = 5000")

        if resolved not in _INITIALIZED_DB_PATHS:
            for attempt in range(5):
                try:
                    conn.execute("PRAGMA journal_mode=WAL")
                    conn.execute("PRAGMA synchronous=NORMAL")
                    conn.execute(
                        """
                        CREATE TABLE IF NOT EXISTS login_throttle (
                            scope_key TEXT PRIMARY KEY,
                            attempts_json TEXT NOT NULL,
                            is_locked INTEGER NOT NULL DEFAULT 0,
                            updated_at REAL NOT NULL
                        )
                        """
                    )
                    cols = {
                        row[1]
                        for row in conn.execute("PRAGMA table_info(login_throttle)").fetchall()
                    }
                    if "is_locked" not in cols:
                        conn.execute(
                            "ALTER TABLE login_throttle ADD COLUMN is_locked INTEGER NOT NULL DEFAULT 0"
                        )
                    _INITIALIZED_DB_PATHS.add(resolved)
                    break
                except sqlite3.OperationalError:
                    if attempt == 4:
                        raise
                    time.sleep(0.05 * (attempt + 1))

        for suffix in ("", "-wal", "-shm"):
            _restrict_file_permissions(Path(resolved + suffix), 0o600)
        return conn
    except (sqlite3.Error, OSError) as exc:
        logger.error("Throttle DB connection failure [%s]", type(exc).__name__)
        raise ThrottleUnavailableError("Throttle storage error.") from exc


def _prune_timestamps(raw_json: str | None, now_ts: float, window_seconds: int) -> list[float]:
    if not raw_json:
        return []
    try:
        items = json.loads(raw_json)
    except (ValueError, TypeError):
        return []
    if not isinstance(items, list):
        return []
    cutoff = now_ts - window_seconds
    return [float(ts) for ts in items if isinstance(ts, (int, float)) and float(ts) > cutoff]


def _scope_keys(canonical_ip: str, normalized_email: str) -> tuple[str, str]:
    ip_hash = _hash_identifier(canonical_ip)
    email_hash = _hash_identifier(normalized_email)
    return f"pair:{ip_hash}:{email_hash}", f"ip:{ip_hash}"


def _enforce_row_cap(conn: sqlite3.Connection, now_ts: float, window_seconds: int) -> None:
    cutoff = now_ts - window_seconds
    conn.execute("DELETE FROM login_throttle WHERE updated_at < ?", (cutoff,))
    count_row = conn.execute("SELECT COUNT(*) FROM login_throttle").fetchone()
    total = int(count_row[0]) if count_row else 0
    if total > MAX_THROTTLE_ROWS:
        excess = total - MAX_THROTTLE_ROWS
        # Evict only unlocked noise rows; never drop active locked protections prematurely
        conn.execute(
            """
            DELETE FROM login_throttle
            WHERE scope_key IN (
                SELECT scope_key FROM login_throttle
                WHERE is_locked = 0
                ORDER BY updated_at ASC
                LIMIT ?
            )
            """,
            (excess,),
        )
        post_row = conn.execute("SELECT COUNT(*) FROM login_throttle").fetchone()
        remaining = int(post_row[0]) if post_row else 0
        if remaining > HARD_MAX_THROTTLE_ROWS:
            raise ThrottleUnavailableError("Throttle capacity saturated by active lockouts.")


def begin_login_attempt(
    client_ip: str,
    email: str,
    *,
    now_ts: float | None = None,
    window_seconds: int = LOGIN_LOCKOUT_SECONDS,
    max_pair_failures: int = MAX_LOGIN_FAILURES_PER_PAIR,
    max_ip_failures: int = MAX_LOGIN_FAILURES_PER_IP,
) -> tuple[bool, float]:
    """Atomically checks throttling and reserves an attempt slot before credential verification.

    Returns (allowed, attempt_ts). If allowed is False, the caller must reject with 429.
    """
    now = now_ts if now_ts is not None else time.time()
    canon_ip = canonicalize_client_ip(client_ip)
    norm_email = normalize_email_identifier(email)
    pair_key, ip_key = _scope_keys(canon_ip, norm_email)

    conn = _connect(_get_db_path())
    try:
        conn.execute("BEGIN IMMEDIATE")
        pair_row = conn.execute(
            "SELECT attempts_json FROM login_throttle WHERE scope_key = ?", (pair_key,)
        ).fetchone()
        ip_row = conn.execute(
            "SELECT attempts_json FROM login_throttle WHERE scope_key = ?", (ip_key,)
        ).fetchone()

        pair_attempts = _prune_timestamps(pair_row[0] if pair_row else None, now, window_seconds)
        ip_attempts = _prune_timestamps(ip_row[0] if ip_row else None, now, window_seconds)

        if len(pair_attempts) >= max_pair_failures or len(ip_attempts) >= max_ip_failures:
            conn.execute("COMMIT")
            return False, now

        for key, attempts, threshold, max_keep in (
            (pair_key, pair_attempts, max_pair_failures, max_pair_failures + 5),
            (ip_key, ip_attempts, max_ip_failures, max_ip_failures + 10),
        ):
            updated = list(attempts)
            updated.append(now)
            if len(updated) > max_keep:
                updated = updated[-max_keep:]
            locked_flag = 1 if len(updated) >= threshold else 0
            conn.execute(
                """
                INSERT INTO login_throttle (scope_key, attempts_json, is_locked, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(scope_key) DO UPDATE SET
                    attempts_json = excluded.attempts_json,
                    is_locked = excluded.is_locked,
                    updated_at = excluded.updated_at
                """,
                (key, json.dumps(updated), locked_flag, now),
            )

        _enforce_row_cap(conn, now, window_seconds)
        conn.execute("COMMIT")
        return True, now
    except ThrottleUnavailableError:
        try:
            conn.execute("ROLLBACK")
        except sqlite3.Error:
            pass
        raise
    except (sqlite3.Error, OSError) as exc:
        try:
            conn.execute("ROLLBACK")
        except sqlite3.Error:
            pass
        logger.error("Login throttle transaction failed [%s]", type(exc).__name__)
        raise ThrottleUnavailableError("Throttle transaction error.") from exc
    finally:
        conn.close()


def complete_login_attempt(
    client_ip: str,
    email: str,
    *,
    attempt_ts: float,
    success: bool,
    window_seconds: int = LOGIN_LOCKOUT_SECONDS,
) -> None:
    """Clears pair lockout and rolls back tentative IP reservation on successful authentication."""
    if not success:
        # Tentative attempt timestamp already recorded atomically in begin_login_attempt
        return

    canon_ip = canonicalize_client_ip(client_ip)
    norm_email = normalize_email_identifier(email)
    pair_key, ip_key = _scope_keys(canon_ip, norm_email)
    now = time.time()

    conn = _connect(_get_db_path())
    try:
        conn.execute("BEGIN IMMEDIATE")
        conn.execute("DELETE FROM login_throttle WHERE scope_key = ?", (pair_key,))
        ip_row = conn.execute(
            "SELECT attempts_json FROM login_throttle WHERE scope_key = ?", (ip_key,)
        ).fetchone()
        if ip_row:
            ip_attempts = _prune_timestamps(ip_row[0], now, window_seconds)
            # Remove only the tentative reservation from this successful login attempt
            removed = False
            filtered: list[float] = []
            for ts in ip_attempts:
                if not removed and ts == attempt_ts:
                    removed = True
                    continue
                filtered.append(ts)
            if not filtered:
                conn.execute("DELETE FROM login_throttle WHERE scope_key = ?", (ip_key,))
            else:
                conn.execute(
                    """
                    UPDATE login_throttle
                    SET attempts_json = ?, is_locked = ?, updated_at = ?
                    WHERE scope_key = ?
                    """,
                    (
                        json.dumps(filtered),
                        1 if len(filtered) >= MAX_LOGIN_FAILURES_PER_IP else 0,
                        now,
                        ip_key,
                    ),
                )
        conn.execute("COMMIT")
    except (sqlite3.Error, OSError) as exc:
        try:
            conn.execute("ROLLBACK")
        except sqlite3.Error:
            pass
        logger.warning("Failed clearing throttle state on success [%s]", type(exc).__name__)
    finally:
        conn.close()


def is_login_throttled(
    client_ip: str,
    email: str,
    *,
    now_ts: float | None = None,
    window_seconds: int = LOGIN_LOCKOUT_SECONDS,
    max_pair_failures: int = MAX_LOGIN_FAILURES_PER_PAIR,
    max_ip_failures: int = MAX_LOGIN_FAILURES_PER_IP,
) -> bool:
    """Checks whether the canonical (client_ip, email) pair or aggregate client_ip is throttled."""
    now = now_ts if now_ts is not None else time.time()
    canon_ip = canonicalize_client_ip(client_ip)
    norm_email = normalize_email_identifier(email)
    pair_key, ip_key = _scope_keys(canon_ip, norm_email)

    conn = _connect(_get_db_path())
    try:
        conn.execute("BEGIN IMMEDIATE")
        pair_row = conn.execute(
            "SELECT attempts_json FROM login_throttle WHERE scope_key = ?", (pair_key,)
        ).fetchone()
        ip_row = conn.execute(
            "SELECT attempts_json FROM login_throttle WHERE scope_key = ?", (ip_key,)
        ).fetchone()

        pair_attempts = _prune_timestamps(pair_row[0] if pair_row else None, now, window_seconds)
        ip_attempts = _prune_timestamps(ip_row[0] if ip_row else None, now, window_seconds)
        conn.execute("COMMIT")
        return len(pair_attempts) >= max_pair_failures or len(ip_attempts) >= max_ip_failures
    except (sqlite3.Error, OSError) as exc:
        try:
            conn.execute("ROLLBACK")
        except sqlite3.Error:
            pass
        logger.error("Throttle read failure [%s]", type(exc).__name__)
        raise ThrottleUnavailableError("Throttle read error.") from exc
    finally:
        conn.close()


def record_login_attempt(
    client_ip: str,
    email: str,
    *,
    success: bool,
    now_ts: float | None = None,
    window_seconds: int = LOGIN_LOCKOUT_SECONDS,
) -> None:
    """Records a failed login attempt or clears the (client_ip, email) throttle entry on success."""
    now = now_ts if now_ts is not None else time.time()
    canon_ip = canonicalize_client_ip(client_ip)
    norm_email = normalize_email_identifier(email)
    pair_key, ip_key = _scope_keys(canon_ip, norm_email)

    conn = _connect(_get_db_path())
    try:
        conn.execute("BEGIN IMMEDIATE")
        if success:
            conn.execute("DELETE FROM login_throttle WHERE scope_key = ?", (pair_key,))
            conn.execute("COMMIT")
            return

        for key, threshold, max_keep in (
            (pair_key, MAX_LOGIN_FAILURES_PER_PAIR, MAX_LOGIN_FAILURES_PER_PAIR + 5),
            (ip_key, MAX_LOGIN_FAILURES_PER_IP, MAX_LOGIN_FAILURES_PER_IP + 10),
        ):
            row = conn.execute(
                "SELECT attempts_json FROM login_throttle WHERE scope_key = ?", (key,)
            ).fetchone()
            attempts = _prune_timestamps(row[0] if row else None, now, window_seconds)
            attempts.append(now)
            if len(attempts) > max_keep:
                attempts = attempts[-max_keep:]
            conn.execute(
                """
                INSERT INTO login_throttle (scope_key, attempts_json, is_locked, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(scope_key) DO UPDATE SET
                    attempts_json = excluded.attempts_json,
                    is_locked = excluded.is_locked,
                    updated_at = excluded.updated_at
                """,
                (
                    key,
                    json.dumps(attempts),
                    1 if len(attempts) >= threshold else 0,
                    now,
                ),
            )

        _enforce_row_cap(conn, now, window_seconds)
        conn.execute("COMMIT")
    except ThrottleUnavailableError:
        try:
            conn.execute("ROLLBACK")
        except sqlite3.Error:
            pass
        raise
    except (sqlite3.Error, OSError) as exc:
        try:
            conn.execute("ROLLBACK")
        except sqlite3.Error:
            pass
        logger.error("Throttle write failure [%s]", type(exc).__name__)
        raise ThrottleUnavailableError("Throttle write error.") from exc
    finally:
        conn.close()


def reset_login_throttle_state() -> None:
    """Clears all throttle records in the configured throttle DB (for isolated test fixtures)."""
    db_path = _get_db_path()
    if not db_path.exists():
        return
    conn = _connect(db_path)
    try:
        conn.execute("BEGIN IMMEDIATE")
        conn.execute("DELETE FROM login_throttle")
        conn.execute("COMMIT")
    finally:
        conn.close()
