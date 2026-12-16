"""SEC-009 / SEC-013 Production Deployment Configuration Preflight Validator.

Validates backend and frontend production security requirements without ever printing secrets,
modifying files, or mutating any database. Suitable as a pre-start gate on the production host.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sqlite3
import sys
from typing import Any
from urllib.parse import urlsplit

from pydantic import ValidationError

backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from app.config import Settings, is_production_environment  # noqa: E402


def expected_alembic_head() -> str | None:
    """Return the current Alembic head revision from the migration chain.

    Derived via Alembic's ScriptDirectory so the production gate tracks the
    code head automatically (previously hardcoded to a stale revision, which
    false-failed correctly-configured databases after later migrations).
    Returns None if the chain cannot be resolved (fail closed downstream).
    """
    try:
        from alembic.config import Config
        from alembic.script import ScriptDirectory

        cfg = Config()
        cfg.set_main_option("script_location", str(backend_dir / "alembic"))
        return ScriptDirectory.from_config(cfg).get_current_head()
    except Exception:
        return None


def _parse_https_origins(raw: str) -> tuple[list[str], list[str]]:
    """Return (valid_https_origins, rejection_reasons)."""
    reasons: list[str] = []
    valid: list[str] = []
    entries = [item.strip().rstrip("/") for item in (raw or "").split(",") if item.strip()]
    if not entries:
        return valid, ["No origins configured"]

    for entry in entries:
        if "*" in entry:
            reasons.append(f"Wildcard origin rejected: {entry}")
            continue
        parsed = urlsplit(entry)
        host = (parsed.hostname or "").lower()
        if parsed.scheme != "https":
            reasons.append(f"Non-HTTPS origin rejected in production: {entry}")
            continue
        if not host:
            reasons.append(f"Malformed origin missing host: {entry}")
            continue
        if host in ("localhost", "127.0.0.1", "::1"):
            reasons.append(f"Loopback origin rejected in production: {entry}")
            continue
        if entry not in valid:
            valid.append(entry)
    return valid, reasons


def validate_production_env(
    env_map: dict[str, str] | None = None,
    *,
    db_path: Path | None = None,
) -> dict[str, Any]:
    """Validate all production configuration gates using env_map (defaults to os.environ)."""
    source = dict(os.environ if env_map is None else env_map)
    checks: dict[str, dict[str, Any]] = {}
    errors: list[str] = []
    warnings: list[str] = []

    environment = str(source.get("ENVIRONMENT", "")).strip()
    in_prod = is_production_environment(environment)
    checks["environment_tier"] = {
        "passed": in_prod,
        "observed": environment or "<unset>",
        "required": "production | prod | staging",
    }
    if not in_prod:
        errors.append("ENVIRONMENT must be set to production, prod, or staging.")

    # 1. Validate Pydantic Settings production rules directly against supplied mapping
    settings_ok = False
    resolved_throttle_path = None
    settings_err = None
    try:
        candidate = Settings(_env_file=None, **source)
        settings_ok = is_production_environment(candidate.ENVIRONMENT)
        resolved_throttle_path = candidate.resolved_auth_throttle_db_path
        if candidate.ALLOW_DRAFT_QUESTIONS:
            errors.append("ALLOW_DRAFT_QUESTIONS must be False in production.")
        if candidate.ALLOW_DRAFT_CONTENT:
            errors.append("ALLOW_DRAFT_CONTENT must be False in production.")
        if candidate.ALLOW_UNSAFE_HOST_EXECUTION:
            errors.append("ALLOW_UNSAFE_HOST_EXECUTION must remain False.")
        if not str(source.get("CHALLENGE_SIGNING_KEY") or "").strip():
            warnings.append("CHALLENGE_SIGNING_KEY is unset; derived domain-separated HMAC subkey will be used.")
        if str(candidate.CREDENTIAL_SIGNING_LEGACY_KEY or "").strip():
            warnings.append("CREDENTIAL_SIGNING_LEGACY_KEY is configured; retire once k1 verification migration completes.")
        if (candidate.EMAIL_TRANSPORT or "").strip().lower() == "smtp":
            pub_urls, pub_reasons = _parse_https_origins(candidate.APP_PUBLIC_URL)
            if not pub_urls or pub_reasons:
                errors.extend([f"APP_PUBLIC_URL: {r}" for r in (pub_reasons or ["Must be a strict HTTPS origin"])])
            if not (candidate.SMTP_HOST or "").strip() or not (candidate.SMTP_FROM_EMAIL or "").strip():
                errors.append("SMTP_HOST and SMTP_FROM_EMAIL are required when EMAIL_TRANSPORT=smtp.")
            if (candidate.SMTP_HOST or "").strip().lower().endswith("gmail.com") and (
                not (candidate.SMTP_USERNAME or "").strip() or not (candidate.SMTP_PASSWORD or "").strip()
            ):
                errors.append("Gmail SMTP requires SMTP_USERNAME and a Gmail App Password in SMTP_PASSWORD.")
    except ValidationError as exc:
        msgs = [str(err.get("msg") or "Invalid setting") for err in exc.errors()]
        settings_err = "; ".join(msgs)
        errors.append(f"Settings validation failed: {settings_err}")
    except Exception as exc:
        settings_err = str(exc)
        errors.append(f"Settings validation failed: {settings_err}")

    checks["backend_settings_and_keys"] = {
        "passed": settings_ok and settings_err is None,
        "resolved_auth_throttle_db_path": resolved_throttle_path,
        "error": settings_err,
    }

    # 2. CORS ALLOWED_ORIGINS must contain >=1 strict HTTPS origin
    valid_cors, cors_reasons = _parse_https_origins(source.get("ALLOWED_ORIGINS", ""))
    cors_ok = len(valid_cors) > 0 and len(cors_reasons) == 0
    checks["backend_allowed_origins"] = {
        "passed": cors_ok,
        "valid_https_origins": valid_cors,
        "issues": cors_reasons,
    }
    if not cors_ok:
        errors.extend([f"ALLOWED_ORIGINS: {r}" for r in (cors_reasons or ["Must include at least one HTTPS origin"])])

    # 3. Frontend redirect trust allowlist (ALLOWED_APP_ORIGINS)
    valid_app_origins, app_reasons = _parse_https_origins(source.get("ALLOWED_APP_ORIGINS", ""))
    app_ok = len(valid_app_origins) > 0 and len(app_reasons) == 0
    checks["frontend_allowed_app_origins"] = {
        "passed": app_ok,
        "valid_https_origins": valid_app_origins,
        "issues": app_reasons,
    }
    if not app_ok:
        errors.extend([f"ALLOWED_APP_ORIGINS: {r}" for r in (app_reasons or ["Must include at least one HTTPS origin"])])

    # 4. Frontend NEXT_PUBLIC_API_URL must be HTTPS non-loopback
    valid_api_urls, api_reasons = _parse_https_origins(source.get("NEXT_PUBLIC_API_URL", ""))
    api_ok = len(valid_api_urls) == 1 and len(api_reasons) == 0
    checks["frontend_next_public_api_url"] = {
        "passed": api_ok,
        "valid_https_origins": valid_api_urls,
        "issues": api_reasons,
    }
    if not api_ok:
        errors.extend([f"NEXT_PUBLIC_API_URL: {r}" for r in (api_reasons or ["Must be a single HTTPS backend origin"])])

    # 5. Proxy header trust consistency
    trust_proxy = str(source.get("TRUST_PROXY_HEADERS", "false")).strip().lower() in {"1", "true", "yes"}
    trusted_ips = [x.strip() for x in str(source.get("TRUSTED_PROXY_IPS", "")).split(",") if x.strip()]
    proxy_ok = (not trust_proxy) or (len(trusted_ips) > 0 and "*" not in trusted_ips)
    checks["proxy_header_trust"] = {
        "passed": proxy_ok,
        "trust_proxy_headers": trust_proxy,
        "trusted_proxy_ip_count": len(trusted_ips),
    }
    if not proxy_ok:
        errors.append("TRUSTED_PROXY_IPS must list exact proxy IPs/CIDRs (no wildcard) when TRUST_PROXY_HEADERS=true.")

    # 6. Optional SQLite DB migration and integrity verification (read-only)
    if db_path is not None:
        db_ok = False
        alembic_rev = None
        expected_head = None
        integrity = None
        db_err = None
        try:
            conn = sqlite3.connect(f"file:{db_path.resolve()}?mode=ro", uri=True)
            integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
            alembic_rev = conn.execute("SELECT version_num FROM alembic_version").fetchone()[0]
            conn.close()
            expected_head = expected_alembic_head()
            db_ok = (
                integrity == "ok"
                and expected_head is not None
                and alembic_rev == expected_head
            )
            if not db_ok:
                errors.append(
                    f"Database readiness failed (integrity={integrity!r}, alembic={alembic_rev!r}; expected current head {expected_head!r})."
                )
        except Exception as exc:
            db_err = str(exc)
            errors.append(f"Database check error: {db_err}")
        checks["database_readiness"] = {
            "passed": db_ok,
            "integrity": integrity,
            "alembic_version": alembic_rev,
            "expected_alembic_head": expected_head,
            "error": db_err,
        }

    return {
        "passed": len(errors) == 0,
        "secrets_redacted": True,
        "checks": checks,
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate SEC-009/SEC-013 production deployment configuration.")
    parser.add_argument("--db-path", type=Path, default=None, help="Optional SQLite DB path for read-only Alembic/integrity verification.")
    args = parser.parse_args()
    result = validate_production_env(os.environ, db_path=args.db_path)
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
