"""Security Batch 4 (SEC-009): Authentication & Secret Management Regression Tests.

Covers:
1. Production/staging rejection of missing, default, weak, low-entropy, or shared secrets.
2. Acceptance of valid independent JWT and credential-HMAC secrets without secret leakage.
3. Strict key separation between JWT signing (SECRET_KEY) and ProjectCredential / challenge HMACs.
4. Server-enforced POST /auth/logout token revocation and cross-user revocation prevention.
5. Token invalidation on password change, admin password reset, and admin deactivation.
"""

from contextlib import contextmanager
from datetime import timedelta
import jwt
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import Settings, settings
from app.database import Base, get_db
from app.main import app
from app.models.auth_security import RevokedToken, UserTokenState
from app.models.domain import Domain
from app.models.project import ProjectCredential, ProjectTemplate, StudentProject
from app.models.user import User
from app.services import auth_service, college_service
from app.services.portfolio_verification_service import (
    issue_project_credential,
    verify_project_credential,
)
from app.services.understanding_service import (
    generate_challenge_token,
    verify_challenge_token,
)

VALID_PROD_JWT_KEY = "prod_jwt_signing_alpha_9f8e7d6c5b4a3210_Zx9Qp2Lm8Vw4"
VALID_PROD_CRED_KEY = "prod_cred_hmac_beta_1a2b3c4d5e6f7089_Ky7Mn3Rt6Hs5"
VALID_LEGACY_CRED_KEY = "legacy_migration_cred_key_3141592653589793_AbCdEfGh"


def _create_user(
    db_session,
    *,
    email: str,
    password: str = "InitialStrongPass!1",
    role: str = "student",
    college_id: int | None = 1,
    must_change_password: bool = False,
) -> User:
    user = User(
        email=email,
        hashed_password=auth_service.hash_password(password),
        full_name=f"{role.title()} User",
        role=role,
        college_id=college_id,
        consent_given=True,
        must_change_password=must_change_password,
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def _login(client, email: str, password: str = "InitialStrongPass!1") -> str:
    res = client.post("/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, res.text
    return res.json()["access_token"]


# ============================================================================
# 1. PRODUCTION SECRET VALIDATION
# ============================================================================


@pytest.mark.parametrize("env_name", ["production", "prod", "staging", " PRODUCTION "])
def test_production_startup_rejects_missing_secrets(env_name: str):
    with pytest.raises(ValidationError) as exc_info:
        Settings(
            _env_file=None,
            ENVIRONMENT=env_name,
            SECRET_KEY="",
            CREDENTIAL_SIGNING_KEY="",
        )
    msg = str(exc_info.value)
    assert "SECRET_KEY" in msg
    assert "CREDENTIAL_SIGNING_KEY" in msg


@pytest.mark.parametrize(
    "bad_jwt_key",
    [
        "dev_secret_key_opportunity_ai_2026_super_secure",
        "your_development_secret_key_change_in_prod",
        "changeme",
        "short_key_12345",
        "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    ],
)
def test_production_startup_rejects_default_or_weak_jwt_secret(bad_jwt_key: str):
    with pytest.raises(ValidationError) as exc_info:
        Settings(
            _env_file=None,
            ENVIRONMENT="production",
            SECRET_KEY=bad_jwt_key,
            CREDENTIAL_SIGNING_KEY=VALID_PROD_CRED_KEY,
        )
    # Never echo the attempted secret value in error messages
    if len(bad_jwt_key) >= 12:
        assert bad_jwt_key not in str(exc_info.value)


def test_production_startup_rejects_default_env_fallback_even_with_env_file(monkeypatch):
    """Even without _env_file=None, production tier must reject .env dev secrets.

    Updated for M-SEC-01 remediation: conftest now injects ephemeral test-only
    secrets via the environment, so clear them here to exercise the .env file path.
    """
    monkeypatch.delenv("SECRET_KEY", raising=False)
    monkeypatch.delenv("CREDENTIAL_SIGNING_KEY", raising=False)
    with pytest.raises(ValidationError):
        Settings(ENVIRONMENT="production")


def test_production_startup_rejects_shared_jwt_and_credential_secrets():
    with pytest.raises(ValidationError) as exc_info:
        Settings(
            _env_file=None,
            ENVIRONMENT="production",
            SECRET_KEY=VALID_PROD_JWT_KEY,
            CREDENTIAL_SIGNING_KEY=VALID_PROD_JWT_KEY,
        )
    assert "distinct" in str(exc_info.value).lower()
    assert VALID_PROD_JWT_KEY not in str(exc_info.value)


def test_production_startup_accepts_valid_independent_secrets():
    prod_settings = Settings(
        _env_file=None,
        ENVIRONMENT="production",
        SECRET_KEY=VALID_PROD_JWT_KEY,
        CREDENTIAL_SIGNING_KEY=VALID_PROD_CRED_KEY,
        ALLOW_UNSAFE_HOST_EXECUTION=True,
    )
    assert prod_settings.SECRET_KEY == VALID_PROD_JWT_KEY
    assert prod_settings.CREDENTIAL_SIGNING_KEY == VALID_PROD_CRED_KEY
    assert prod_settings.ALLOW_UNSAFE_HOST_EXECUTION is False


# ============================================================================
# 2. KEY SEPARATION BETWEEN JWT & CREDENTIAL HMAC
# ============================================================================


@contextmanager
def _isolated_portfolio_client(tmp_path, db_name: str):
    """Yields (TestClient, Session) on a standalone SQLite DB outside outer transaction wrappers."""
    db_file = tmp_path / db_name
    engine = create_engine(
        f"sqlite:///{db_file.as_posix()}",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    LocalSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    def override_get_db():
        s = LocalSession()
        try:
            yield s
        finally:
            s.close()

    app.dependency_overrides[get_db] = override_get_db
    db_session = LocalSession()
    try:
        with TestClient(app) as isolated_client:
            yield isolated_client, db_session
    finally:
        db_session.close()
        app.dependency_overrides.clear()
        engine.dispose()


def test_jwt_and_credential_keys_cannot_cross_verify(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "SECRET_KEY", VALID_PROD_JWT_KEY)
    monkeypatch.setattr(settings, "CREDENTIAL_SIGNING_KEY", VALID_PROD_CRED_KEY)

    with _isolated_portfolio_client(tmp_path, "isolated_portfolio_sec009.db") as (isolated_client, db_session):
        student = _create_user(db_session, email="keysep_student@example.com")
        dom = Domain(id=2, name="Python Developer", description="Python", version_tag="v1")
        db_session.add(dom)
        db_session.flush()

        template = ProjectTemplate(
            domain_id=dom.id,
            slug="sec009-key-sep-proj",
            title="Key Separation Project",
            summary="Test",
            problem_statement="Test",
            prerequisites=[],
            milestones=[],
            rubrics={"functional_threshold": 0.8},
            defense_questions=[],
            starter_files={},
            version=1,
            test_suite_version="v1.0.0",
        )
        db_session.add(template)
        db_session.flush()

        project = StudentProject(
            user_id=student.id,
            template_id=template.id,
            status="verified",
            current_milestone_index=1,
            workspace_version=1,
            workspace_manifest={"app.py": {"hash": "123", "size": 5}},
            rubric_scores={"functional": 1.0},
        )
        db_session.add(project)
        db_session.commit()
        db_session.refresh(project)

        # 1. Issue credential via API -> signed with CREDENTIAL_SIGNING_KEY, key_id=k2026_cred_v2
        token = _login(isolated_client, student.email)
        headers = {"Authorization": f"Bearer {token}"}
        issue_res = isolated_client.post(f"/portfolio/credentials/issue/{project.id}", headers=headers)
        assert issue_res.status_code in (200, 201), issue_res.text
        cred_id = issue_res.json()["credential_id"]

        cred_row = db_session.query(ProjectCredential).filter_by(credential_id=cred_id).first()
        assert cred_row is not None
        assert cred_row.key_id == settings.CREDENTIAL_SIGNING_KEY_ID

        # 2. Public verification succeeds with CREDENTIAL_SIGNING_KEY
        verify_res = isolated_client.get(f"/portfolio/verify/{cred_id}")
        assert verify_res.status_code == 200
        assert verify_res.json()["is_valid"] is True

        # 3. Verifying directly with JWT SECRET_KEY fails HMAC check
        wrong_key_verify = verify_project_credential(
            db_session, cred_id, VALID_PROD_JWT_KEY.encode("utf-8")
        )
        assert wrong_key_verify["is_valid"] is False
        assert wrong_key_verify["historical_authenticity"] is False

        # 4. A forged credential signed using JWT SECRET_KEY fails public /portfolio/verify
        forged_cred = issue_project_credential(
            db=db_session,
            student_project_id=project.id,
            secret_key=VALID_PROD_JWT_KEY.encode("utf-8"),
            key_id="k2026_primary",
        )
        forged_verify = isolated_client.get(f"/portfolio/verify/{forged_cred.credential_id}")
        assert forged_verify.status_code == 200
        assert forged_verify.json()["is_valid"] is False
        assert forged_verify.json()["historical_authenticity"] is False

        # 5. A JWT signed using CREDENTIAL_SIGNING_KEY is rejected by protected API routes
        cred_signed_jwt = jwt.encode(
            {
                "sub": str(student.id),
                "jti": "forgedjti123",
                "tv": 1,
                "typ": "access",
                "exp": 4102444800,
                "iat": 1700000000,
            },
            VALID_PROD_CRED_KEY,
            algorithm=settings.ALGORITHM,
        )
        me_res = isolated_client.get("/auth/me", headers={"Authorization": f"Bearer {cred_signed_jwt}"})
        assert me_res.status_code == 401


def test_legacy_credential_key_never_falls_back_to_jwt_secret(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "SECRET_KEY", VALID_PROD_JWT_KEY)
    monkeypatch.setattr(settings, "CREDENTIAL_SIGNING_KEY", VALID_PROD_CRED_KEY)
    # Even if someone misconfigures CREDENTIAL_SIGNING_LEGACY_KEY = SECRET_KEY, refuse reuse
    monkeypatch.setattr(settings, "CREDENTIAL_SIGNING_LEGACY_KEY", VALID_PROD_JWT_KEY)
    assert settings.get_credential_legacy_signing_key() is None

    # With a distinct configured legacy key, legacy k2026_primary verifies cleanly
    monkeypatch.setattr(settings, "CREDENTIAL_SIGNING_LEGACY_KEY", VALID_LEGACY_CRED_KEY)
    with _isolated_portfolio_client(tmp_path, "isolated_legacy_sec009.db") as (isolated_client, db_session):
        student = _create_user(db_session, email="legacy_cred@example.com")
        dom = Domain(id=2, name="Python Developer", description="Python", version_tag="v1")
        db_session.add(dom)
        db_session.flush()
        template = ProjectTemplate(
            domain_id=dom.id,
            slug="sec009-legacy-proj",
            title="Legacy Cred Project",
            summary="Test",
            problem_statement="Test",
            prerequisites=[],
            milestones=[],
            rubrics={},
            defense_questions=[],
            starter_files={},
            version=1,
            test_suite_version="v1.0.0",
        )
        db_session.add(template)
        db_session.flush()
        project = StudentProject(
            user_id=student.id,
            template_id=template.id,
            status="verified",
            current_milestone_index=1,
            workspace_version=1,
            workspace_manifest={},
            rubric_scores={},
        )
        db_session.add(project)
        db_session.commit()

        legacy_cred = issue_project_credential(
            db=db_session,
            student_project_id=project.id,
            secret_key=VALID_LEGACY_CRED_KEY.encode("utf-8"),
            key_id="k2026_primary",
        )
        res = isolated_client.get(f"/portfolio/verify/{legacy_cred.credential_id}")
        assert res.status_code == 200
        assert res.json()["is_valid"] is True


def test_challenge_token_uses_domain_separated_hmac_key(monkeypatch):
    monkeypatch.setattr(settings, "SECRET_KEY", VALID_PROD_JWT_KEY)
    monkeypatch.setattr(settings, "CREDENTIAL_SIGNING_KEY", VALID_PROD_CRED_KEY)
    assert settings.get_challenge_signing_key() != VALID_PROD_JWT_KEY.encode("utf-8")

    token, _ = generate_challenge_token(review_id=5, user_id=9, concept_id="c1", question_ids=[1, 2])
    assert verify_challenge_token(token, user_id=9, review_id=5, concept_id="c1") == [1, 2]


# ============================================================================
# 3. AUTHENTICATION, LOGOUT REVOCATION & PASSWORD-CHANGE INVALIDATION
# ============================================================================


def test_invalid_expired_missing_and_malformed_jwt_rejected(client, db_session):
    student = _create_user(db_session, email="jwt_validation@example.com")

    # Missing auth header
    assert client.get("/auth/me").status_code == 401
    # Garbage token
    assert client.get("/auth/me", headers={"Authorization": "Bearer not.a.jwt"}).status_code == 401

    # Expired token
    expired = auth_service.create_access_token(
        subject=student.id,
        expires_delta=timedelta(minutes=-5),
    )
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {expired}"}).status_code == 401

    # Legacy-shaped JWT missing required jti / tv claims
    incomplete_jwt = jwt.encode(
        {"sub": str(student.id), "exp": 4102444800, "iat": 1700000000},
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {incomplete_jwt}"}).status_code == 401


def test_logout_revokes_token_and_prevents_cross_user_revocation(client, db_session):
    alice = _create_user(db_session, email="alice_logout@example.com")
    bob = _create_user(db_session, email="bob_logout@example.com")

    alice_t1 = _login(client, alice.email)
    alice_t2 = _login(client, alice.email)
    bob_t1 = _login(client, bob.email)

    # Confirm valid before logout
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {alice_t1}"}).status_code == 200
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {bob_t1}"}).status_code == 200

    # Alice tries to pass unauthorized target fields in /auth/logout -> rejected (422)
    bad_logout = client.post(
        "/auth/logout",
        json={"user_id": bob.id},
        headers={"Authorization": f"Bearer {alice_t1}"},
    )
    assert bad_logout.status_code == 422

    # Alice logs out her current session token alice_t1
    logout_res = client.post("/auth/logout", headers={"Authorization": f"Bearer {alice_t1}"})
    assert logout_res.status_code == 200
    assert logout_res.json()["status"] == "ok"

    # Revoked token is persisted in DB and rejected on reuse
    payload_t1 = auth_service.decode_access_token(alice_t1)
    assert payload_t1 is not None
    revoked_row = db_session.query(RevokedToken).filter_by(jti=payload_t1["jti"]).first()
    assert revoked_row is not None
    assert revoked_row.user_id == alice.id

    reused_res = client.get("/auth/me", headers={"Authorization": f"Bearer {alice_t1}"})
    assert reused_res.status_code == 401
    assert client.post("/auth/logout", headers={"Authorization": f"Bearer {alice_t1}"}).status_code == 401

    # Bob's session and Alice's second tab session remain unaffected on single-session logout
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {bob_t1}"}).status_code == 200
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {alice_t2}"}).status_code == 200

    # Logout with all_sessions=True invalidates Alice's remaining sessions while leaving Bob active
    logout_all = client.post(
        "/auth/logout",
        json={"all_sessions": True},
        headers={"Authorization": f"Bearer {alice_t2}"},
    )
    assert logout_all.status_code == 200
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {alice_t2}"}).status_code == 401
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {bob_t1}"}).status_code == 200


def test_must_change_password_user_can_still_logout(client, db_session):
    admin = _create_user(
        db_session,
        email="forced_reset_admin@example.com",
        role="college_admin",
        college_id=1,
        must_change_password=True,
    )
    token = _login(client, admin.email)
    # Regular endpoint blocked by forced password change gate
    assert client.get("/college-admin/my-college", headers={"Authorization": f"Bearer {token}"}).status_code == 403
    # Logout still allowed and revokes the token
    assert client.post("/auth/logout", headers={"Authorization": f"Bearer {token}"}).status_code == 200
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {token}"}).status_code == 401


def test_password_change_invalidates_prior_tokens_and_allows_new_login(client, db_session):
    user = _create_user(db_session, email="pw_rotate@example.com")
    other = _create_user(db_session, email="pw_other@example.com")

    old_token_1 = _login(client, user.email)
    old_token_2 = auth_service.create_access_token(subject=user.id)
    other_token = _login(client, other.email)

    assert client.get("/auth/me", headers={"Authorization": f"Bearer {old_token_1}"}).status_code == 200
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {old_token_2}"}).status_code == 200

    # Change password
    change_res = client.post(
        "/auth/change-password",
        json={
            "current_password": "InitialStrongPass!1",
            "new_password": "RotatedStrongPass!2",
        },
        headers={"Authorization": f"Bearer {old_token_1}"},
    )
    assert change_res.status_code == 200
    rotated_token = change_res.json().get("access_token")
    assert rotated_token

    # User token version incremented in DB
    state = db_session.query(UserTokenState).filter_by(user_id=user.id).first()
    assert state is not None
    assert state.token_version >= 2

    # All pre-change tokens immediately fail with 401
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {old_token_1}"}).status_code == 401
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {old_token_2}"}).status_code == 401

    # Rotated session token and fresh login with new password both succeed
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {rotated_token}"}).status_code == 200
    fresh_token = _login(client, user.email, "RotatedStrongPass!2")
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {fresh_token}"}).status_code == 200

    # Another user's session remains unaffected
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {other_token}"}).status_code == 200


def test_admin_password_reset_and_deactivation_invalidate_prior_tokens(client, db_session):
    c_admin = _create_user(
        db_session,
        email="college_admin_reset@example.com",
        role="college_admin",
        college_id=1,
    )
    pre_reset_token = _login(client, c_admin.email)
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {pre_reset_token}"}).status_code == 200

    # Admin password reset invalidates pre-reset token
    _, temp_pw = college_service.reset_college_admin_password(db_session, c_admin.id)
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {pre_reset_token}"}).status_code == 401

    # New temp password logs in, then deactivation invalidates it
    temp_token = _login(client, c_admin.email, temp_pw)
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {temp_token}"}).status_code == 200
    college_service.toggle_college_admin_status(db_session, c_admin.id, is_active=False)
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {temp_token}"}).status_code == 401
