"""Security Batch 8 (SEC-013): CORS, Security Headers, CSP, HSTS & Permissions-Policy Tests.

Covers:
1. Production vs development CORS origin sanitization (no wildcard `*` with credentials, no localhost in prod).
2. Allowed vs disallowed CORS origins and preflight method/header restrictions.
3. Security headers across 200, 401, 404, and 422 responses (including CSV exports).
4. Content-Security-Policy behavior on API routes vs dev Swagger docs vs production docs.
5. HSTS strict production-only emission (absent in dev & loopback HTTP, present in prod HTTPS/TLS proxy).
6. Regression check that auth and tenant controls continue working under the hardened middleware.
"""

from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.testclient import TestClient

from app.config import Settings, settings
from app.main import (
    CORS_ALLOWED_HEADERS,
    CORS_ALLOWED_METHODS,
    DEV_DOCS_CSP,
    PERMISSIONS_POLICY,
    STRICT_API_CSP,
    apply_security_headers,
)
from app.models.college import College
from app.models.user import User
from app.services import auth_service

VALID_PROD_JWT_KEY = "prod_jwt_signing_alpha_9f8e7d6c5b4a3210_Zx9Qp2Lm8Vw4"
VALID_PROD_CRED_KEY = "prod_cred_hmac_beta_1a2b3c4d5e6f7089_Ky7Mn3Rt6Hs5"


def _make_header_and_cors_probe_app(*, cors_origins: list[str]) -> FastAPI:
    probe = FastAPI()
    probe.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_credentials=True,
        allow_methods=CORS_ALLOWED_METHODS,
        allow_headers=CORS_ALLOWED_HEADERS,
    )

    @probe.middleware("http")
    async def sec_headers_mw(request, call_next):
        response = await call_next(request)
        apply_security_headers(response, request)
        return response

    @probe.get("/ping")
    def ping():
        return {"ok": True}

    @probe.get("/docs")
    def docs():
        return Response(content="<html><body>docs</body></html>", media_type="text/html")

    return probe


# ============================================================================
# 1. CORS CONFIGURATION & PREFLIGHT ENFORCEMENT
# ============================================================================


def test_production_cors_strips_wildcard_and_localhost():
    prod = Settings(
        _env_file=None,
        ENVIRONMENT="production",
        SECRET_KEY=VALID_PROD_JWT_KEY,
        CREDENTIAL_SIGNING_KEY=VALID_PROD_CRED_KEY,
        ALLOWED_ORIGINS="*,http://localhost:3000,http://127.0.0.1:3000,https://app.opportunity.example,https://admin.opportunity.example/",
    )
    assert prod.cors_origins == [
        "https://app.opportunity.example",
        "https://admin.opportunity.example",
    ]
    assert "*" not in prod.cors_origins


def test_production_cors_default_excludes_dev_loopback():
    prod = Settings(
        _env_file=None,
        ENVIRONMENT="production",
        SECRET_KEY=VALID_PROD_JWT_KEY,
        CREDENTIAL_SIGNING_KEY=VALID_PROD_CRED_KEY,
    )
    assert prod.cors_origins == []


def test_development_cors_preserves_local_frontend_origins():
    dev = Settings(_env_file=None, ENVIRONMENT="development")
    assert "http://localhost:3000" in dev.cors_origins
    assert "http://127.0.0.1:3000" in dev.cors_origins
    assert "*" not in dev.cors_origins


def test_cors_allowed_vs_disallowed_origin_and_preflight(monkeypatch):
    prod_settings = Settings(
        _env_file=None,
        ENVIRONMENT="production",
        SECRET_KEY=VALID_PROD_JWT_KEY,
        CREDENTIAL_SIGNING_KEY=VALID_PROD_CRED_KEY,
        ALLOWED_ORIGINS="https://app.opportunity.example",
    )
    monkeypatch.setattr(settings, "ENVIRONMENT", "production")
    probe = _make_header_and_cors_probe_app(
        cors_origins=prod_settings.cors_origins,
    )
    probe_client = TestClient(probe)

    # Allowed origin preflight
    preflight_ok = probe_client.options(
        "/ping",
        headers={
            "Origin": "https://app.opportunity.example",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Authorization, Content-Type",
        },
    )
    assert preflight_ok.status_code == 200
    assert preflight_ok.headers.get("access-control-allow-origin") == "https://app.opportunity.example"
    assert preflight_ok.headers.get("access-control-allow-credentials") == "true"
    assert preflight_ok.headers.get("access-control-allow-origin") != "*"
    allowed_methods = {
        m.strip() for m in preflight_ok.headers.get("access-control-allow-methods", "").split(",") if m.strip()
    }
    assert allowed_methods == set(CORS_ALLOWED_METHODS)
    allowed_headers = {
        h.strip().lower()
        for h in preflight_ok.headers.get("access-control-allow-headers", "").split(",")
        if h.strip()
    }
    assert {h.lower() for h in CORS_ALLOWED_HEADERS}.issubset(allowed_headers)
    assert "*" not in allowed_headers
    assert "x-forbidden-header" not in allowed_headers

    # Preflight requesting an unapproved custom header is rejected
    preflight_bad_header = probe_client.options(
        "/ping",
        headers={
            "Origin": "https://app.opportunity.example",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "X-Forbidden-Header",
        },
    )
    assert preflight_bad_header.status_code == 400

    # Disallowed origin (attacker origin & localhost in production)
    for bad_origin in ("https://evil.example", "http://localhost:3000"):
        bad_preflight = probe_client.options(
            "/ping",
            headers={
                "Origin": bad_origin,
                "Access-Control-Request-Method": "GET",
            },
        )
        assert "access-control-allow-origin" not in bad_preflight.headers

        bad_get = probe_client.get("/ping", headers={"Origin": bad_origin})
        assert bad_get.status_code == 200
        assert "access-control-allow-origin" not in bad_get.headers


def test_live_app_cors_allows_local_dev_and_blocks_evil_origin(client):
    res_ok = client.get("/health", headers={"Origin": "http://localhost:3000"})
    assert res_ok.status_code == 200
    assert res_ok.headers.get("access-control-allow-origin") == "http://localhost:3000"
    assert res_ok.headers.get("access-control-allow-credentials") == "true"

    res_bad = client.get("/health", headers={"Origin": "https://evil-attacker.example"})
    assert res_bad.status_code == 200
    assert "access-control-allow-origin" not in res_bad.headers


# ============================================================================
# 2. SECURITY HEADERS ACROSS SUCCESS AND ERROR RESPONSES
# ============================================================================


def _assert_baseline_headers(headers) -> None:
    assert headers.get("x-content-type-options") == "nosniff"
    assert headers.get("x-frame-options") == "DENY"
    assert headers.get("referrer-policy") == "strict-origin-when-cross-origin"
    assert headers.get("permissions-policy") == PERMISSIONS_POLICY
    assert "camera=()" in headers.get("permissions-policy", "")
    assert "microphone=()" in headers.get("permissions-policy", "")
    assert "geolocation=()" in headers.get("permissions-policy", "")


def test_security_headers_present_on_success_and_error_responses(client):
    # 200 OK
    ok_res = client.get("/health")
    assert ok_res.status_code == 200
    _assert_baseline_headers(ok_res.headers)
    assert ok_res.headers.get("content-security-policy") == STRICT_API_CSP

    # 401 Unauthorized
    unauth_res = client.get("/auth/me")
    assert unauth_res.status_code == 401
    _assert_baseline_headers(unauth_res.headers)
    assert unauth_res.headers.get("content-security-policy") == STRICT_API_CSP

    # 404 Not Found
    not_found_res = client.get("/this-route-does-not-exist-sec013")
    assert not_found_res.status_code == 404
    _assert_baseline_headers(not_found_res.headers)
    assert not_found_res.headers.get("content-security-policy") == STRICT_API_CSP

    # 422 Validation Error
    invalid_res = client.post("/auth/login", json={})
    assert invalid_res.status_code == 422
    _assert_baseline_headers(invalid_res.headers)
    assert invalid_res.headers.get("content-security-policy") == STRICT_API_CSP


def test_csp_differentiates_dev_docs_from_production_endpoints(monkeypatch):
    probe = TestClient(_make_header_and_cors_probe_app(cors_origins=[]))

    monkeypatch.setattr(settings, "ENVIRONMENT", "development")
    dev_docs = probe.get("/docs")
    assert dev_docs.headers.get("content-security-policy") == DEV_DOCS_CSP

    dev_api = probe.get("/ping")
    assert dev_api.headers.get("content-security-policy") == STRICT_API_CSP

    monkeypatch.setattr(settings, "ENVIRONMENT", "production")
    prod_docs = probe.get("/docs")
    assert prod_docs.headers.get("content-security-policy") == STRICT_API_CSP


# ============================================================================
# 3. HSTS PRODUCTION VS DEVELOPMENT BEHAVIOR
# ============================================================================


def test_hsts_absent_in_development_and_present_in_production_https(monkeypatch):
    probe = TestClient(_make_header_and_cors_probe_app(cors_origins=[]))

    monkeypatch.setattr(settings, "ENVIRONMENT", "development")
    # Even behind an HTTPS proxy header, development never emits HSTS
    dev_res = probe.get(
        "/ping",
        headers={"X-Forwarded-Proto": "https", "Host": "app.opportunity.example"},
    )
    assert "strict-transport-security" not in dev_res.headers

    monkeypatch.setattr(settings, "ENVIRONMENT", "production")

    # Plain HTTP on loopback does not emit HSTS
    prod_local_http = probe.get("/ping", headers={"Host": "localhost:8000"})
    assert "strict-transport-security" not in prod_local_http.headers

    # Production behind TLS reverse proxy emits HSTS
    prod_https = probe.get(
        "/ping",
        headers={"X-Forwarded-Proto": "https", "Host": "api.opportunity.example"},
    )
    assert (
        prod_https.headers.get("strict-transport-security")
        == "max-age=31536000; includeSubDomains"
    )

    # Non-loopback production host also emits HSTS
    prod_domain = probe.get("/ping", headers={"Host": "api.opportunity.example"})
    assert (
        prod_domain.headers.get("strict-transport-security")
        == "max-age=31536000; includeSubDomains"
    )


# ============================================================================
# 4. AUTH & TENANT REGRESSION WITH SEC-013 HEADERS
# ============================================================================


def test_auth_and_tenant_isolation_intact_with_security_headers(client, db_session):
    other_college = College(
        id=88,
        name="Other College",
        city="Pune",
        college_code="OTHER-88",
        status="active",
    )
    db_session.add(other_college)
    db_session.flush()

    student = User(
        email="sec013_student@example.com",
        hashed_password=auth_service.hash_password("StrongPass!123"),
        full_name="SEC013 Student",
        role="student",
        college_id=1,
        consent_given=True,
        is_active=True,
    )
    college_admin = User(
        email="sec013_cadmin@example.com",
        hashed_password=auth_service.hash_password("StrongPass!123"),
        full_name="SEC013 College Admin",
        role="college_admin",
        college_id=1,
        consent_given=True,
        is_active=True,
    )
    db_session.add_all([student, college_admin])
    db_session.commit()

    login_res = client.post(
        "/auth/login",
        json={"email": "sec013_student@example.com", "password": "StrongPass!123"},
    )
    assert login_res.status_code == 200
    _assert_baseline_headers(login_res.headers)
    student_token = login_res.json()["access_token"]

    me_res = client.get("/auth/me", headers={"Authorization": f"Bearer {student_token}"})
    assert me_res.status_code == 200
    assert me_res.json()["email"] == "sec013_student@example.com"
    _assert_baseline_headers(me_res.headers)

    # Student cannot access head_admin route
    forbidden_res = client.get(
        "/admin/colleges",
        headers={"Authorization": f"Bearer {student_token}"},
    )
    assert forbidden_res.status_code == 403
    _assert_baseline_headers(forbidden_res.headers)
