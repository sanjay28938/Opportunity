"""Non-DB-mutating Stage 1 Baseline & Compatibility Tests for OpportunityAI Main — SEC-015."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import re

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.config import settings
from app.database import Base, get_db
import app.models  # noqa: F401
from app.main import app as fastapi_app
from app.models.college import College
from app.models.domain import Domain
from app.models.project import ProjectCredential, ProjectTemplate, StudentProject
from app.models.user import User
from app.services.auth_service import create_access_token, hash_password
from app.services.portfolio_verification_service import (
    issue_project_credential,
    verify_project_credential,
)
from scripts import seed_head_admin as seed_head_admin_mod


def _auth(user: User) -> dict[str, str]:
    token = create_access_token(subject=str(user.id), token_version=1)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def sec015_env():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()

    c1 = College(id=1, name="Alpha Institute", city="Pune", college_code="ALPHA-101", status="active")
    d1 = Domain(id=1, name="Python Developer", description="Python track")
    db.add_all([c1, d1])
    db.flush()

    tpl = ProjectTemplate(
        id=1,
        domain_id=1,
        slug="sec015-capstone",
        title="SEC-015 Capstone",
        difficulty_level=2,
        tier="intermediate",
        summary="Test summary",
        problem_statement="Test problem",
        prerequisites=[],
        milestones=[],
        rubrics={"functional_threshold": 0.8},
        defense_questions=[],
        starter_files={},
        version=1,
        test_suite_version="v1.0.0",
    )
    db.add(tpl)
    db.flush()

    pw = hash_password("StrongTestPass!2026")
    ha = User(
        id=1,
        email="head_sec015@opp.test",
        full_name="Head Admin",
        hashed_password=pw,
        role="head_admin",
        college_id=None,
        consent_given=True,
        must_change_password=False,
        is_active=True,
    )
    ca = User(
        id=2,
        email="cadmin_sec015@opp.test",
        full_name="College Admin",
        hashed_password=pw,
        role="college_admin",
        college_id=1,
        consent_given=True,
        must_change_password=False,
        is_active=True,
    )
    stu = User(
        id=3,
        email="student_sec015@opp.test",
        full_name="Student User",
        hashed_password=pw,
        role="student",
        college_id=1,
        consent_given=True,
        must_change_password=False,
        is_active=True,
    )
    db.add_all([ha, ca, stu])
    db.flush()

    proj = StudentProject(
        id=1,
        user_id=stu.id,
        template_id=tpl.id,
        status="verified",
        current_milestone_index=1,
        workspace_version=1,
        workspace_manifest={"main.py": {"hash": "abc", "size": 10}},
        rubric_scores={"functional": 1.0, "rubric": 0.9},
        defense_submission={"q1": "ok"},
    )
    db.add(proj)
    db.commit()

    def _override_db():
        try:
            yield db
        finally:
            pass

    fastapi_app.dependency_overrides[get_db] = _override_db
    client = TestClient(fastapi_app)
    try:
        yield {
            "db": db,
            "session_factory": TestingSessionLocal,
            "client": client,
            "head_admin": ha,
            "college_admin": ca,
            "student": stu,
            "project": proj,
        }
    finally:
        fastapi_app.dependency_overrides.pop(get_db, None)
        db.close()
        engine.dispose()


def test_sec015_stage_a_seed_empty_password_exits_and_admin_toggle_excludes_head_admin(
    sec015_env, monkeypatch
):
    """Verify seed_head_admin fails on explicit empty password and college-admin toggle cannot mutate head_admin."""
    monkeypatch.setenv("HEAD_ADMIN_EMAIL", "stage1_seed@opp.test")
    monkeypatch.setenv("HEAD_ADMIN_PASSWORD", "")
    monkeypatch.setattr(seed_head_admin_mod, "SessionLocal", sec015_env["session_factory"])

    with pytest.raises(SystemExit) as exc_info:
        seed_head_admin_mod.seed_head_admin()
    assert exc_info.value.code == 1

    db = sec015_env["db"]
    assert db.query(User).filter(User.email == "stage1_seed@opp.test").first() is None

    c = sec015_env["client"]
    ha_headers = _auth(sec015_env["head_admin"])
    ca_headers = _auth(sec015_env["college_admin"])

    # College admin cannot access head-admin status toggle
    assert (
        c.patch(
            f"/admin/colleges/admins/{sec015_env['college_admin'].id}/status",
            json={"is_active": False},
            headers=ca_headers,
        ).status_code
        == 403
    )
    # Even head_admin calling college-admin deactivation cannot accidentally hit a head_admin user
    assert (
        c.patch(
            f"/admin/colleges/admins/{sec015_env['head_admin'].id}/status",
            json={"is_active": False},
            headers=ha_headers,
        ).status_code
        == 404
    )


def test_sec015_stage_b_k1_placeholder_and_single_legacy_key_rotation_limits(
    sec015_env, monkeypatch
):
    """Characterize synthetic k1 rows, authentic k1 legacy support, and current 2nd-rotation constraint."""
    db = sec015_env["db"]
    c = sec015_env["client"]
    active_key = "active_cred_secret_1a2b3c4d5e6f7089_Ky7Mn3Rt"
    legacy_k1_key = "legacy_k1_secret_9z8y7x6w5v4u3210_Lp2Qr8St"
    next_active_key = "next_active_secret_5f4e3d2c1b0a9876_Vx4Wz9Ab"

    monkeypatch.setattr(settings, "CREDENTIAL_SIGNING_KEY", active_key)
    monkeypatch.setattr(settings, "CREDENTIAL_SIGNING_KEY_ID", "k2026_cred_v2")
    monkeypatch.setattr(settings, "CREDENTIAL_SIGNING_LEGACY_KEY", legacy_k1_key)

    # 1. Synthetic E2E k1 placeholder record matching opportunity.db shape must fail closed cleanly
    placeholder = ProjectCredential(
        credential_id="urn:uuid:cred-alice-stage1-placeholder",
        student_project_id=sec015_env["project"].id,
        key_id="k1",
        project_template_version=1,
        test_suite_version="v1.0.0",
        user_public_id=str(sec015_env["student"].id),
        evidence_digest="0" * 64,
        test_results_digest="0" * 64,
        rubric_evidence_digest="0" * 64,
        defense_evidence_digest=None,
        verification_tier="CRYPTOGRAPHIC_PROOF",
        canonical_payload="{}",
        hmac_signature="sig_alice_proof_123",
        issued_at=datetime.now(timezone.utc),
        expires_at=datetime.now(timezone.utc),
    )
    db.add(placeholder)
    db.commit()

    resp = c.get(f"/portfolio/verify/{placeholder.credential_id}")
    assert resp.status_code == 200
    body = resp.json()
    assert body["exists"] is True
    assert body["historical_authenticity"] is False
    assert body["is_valid"] is False
    assert body["status"] == "HMAC_SIGNATURE_MISMATCH"
    assert legacy_k1_key not in resp.text

    # 2. Authentic k1 credential verifies when explicit non-JWT legacy key is configured
    authentic_k1 = issue_project_credential(
        db=db,
        student_project_id=sec015_env["project"].id,
        secret_key=legacy_k1_key.encode("utf-8"),
        key_id="k1",
    )
    res_k1 = verify_project_credential(
        db,
        authentic_k1.credential_id,
        active_key.encode("utf-8"),
        legacy_secret_key=legacy_k1_key.encode("utf-8"),
    )
    assert res_k1["historical_authenticity"] is True
    assert res_k1["is_valid"] is True
    assert res_k1["key_id"] == "k1"

    # 3. Issue under k2026_cred_v2, then simulate rotating active key -> k2026_cred_v3
    #    Demonstrates why Stage 2 requires a multi-key key_id keyring:
    #    currently legacy_secret_key only matches key_id in ("k2026_primary", "k1").
    v2_cred = issue_project_credential(
        db=db,
        student_project_id=sec015_env["project"].id,
        secret_key=active_key.encode("utf-8"),
        key_id="k2026_cred_v2",
    )
    res_v2_before_rotation = verify_project_credential(
        db,
        v2_cred.credential_id,
        active_key.encode("utf-8"),
        legacy_secret_key=legacy_k1_key.encode("utf-8"),
    )
    assert res_v2_before_rotation["is_valid"] is True

    res_v2_after_unassisted_rotation = verify_project_credential(
        db,
        v2_cred.credential_id,
        next_active_key.encode("utf-8"),
        legacy_secret_key=active_key.encode("utf-8"),
    )
    assert res_v2_after_unassisted_rotation["is_valid"] is False
    assert res_v2_after_unassisted_rotation["status"] == "HMAC_SIGNATURE_MISMATCH"


def test_sec015_stage_c_duplicate_router_inventory_and_parity(sec015_env):
    """Verify canonical OpenAPI hides deprecated /api duplicates while preserving parity and zero frontend /api callers."""
    spec_paths = fastapi_app.openapi()["paths"]
    pilot_paths = sorted(p for p in spec_paths if "admin/pilot" in p)
    rec_paths = sorted(p for p in spec_paths if "recruitment" in p)

    assert pilot_paths == ["/admin/pilot/cohort-overview"]
    rec_root = [p for p in rec_paths if p.startswith("/recruitment")]
    rec_api = [p for p in rec_paths if p.startswith("/api/recruitment")]
    assert len(rec_root) == 34
    assert rec_api == []

    # Verify zero unexpected /api vs root duplicate pairs appear in OpenAPI schema
    other_dups = [
        p
        for p in spec_paths
        if p.startswith("/api/")
        and p[len("/api") :] in spec_paths
    ]
    assert other_dups == []

    # Verify behavioral parity on mirror paths (auth & RBAC identical)
    c = sec015_env["client"]
    ha_headers = _auth(sec015_env["head_admin"])
    ca_headers = _auth(sec015_env["college_admin"])
    stu_headers = _auth(sec015_env["student"])

    # Canonical mounts enforce identical auth/RBAC (M-SEC-20: deprecated
    # /api aliases removed in Batch C after zero-caller frontend grep).
    assert c.get("/admin/pilot/cohort-overview").status_code == 401
    assert c.get("/admin/pilot/cohort-overview", headers=stu_headers).status_code == 403
    assert c.get("/admin/pilot/cohort-overview", headers=ca_headers).status_code == 200
    assert c.get("/admin/pilot/cohort-overview", headers=ha_headers).status_code == 200
    assert c.get("/api/admin/pilot/cohort-overview", headers=ha_headers).status_code == 404

    assert c.get("/recruitment/admin/hr-requests").status_code == 401
    assert c.get("/recruitment/admin/hr-requests", headers=stu_headers).status_code == 403
    assert c.get("/recruitment/admin/hr-requests", headers=ca_headers).status_code == 403
    assert c.get("/recruitment/admin/hr-requests", headers=ha_headers).status_code == 200
    assert c.get("/api/recruitment/admin/hr-requests", headers=ha_headers).status_code == 404

    # Confirm frontend/src contains zero /api/recruitment/ or /api/admin/pilot/ callers
    frontend_src = Path(__file__).resolve().parents[2] / "frontend" / "src"
    api_prefix_pat = re.compile(r"/api/(recruitment|admin/pilot)(?:/|\"|'|`|\?|$)")
    frontend_api_hits = []
    for file_path in frontend_src.rglob("*"):
        if file_path.suffix in {".ts", ".tsx", ".js", ".mjs"} and file_path.is_file():
            content = file_path.read_text(encoding="utf-8", errors="ignore")
            if api_prefix_pat.search(content):
                frontend_api_hits.append(str(file_path))
    assert frontend_api_hits == []
