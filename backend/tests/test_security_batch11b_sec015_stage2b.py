"""Isolated Regression Tests for SEC-015 Stage 2B Reversible Admin Cleanup Tool."""

from __future__ import annotations

import json
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
import app.models  # noqa: F401
from app.main import app as fastapi_app
from app.models.audit_log import AuditLog
from app.models.user import User
from app.services.auth_service import create_access_token, hash_password
from scripts import cleanup_sec015_admin_sprawl as cleanup_mod


@pytest.fixture()
def stage2b_isolated_db(tmp_path):
    db_file = tmp_path / "stage2b_unit.db"
    db_url = f"sqlite:///{db_file.as_posix()}"
    engine = create_engine(
        db_url,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()

    pw = hash_password("StrongTestAdmin!2026")
    primary = User(
        id=5,
        email="admin@opportunityai.com",
        full_name="OpportunityAI Head Admin",
        hashed_password=pw,
        role="head_admin",
        consent_given=True,
        is_active=True,
        must_change_password=False,
    )
    demo = User(
        id=11,
        email="admin@opportunity.ai",
        full_name="OpportunityAI Head Admin",
        hashed_password=pw,
        role="head_admin",
        consent_given=True,
        is_active=True,
        must_change_password=False,
    )
    e2e_test = User(
        id=22,
        email="admin_1795010165@opportunity.ai",
        full_name="Platform Head Admin",
        hashed_password=pw,
        role="head_admin",
        consent_given=True,
        is_active=True,
        must_change_password=False,
    )
    smoke_test = User(
        id=52,
        email="admin_1dd8d1@opportunity.internal",
        full_name="Head Administrator",
        hashed_password=pw,
        role="head_admin",
        consent_given=True,
        is_active=True,
        must_change_password=False,
    )
    db.add_all([primary, demo, e2e_test, smoke_test])
    db.flush()
    db.add(
        AuditLog(
            actor_user_id=5,
            actor_email="admin@opportunityai.com",
            actor_role="head_admin",
            action="college_create",
            details_json={"name": "Alpha"},
        )
    )
    db.add(
        AuditLog(
            actor_user_id=11,
            actor_email="admin@opportunity.ai",
            actor_role="head_admin",
            action="admin_login",
            details_json={},
        )
    )
    db.commit()

    def _override():
        s = SessionLocal()
        try:
            yield s
        finally:
            s.close()

    fastapi_app.dependency_overrides[get_db] = _override
    client = TestClient(fastapi_app)
    try:
        yield {
            "db": db,
            "db_url": db_url,
            "client": client,
            "manifest_path": tmp_path / "manifest.json",
        }
    finally:
        fastapi_app.dependency_overrides.pop(get_db, None)
        db.close()
        engine.dispose()


def test_stage2b_protects_primary_flags_uncertain_and_rolls_back(stage2b_isolated_db):
    db = stage2b_isolated_db["db"]
    c = stage2b_isolated_db["client"]

    # Primary admin (id=5) can never be deactivated
    with pytest.raises(ValueError, match="canonical primary"):
        cleanup_mod.plan_cleanup(db, include_uids={5})

    plan = cleanup_mod.plan_cleanup(db)
    assert [t.user_id for t in plan["targets"]] == [22, 52]
    assert [u.user_id for u in plan["uncertain_human_review"]] == [11]
    assert [p.user_id for p in plan["preserved"]] == [5]

    tok_5 = create_access_token(subject="5", token_version=1)
    tok_11 = create_access_token(subject="11", token_version=1)
    tok_22 = create_access_token(subject="22", token_version=1)

    manifest = cleanup_mod.apply_cleanup(
        db,
        manifest_path=stage2b_isolated_db["manifest_path"],
    )
    assert [r["user_id"] for r in manifest["records"]] == [22, 52]
    assert json.loads(stage2b_isolated_db["manifest_path"].read_text())["records"] == manifest["records"]

    # Preserved & uncertain stay valid; deactivated immediately rejected with 401
    assert c.get("/auth/me", headers={"Authorization": f"Bearer {tok_5}"}).status_code == 200
    assert c.get("/auth/me", headers={"Authorization": f"Bearer {tok_11}"}).status_code == 200
    assert c.get("/auth/me", headers={"Authorization": f"Bearer {tok_22}"}).status_code == 401

    # Rows are never deleted
    assert db.query(User).count() == 4

    # Rollback restores full access & exact prior state
    rb = cleanup_mod.rollback_cleanup(db, manifest)
    assert rb["restored_count"] == 2
    assert c.get("/auth/me", headers={"Authorization": f"Bearer {tok_22}"}).status_code == 200
