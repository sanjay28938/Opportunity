"""SEC-015 Stage 2B Maintenance Script: Reversible Head-Admin Sprawl Deactivation.

Safety guarantees:
- Defaults to --dry-run (performs zero writes unless --apply or --rollback is explicitly passed).
- Never hard-deletes User rows (sets is_active=False only, preserving FK/audit integrity).
- Strictly protects canonical primary admin (id=5, admin@opportunityai.com) and refuses to leave
  zero active head_admin accounts.
- Default candidate set targets only confirmed disposable automated test accounts:
  - admin_<epoch>@opportunity.ai ('Platform Head Admin')
  - admin_1dd8d1@opportunity.internal ('Head Administrator')
  Uncertain/demo accounts (such as admin@opportunity.ai, id=11) remain active unless explicitly
  included via --include-uid after human confirmation.
- Requires Alembic migration 025 (user_token_states) when deactivating unless --allow-pre-025 is set,
  ensuring JWTs are revoked via token_version increment.
- Writes a reversible JSON rollback manifest (zero passwords, hashes, tokens, or secrets).
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
from typing import Any

from sqlalchemy import create_engine, inspect, select
from sqlalchemy.orm import Session, sessionmaker

backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import app.models  # noqa: F401
from app.models.audit_log import AuditLog
from app.models.auth_security import UserTokenState
from app.models.user import User
from app.services.auth_service import get_user_token_version, invalidate_user_tokens

CANONICAL_PRIMARY_ADMIN_ID = 5
CANONICAL_PRIMARY_ADMIN_EMAIL = "admin@opportunityai.com"

_E2E_ADMIN_EMAIL_RE = re.compile(r"^admin_\d{8,}@opportunity\.ai$", re.IGNORECASE)
_SMOKE_ADMIN_EMAILS = frozenset({"admin_1dd8d1@opportunity.internal"})
_DEMO_ADMIN_EMAILS = frozenset({"admin@opportunity.ai"})


@dataclass
class AdminAccountClassification:
    user_id: int
    email: str
    full_name: str
    is_active: bool
    classification: str  # canonical_primary | confirmed_e2e_test | confirmed_smoke_test | uncertain_demo | unknown_review
    reason: str
    include_by_default: bool


def classify_head_admin_account(user: User, *, audit_count: int) -> AdminAccountClassification:
    """Classify a head_admin user safely using identity pattern and audit/authored evidence."""
    email_lower = (user.email or "").strip().lower()
    if user.id == CANONICAL_PRIMARY_ADMIN_ID or email_lower == CANONICAL_PRIMARY_ADMIN_EMAIL:
        return AdminAccountClassification(
            user_id=user.id,
            email=user.email,
            full_name=user.full_name,
            is_active=bool(user.is_active),
            classification="canonical_primary",
            reason="Canonical primary platform administrator (protected).",
            include_by_default=False,
        )

    if _E2E_ADMIN_EMAIL_RE.match(email_lower) and (user.full_name or "").strip() == "Platform Head Admin":
        return AdminAccountClassification(
            user_id=user.id,
            email=user.email,
            full_name=user.full_name,
            is_active=bool(user.is_active),
            classification="confirmed_e2e_test",
            reason=f"Timestamped E2E tuple account (audit_logs={audit_count}).",
            include_by_default=(audit_count == 0),
        )

    if email_lower in _SMOKE_ADMIN_EMAILS:
        return AdminAccountClassification(
            user_id=user.id,
            email=user.email,
            full_name=user.full_name,
            is_active=bool(user.is_active),
            classification="confirmed_smoke_test",
            reason=f"Automated RBAC smoke account (.internal, audit_logs={audit_count}).",
            include_by_default=True,
        )

    if email_lower in _DEMO_ADMIN_EMAILS:
        return AdminAccountClassification(
            user_id=user.id,
            email=user.email,
            full_name=user.full_name,
            is_active=bool(user.is_active),
            classification="uncertain_demo",
            reason=(
                f"Seeded demo head_admin account (audit_logs={audit_count}); "
                "requires explicit human confirmation (--include-uid) before deactivation."
            ),
            include_by_default=False,
        )

    return AdminAccountClassification(
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
        is_active=bool(user.is_active),
        classification="unknown_review",
        reason=f"Unclassified head_admin (audit_logs={audit_count}); preserved pending review.",
        include_by_default=False,
    )


def plan_cleanup(
    db: Session,
    *,
    include_uids: set[int] | None = None,
    exclude_uids: set[int] | None = None,
) -> dict[str, Any]:
    """Compute dry-run plan without modifying any rows."""
    include_uids = set(include_uids or ())
    exclude_uids = set(exclude_uids or ())

    head_admins = list(
        db.execute(select(User).where(User.role == "head_admin").order_by(User.id)).scalars().all()
    )
    classifications: list[AdminAccountClassification] = []
    targets: list[AdminAccountClassification] = []
    preserved: list[AdminAccountClassification] = []
    uncertain: list[AdminAccountClassification] = []

    for ha in head_admins:
        audit_cnt = (
            db.query(AuditLog).filter(AuditLog.actor_user_id == ha.id).count()
        )
        cls = classify_head_admin_account(ha, audit_count=audit_cnt)
        classifications.append(cls)

        if cls.classification == "canonical_primary":
            if ha.id in include_uids:
                raise ValueError(
                    f"Refusing to deactivate canonical primary head_admin (id={ha.id})."
                )
            preserved.append(cls)
            continue

        selected = (cls.include_by_default or (ha.id in include_uids)) and (ha.id not in exclude_uids)
        if selected and cls.is_active:
            targets.append(cls)
        elif cls.classification in ("uncertain_demo", "unknown_review") and cls.is_active:
            uncertain.append(cls)
        else:
            preserved.append(cls)

    remaining_active = sum(
        1 for c in classifications if c.is_active and c.user_id not in {t.user_id for t in targets}
    )
    if remaining_active < 1:
        raise ValueError("Safety abort: cleanup must leave at least 1 active head_admin account.")

    return {
        "total_head_admins": len(head_admins),
        "targets": targets,
        "uncertain_human_review": uncertain,
        "preserved": preserved,
        "remaining_active_after_apply": remaining_active,
    }


def apply_cleanup(
    db: Session,
    *,
    include_uids: set[int] | None = None,
    exclude_uids: set[int] | None = None,
    require_migration_025: bool = True,
    manifest_path: Path | None = None,
) -> dict[str, Any]:
    """Atomically deactivate confirmed test head_admin accounts and emit a rollback manifest."""
    has_token_table = inspect(db.bind).has_table("user_token_states")
    if require_migration_025 and not has_token_table:
        raise RuntimeError(
            "Alembic migration 025 (user_token_states) must be applied before admin deactivation "
            "so active JWTs are revoked. Aborting with zero DB changes."
        )

    plan = plan_cleanup(db, include_uids=include_uids, exclude_uids=exclude_uids)
    targets: list[AdminAccountClassification] = plan["targets"]

    records: list[dict[str, Any]] = []
    try:
        for item in targets:
            user = db.execute(select(User).where(User.id == item.user_id)).scalar_one()
            prior_active = bool(user.is_active)
            prior_tv: int | None = None
            new_tv: int | None = None
            if has_token_table:
                state_row = db.execute(
                    select(UserTokenState).where(UserTokenState.user_id == user.id)
                ).scalar_one_or_none()
                prior_tv = state_row.token_version if state_row is not None else None
                new_tv = invalidate_user_tokens(db, user.id, commit=False)

            user.is_active = False
            records.append(
                {
                    "user_id": user.id,
                    "email": user.email,
                    "classification": item.classification,
                    "prior_is_active": prior_active,
                    "new_is_active": False,
                    "prior_token_version": prior_tv,
                    "new_token_version": new_tv,
                }
            )

        audit_entry = AuditLog(
            actor_user_id=None,
            actor_email="system:sec015_stage2b_cleanup",
            actor_role="system",
            action="sec015_admin_sprawl_deactivate",
            target_college_id=None,
            target_user_id=None,
            details_json={
                "deactivated_count": len(records),
                "deactivated_user_ids": [r["user_id"] for r in records],
                "migration_025_token_revocation": has_token_table,
            },
        )
        db.add(audit_entry)
        db.commit()
    except Exception:
        db.rollback()
        raise

    manifest = {
        "schema_version": 1,
        "action": "sec015_admin_sprawl_deactivate",
        "applied_at": datetime.now(timezone.utc).isoformat(),
        "migration_025_active": has_token_table,
        "records": records,
    }
    if manifest_path is not None:
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def rollback_cleanup(db: Session, manifest: dict[str, Any]) -> dict[str, Any]:
    """Atomically reverse deactivation using a previously generated manifest."""
    if manifest.get("action") != "sec015_admin_sprawl_deactivate":
        raise ValueError("Invalid manifest action.")
    has_token_table = inspect(db.bind).has_table("user_token_states")

    restored_ids: list[int] = []
    try:
        for rec in manifest.get("records", []):
            uid = int(rec["user_id"])
            user = db.execute(select(User).where(User.id == uid)).scalar_one_or_none()
            if user is None:
                raise RuntimeError(f"Cannot rollback: user_id={uid} missing from database.")
            user.is_active = bool(rec["prior_is_active"])
            if has_token_table:
                state_row = db.execute(
                    select(UserTokenState).where(UserTokenState.user_id == uid)
                ).scalar_one_or_none()
                prior_tv = rec.get("prior_token_version")
                if prior_tv is None:
                    if state_row is not None:
                        db.delete(state_row)
                else:
                    if state_row is None:
                        db.add(UserTokenState(user_id=uid, token_version=int(prior_tv)))
                    else:
                        state_row.token_version = int(prior_tv)
            restored_ids.append(uid)

        db.add(
            AuditLog(
                actor_user_id=None,
                actor_email="system:sec015_stage2b_cleanup",
                actor_role="system",
                action="sec015_admin_sprawl_rollback",
                target_college_id=None,
                target_user_id=None,
                details_json={"restored_count": len(restored_ids), "restored_user_ids": restored_ids},
            )
        )
        db.commit()
    except Exception:
        db.rollback()
        raise

    return {"restored_count": len(restored_ids), "restored_user_ids": restored_ids}


def _open_session(database_url: str) -> tuple[Session, Any]:
    connect_args = {"check_same_thread": False} if database_url.startswith("sqlite") else {}
    engine = create_engine(database_url, connect_args=connect_args, echo=False)
    factory = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return factory(), engine


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Reversible SEC-015 head_admin sprawl deactivation tool.")
    parser.add_argument("--database-url", required=True, help="Explicit SQLAlchemy database URL to target.")
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument("--dry-run", action="store_true", help="Inspect plan only (default).")
    mode_group.add_argument("--apply", action="store_true", help="Execute deactivation and save rollback manifest.")
    mode_group.add_argument("--rollback", metavar="MANIFEST_JSON", help="Restore prior state from rollback manifest.")
    parser.add_argument("--include-uid", type=int, action="append", default=[], help="Explicitly include user ID.")
    parser.add_argument("--exclude-uid", type=int, action="append", default=[], help="Exclude user ID from deactivation.")
    parser.add_argument("--manifest-out", help="Output path for rollback manifest JSON when --apply is set.")
    parser.add_argument(
        "--allow-pre-025",
        action="store_true",
        help="Allow deactivation when user_token_states (migration 025) does not yet exist.",
    )
    args = parser.parse_args(argv or [])

    db, engine = _open_session(args.database_url)
    try:
        if args.rollback:
            manifest_data = json.loads(Path(args.rollback).read_text(encoding="utf-8"))
            res = rollback_cleanup(db, manifest_data)
            print(json.dumps(res, indent=2))
            return 0

        if args.apply:
            mpath = Path(args.manifest_out) if args.manifest_out else None
            manifest = apply_cleanup(
                db,
                include_uids=set(args.include_uid),
                exclude_uids=set(args.exclude_uid),
                require_migration_025=not args.allow_pre_025,
                manifest_path=mpath,
            )
            print(json.dumps({"deactivated_count": len(manifest["records"]), "migration_025_active": manifest["migration_025_active"]}, indent=2))
            return 0

        plan = plan_cleanup(db, include_uids=set(args.include_uid), exclude_uids=set(args.exclude_uid))
        print(
            json.dumps(
                {
                    "mode": "dry-run",
                    "total_head_admins": plan["total_head_admins"],
                    "targets_count": len(plan["targets"]),
                    "target_ids": [t.user_id for t in plan["targets"]],
                    "uncertain_human_review": [{"id": u.user_id, "email": u.email, "reason": u.reason} for u in plan["uncertain_human_review"]],
                    "preserved_count": len(plan["preserved"]),
                    "preserved_ids": [p.user_id for p in plan["preserved"]],
                    "remaining_active_after_apply": plan["remaining_active_after_apply"],
                },
                indent=2,
            )
        )
        return 0
    finally:
        db.close()
        engine.dispose()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
