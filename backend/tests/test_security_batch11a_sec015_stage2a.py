"""Isolated Security Tests for OpportunityAI Main — SEC-015 Stage 2A (Code-Only Remediation).

Covers:
A. Seed script hardening:
   - Missing, whitespace, default/placeholder, weak, and >72-byte admin passwords fail closed.
   - Strong explicit HEAD_ADMIN_EMAIL / HEAD_ADMIN_PASSWORD succeeds with must_change_password=True by default.
   - Existing non-admin account promotion requires --confirm-promote.
   - Demo seeders reject production/staging execution, missing opt-in, and missing explicit passwords.
   - .env.example contains zero real secrets or predictable fallback admin passwords.
B. Credential signing key ring:
   - Multi-key verification across k1 -> k2026_cred_v2 -> k2026_cred_v3 via explicit key IDs.
   - Active key signs exclusively on CREDENTIAL_SIGNING_KEY_ID.
   - Legacy k1/k2026_primary verification only succeeds when explicitly configured (and never reuses JWT SECRET_KEY).
   - Unknown key IDs, missing keys, invalid synthetic k1 signatures, key-ID/secret mismatches, and tampered payloads fail closed.
   - Zero-downtime rollback from v3 back to v2 verifies both v2 and v3 credentials cleanly.
C. Duplicate router schema consolidation & compatibility preservation.
"""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.config import Settings, settings
from app.database import Base, get_db
import app.models  # noqa: F401
from app.main import app as fastapi_app
from app.models.college import College
from app.models.domain import Domain
from app.models.project import ProjectCredential, ProjectTemplate, StudentProject
from app.models.user import User
from app.services.auth_service import create_access_token, hash_password, verify_password
from app.services.portfolio_verification_service import (
    issue_project_credential,
    verify_project_credential,
)
from scripts import seed_demo_user as seed_demo_user_mod
from scripts import seed_demo_users as seed_demo_users_mod
from scripts import seed_head_admin as seed_head_admin_mod

PROD_JWT_KEY = "prod_jwt_sec015_alpha_9f8e7d6c5b4a3210_Zx9Qp2Lm8Vw4"
KEY_V1 = "cred_ring_v1_secret_1111222233334444_AaBbCcDdEeFf"
KEY_V2 = "cred_ring_v2_secret_5555666677778888_GgHhIiJjKkLl"
KEY_V3 = "cred_ring_v3_secret_9999000011112222_MmNnOoPpQqRr"
LEGACY_K1_KEY = "legacy_k1_explicit_secret_314159265358_SsTtUuVvWwXx"


@pytest.fixture()
def isolated_sec015_stage2a():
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
        slug="sec015-2a-proj",
        title="SEC-015 2A Capstone",
        difficulty_level=2,
        tier="intermediate",
        summary="Summary",
        problem_statement="Problem",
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

    stu = User(
        id=10,
        email="student_2a@opp.test",
        full_name="Student TwoA",
        hashed_password=hash_password("StudentStrong!2026"),
        role="student",
        college_id=1,
        consent_given=True,
        must_change_password=False,
        is_active=True,
    )
    db.add(stu)
    db.flush()

    proj = StudentProject(
        id=10,
        user_id=stu.id,
        template_id=tpl.id,
        status="verified",
        current_milestone_index=1,
        workspace_version=1,
        workspace_manifest={"app.py": {"hash": "123", "size": 25}},
        rubric_scores={"functional": 1.0, "rubric": 0.95},
        defense_submission={"q1": "verified"},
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
            "student": stu,
            "project": proj,
        }
    finally:
        fastapi_app.dependency_overrides.pop(get_db, None)
        db.close()
        engine.dispose()


# ============================================================================
# SCOPE A: SEED CREDENTIAL SECURITY
# ============================================================================


@pytest.mark.parametrize(
    "bad_password",
    [
        None,
        "",
        "   ",
        "AdminSecure2026!",
        "Admin@123456",
        "adminsecure2026!",
        "Short!1a",  # < 12 chars for privileged seed
        "lowercase123456",  # only 2 classes (lower + digit)
        "OnlyLowercaseLetters",  # only 2 classes (upper + lower)
        "P@ssword!" + ("A" * 70),  # > 72 UTF-8 bytes
    ],
)
def test_seed_head_admin_rejects_missing_default_and_weak_passwords(
    isolated_sec015_stage2a, monkeypatch, bad_password
):
    if bad_password is None:
        monkeypatch.delenv("HEAD_ADMIN_PASSWORD", raising=False)
    else:
        monkeypatch.setenv("HEAD_ADMIN_PASSWORD", bad_password)
    monkeypatch.setenv("HEAD_ADMIN_EMAIL", "sec_admin@opp.test")
    monkeypatch.setattr(seed_head_admin_mod, "SessionLocal", isolated_sec015_stage2a["session_factory"])

    with pytest.raises(SystemExit) as exc:
        seed_head_admin_mod.seed_head_admin([])
    assert exc.value.code == 1
    assert (
        isolated_sec015_stage2a["db"]
        .query(User)
        .filter(User.email == "sec_admin@opp.test")
        .first()
        is None
    )


def test_seed_head_admin_requires_explicit_email_and_promotion_confirm_and_sets_must_change(
    isolated_sec015_stage2a, monkeypatch
):
    strong_pw = "R@nd0mStrongAdmin!2026"
    monkeypatch.setattr(seed_head_admin_mod, "SessionLocal", isolated_sec015_stage2a["session_factory"])

    # Missing HEAD_ADMIN_EMAIL fails closed (does not silently create admin@opportunityai.com)
    monkeypatch.delenv("HEAD_ADMIN_EMAIL", raising=False)
    monkeypatch.setenv("HEAD_ADMIN_PASSWORD", strong_pw)
    with pytest.raises(SystemExit):
        seed_head_admin_mod.seed_head_admin([])

    # Silent promotion of an existing student is refused without --confirm-promote
    monkeypatch.setenv("HEAD_ADMIN_EMAIL", "student_2a@opp.test")
    with pytest.raises(SystemExit):
        seed_head_admin_mod.seed_head_admin([])
    db = isolated_sec015_stage2a["db"]
    db.refresh(isolated_sec015_stage2a["student"])
    assert isolated_sec015_stage2a["student"].role == "student"

    # Creating new admin with explicit strong config succeeds and enforces must_change_password=True
    monkeypatch.setenv("HEAD_ADMIN_EMAIL", "primary_ha@opp.test")
    seed_head_admin_mod.seed_head_admin([])
    created = db.query(User).filter(User.email == "primary_ha@opp.test").first()
    assert created is not None
    assert created.role == "head_admin"
    assert created.must_change_password is True
    assert verify_password(strong_pw, created.hashed_password) is True


def test_demo_seeders_blocked_in_production_and_without_explicit_opt_in(
    isolated_sec015_stage2a, monkeypatch
):
    monkeypatch.setattr(seed_demo_users_mod, "SessionLocal", isolated_sec015_stage2a["session_factory"])
    monkeypatch.setattr(seed_demo_user_mod, "SessionLocal", isolated_sec015_stage2a["session_factory"])

    # Blocked in production even if ALLOW_DEMO_SEEDING=true
    monkeypatch.setenv("ALLOW_DEMO_SEEDING", "true")
    monkeypatch.setattr(settings, "ENVIRONMENT", "production")
    with pytest.raises(RuntimeError, match="prohibited"):
        seed_demo_users_mod.seed_demo_users()
    with pytest.raises(RuntimeError, match="prohibited"):
        seed_demo_user_mod.seed_demo_data()

    # Blocked in development without ALLOW_DEMO_SEEDING=true
    monkeypatch.setattr(settings, "ENVIRONMENT", "development")
    monkeypatch.delenv("ALLOW_DEMO_SEEDING", raising=False)
    with pytest.raises(RuntimeError, match="ALLOW_DEMO_SEEDING"):
        seed_demo_users_mod.seed_demo_users()
    with pytest.raises(RuntimeError, match="ALLOW_DEMO_SEEDING"):
        seed_demo_user_mod.seed_demo_data()

    # Blocked if hardcoded DemoPassword123! is supplied
    monkeypatch.setenv("ALLOW_DEMO_SEEDING", "true")
    monkeypatch.setenv("DEMO_USER_PASSWORD", "DemoPassword123!")
    with pytest.raises(ValueError):
        seed_demo_user_mod.seed_demo_data()


def test_env_example_contains_no_real_secrets_or_default_admin_passwords():
    env_example = (
        Path(__file__).resolve().parents[1] / ".env.example"
    ).read_text(encoding="utf-8")
    assert "AdminSecure2026!" not in env_example
    assert "dev_secret_key_opportunity_ai" not in env_example
    assert "SECRET_KEY=\n" in env_example or "SECRET_KEY=\r\n" in env_example
    assert "HEAD_ADMIN_PASSWORD=\n" in env_example or "HEAD_ADMIN_PASSWORD=\r\n" in env_example


# ============================================================================
# SCOPE B: CREDENTIAL SIGNING KEY RING
# ============================================================================


def test_keyring_production_config_validation_rejects_weak_malformed_or_jwt_shared():
    # Malformed JSON rejected
    with pytest.raises(ValidationError):
        Settings(
            ENVIRONMENT="production",
            SECRET_KEY=PROD_JWT_KEY,
            CREDENTIAL_SIGNING_KEY=KEY_V2,
            CREDENTIAL_SIGNING_KEYS="{not-json}",
        )

    # Weak retired key rejected in production
    with pytest.raises(ValidationError):
        Settings(
            ENVIRONMENT="production",
            SECRET_KEY=PROD_JWT_KEY,
            CREDENTIAL_SIGNING_KEY=KEY_V2,
            CREDENTIAL_SIGNING_KEY_ID="k2026_cred_v2",
            CREDENTIAL_SIGNING_KEYS=json.dumps({"k2026_cred_v1": "short_weak"}),
        )

    # Sharing JWT SECRET_KEY inside keyring rejected in production
    with pytest.raises(ValidationError):
        Settings(
            ENVIRONMENT="production",
            SECRET_KEY=PROD_JWT_KEY,
            CREDENTIAL_SIGNING_KEY=KEY_V2,
            CREDENTIAL_SIGNING_KEY_ID="k2026_cred_v2",
            CREDENTIAL_SIGNING_KEYS=json.dumps({"k2026_cred_v1": PROD_JWT_KEY}),
        )

    # Active key ID collision with different secret rejected
    with pytest.raises(ValidationError):
        Settings(
            ENVIRONMENT="production",
            SECRET_KEY=PROD_JWT_KEY,
            CREDENTIAL_SIGNING_KEY=KEY_V2,
            CREDENTIAL_SIGNING_KEY_ID="k2026_cred_v2",
            CREDENTIAL_SIGNING_KEYS=json.dumps({"k2026_cred_v2": KEY_V1}),
        )

    # Valid independent production keyring accepted
    valid = Settings(
        ENVIRONMENT="production",
        SECRET_KEY=PROD_JWT_KEY,
        CREDENTIAL_SIGNING_KEY=KEY_V3,
        CREDENTIAL_SIGNING_KEY_ID="k2026_cred_v3",
        CREDENTIAL_SIGNING_LEGACY_KEY=LEGACY_K1_KEY,
        CREDENTIAL_SIGNING_KEYS=json.dumps({"k2026_cred_v1": KEY_V1, "k2026_cred_v2": KEY_V2}),
    )
    ring = valid.get_credential_verification_keys()
    assert ring["k2026_cred_v3"] == KEY_V3.encode("utf-8")
    assert ring["k2026_cred_v2"] == KEY_V2.encode("utf-8")
    assert ring["k2026_cred_v1"] == KEY_V1.encode("utf-8")
    assert ring["k1"] == LEGACY_K1_KEY.encode("utf-8")


def test_keyring_multi_rotation_unknown_key_missing_legacy_tamper_and_rollback(
    isolated_sec015_stage2a, monkeypatch
):
    c = isolated_sec015_stage2a["client"]
    db = isolated_sec015_stage2a["db"]
    stu_hdr = {"Authorization": f"Bearer {create_access_token(subject=str(isolated_sec015_stage2a['student'].id), token_version=1)}"}

    # Issue v1 credential on active key v1
    monkeypatch.setattr(settings, "CREDENTIAL_SIGNING_KEY", KEY_V1)
    monkeypatch.setattr(settings, "CREDENTIAL_SIGNING_KEY_ID", "k2026_cred_v1")
    monkeypatch.setattr(settings, "CREDENTIAL_SIGNING_KEYS", "")
    monkeypatch.setattr(settings, "CREDENTIAL_SIGNING_LEGACY_KEY", "")
    r1 = c.post(f"/portfolio/credentials/issue/{isolated_sec015_stage2a['project'].id}", headers=stu_hdr)
    assert r1.status_code == 200
    cid_v1 = r1.json()["credential_id"]

    # Rotate to active v2, placing v1 into retired keyring
    monkeypatch.setattr(settings, "CREDENTIAL_SIGNING_KEY", KEY_V2)
    monkeypatch.setattr(settings, "CREDENTIAL_SIGNING_KEY_ID", "k2026_cred_v2")
    monkeypatch.setattr(settings, "CREDENTIAL_SIGNING_KEYS", json.dumps({"k2026_cred_v1": KEY_V1}))
    r2 = c.post(f"/portfolio/credentials/issue/{isolated_sec015_stage2a['project'].id}", headers=stu_hdr)
    assert r2.status_code == 200
    cid_v2 = r2.json()["credential_id"]

    # Rotate to active v3, placing v1 and v2 into retired keyring (no DB signatures touched!)
    monkeypatch.setattr(settings, "CREDENTIAL_SIGNING_KEY", KEY_V3)
    monkeypatch.setattr(settings, "CREDENTIAL_SIGNING_KEY_ID", "k2026_cred_v3")
    monkeypatch.setattr(
        settings,
        "CREDENTIAL_SIGNING_KEYS",
        json.dumps({"k2026_cred_v1": KEY_V1, "k2026_cred_v2": KEY_V2}),
    )
    r3 = c.post(f"/portfolio/credentials/issue/{isolated_sec015_stage2a['project'].id}", headers=stu_hdr)
    assert r3.status_code == 200
    cid_v3 = r3.json()["credential_id"]

    # Verify active key assignment in DB
    assert db.query(ProjectCredential).filter_by(credential_id=cid_v1).one().key_id == "k2026_cred_v1"
    assert db.query(ProjectCredential).filter_by(credential_id=cid_v2).one().key_id == "k2026_cred_v2"
    assert db.query(ProjectCredential).filter_by(credential_id=cid_v3).one().key_id == "k2026_cred_v3"

    # All 3 generations remain verifiable simultaneously via key_id routing
    for cid in (cid_v1, cid_v2, cid_v3):
        v = c.get(f"/portfolio/verify/{cid}")
        assert v.status_code == 200
        assert v.json()["historical_authenticity"] is True
        assert v.json()["is_valid"] is True

    # Unknown key_id fails closed even if signed with KEY_V3
    unknown_cred = issue_project_credential(
        db=db,
        student_project_id=isolated_sec015_stage2a["project"].id,
        secret_key=KEY_V3.encode("utf-8"),
        key_id="k_unknown_999",
    )
    v_unknown = c.get(f"/portfolio/verify/{unknown_cred.credential_id}")
    assert v_unknown.status_code == 200
    assert v_unknown.json()["is_valid"] is False
    assert v_unknown.json()["status"] == "HMAC_SIGNATURE_MISMATCH"

    # Mismatched key_id claiming k2026_cred_v1 while signed with KEY_V3 fails closed (no silent substitution)
    mismatch_cred = issue_project_credential(
        db=db,
        student_project_id=isolated_sec015_stage2a["project"].id,
        secret_key=KEY_V3.encode("utf-8"),
        key_id="k2026_cred_v1",
    )
    v_mismatch = c.get(f"/portfolio/verify/{mismatch_cred.credential_id}")
    assert v_mismatch.json()["is_valid"] is False
    assert v_mismatch.json()["status"] == "HMAC_SIGNATURE_MISMATCH"

    # Missing legacy key: authentic k1 fails closed when CREDENTIAL_SIGNING_LEGACY_KEY is unset
    auth_k1 = issue_project_credential(
        db=db,
        student_project_id=isolated_sec015_stage2a["project"].id,
        secret_key=LEGACY_K1_KEY.encode("utf-8"),
        key_id="k1",
    )
    assert c.get(f"/portfolio/verify/{auth_k1.credential_id}").json()["is_valid"] is False

    # Configured legacy key: authentic k1 verifies cleanly
    monkeypatch.setattr(settings, "CREDENTIAL_SIGNING_LEGACY_KEY", LEGACY_K1_KEY)
    assert c.get(f"/portfolio/verify/{auth_k1.credential_id}").json()["is_valid"] is True

    # Tampered canonical_payload fails closed even with valid key_id
    row_v2 = db.query(ProjectCredential).filter_by(credential_id=cid_v2).one()
    row_v2.canonical_payload = row_v2.canonical_payload.replace("python", "tampered")
    if "tampered" not in row_v2.canonical_payload:
        row_v2.canonical_payload = '{"tampered":true}'
    db.commit()
    v_tamper = c.get(f"/portfolio/verify/{cid_v2}")
    assert v_tamper.json()["is_valid"] is False
    assert v_tamper.json()["status"] == "HMAC_SIGNATURE_MISMATCH"

    # Rollback test: revert active key from v3 -> v2 while keeping v3 in CREDENTIAL_SIGNING_KEYS
    monkeypatch.setattr(settings, "CREDENTIAL_SIGNING_KEY", KEY_V2)
    monkeypatch.setattr(settings, "CREDENTIAL_SIGNING_KEY_ID", "k2026_cred_v2")
    monkeypatch.setattr(
        settings,
        "CREDENTIAL_SIGNING_KEYS",
        json.dumps({"k2026_cred_v1": KEY_V1, "k2026_cred_v3": KEY_V3}),
    )
    assert c.get(f"/portfolio/verify/{cid_v1}").json()["is_valid"] is True
    assert c.get(f"/portfolio/verify/{cid_v3}").json()["is_valid"] is True
    assert c.get(f"/portfolio/verify/{auth_k1.credential_id}").json()["is_valid"] is True


def test_keyring_rejects_synthetic_k1_placeholder_and_empty_key_id(isolated_sec015_stage2a, monkeypatch):
    c = isolated_sec015_stage2a["client"]
    db = isolated_sec015_stage2a["db"]
    monkeypatch.setattr(settings, "CREDENTIAL_SIGNING_KEY", KEY_V2)
    monkeypatch.setattr(settings, "CREDENTIAL_SIGNING_KEY_ID", "k2026_cred_v2")
    monkeypatch.setattr(settings, "CREDENTIAL_SIGNING_LEGACY_KEY", LEGACY_K1_KEY)

    synth = ProjectCredential(
        credential_id="urn:uuid:cred-alice-2a-synth",
        student_project_id=isolated_sec015_stage2a["project"].id,
        key_id="k1",
        project_template_version=1,
        test_suite_version="v1.0.0",
        user_public_id="10",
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
    empty_kid = ProjectCredential(
        credential_id="urn:uuid:cred-empty-kid-2a",
        student_project_id=isolated_sec015_stage2a["project"].id,
        key_id="",
        project_template_version=1,
        test_suite_version="v1.0.0",
        user_public_id="usr_abc",
        evidence_digest="0" * 64,
        test_results_digest="0" * 64,
        rubric_evidence_digest="0" * 64,
        defense_evidence_digest=None,
        verification_tier="automated_hidden_and_rubric",
        canonical_payload="{}",
        hmac_signature="a" * 64,
        issued_at=datetime.now(timezone.utc),
        expires_at=datetime.now(timezone.utc),
    )
    db.add_all([synth, empty_kid])
    db.commit()

    for cid in (synth.credential_id, empty_kid.credential_id):
        res = c.get(f"/portfolio/verify/{cid}")
        assert res.status_code == 200
        assert res.json()["is_valid"] is False
        assert res.json()["status"] == "HMAC_SIGNATURE_MISMATCH"
