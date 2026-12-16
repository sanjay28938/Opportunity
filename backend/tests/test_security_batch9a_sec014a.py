"""Security Batch 9A (SEC-014A): Targeted Hardening Regression Tests.

Covers:
1. Scope A: AUTH_THROTTLE_DB_PATH protection (rejecting opportunity.db, pilot_live.db, URIs, temp dirs in prod) & .gitignore rules.
2. Scope B: Atomic BEGIN IMMEDIATE rate limiting under concurrent requests, unlocked-only eviction, campus-NAT non-penalty, and fail-closed 503 on SQLite/IO failures.
3. Scope C: Canonical IPv4/IPv6/IPv4-mapped IPv6 handling, IPv6 /64 prefix grouping, and rightmost-untrusted X-Forwarded-For parsing.
4. Scope D: NFKC Unicode weak/whitespace checks, explicit 72-byte UTF-8 boundary (no silent truncation), and legacy login compatibility.
"""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sqlite3
import tempfile
import time
from types import SimpleNamespace

import bcrypt
from pydantic import ValidationError
import pytest

from app.config import BACKEND_DIR, Settings, resolve_and_validate_throttle_db_path, settings
from app.models.user import User
from app.services import auth_service, rate_limit_service


def _create_user(db_session, *, email: str, password: str = "StrongPass!2026") -> User:
    user = User(
        email=email,
        hashed_password=auth_service.hash_password(password),
        full_name="SEC014A Tester",
        role="student",
        college_id=1,
        consent_given=True,
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


# ============================================================================
# SCOPE A — THROTTLE DB PATH PROTECTION & HYGIENE
# ============================================================================


@pytest.mark.parametrize(
    "bad_path",
    [
        "opportunity.db",
        "./opportunity.db",
        str(BACKEND_DIR / "opportunity.db"),
        "pilot_live.db",
        "opportunity.db.bak",
        ":memory:",
        "file:throttle.db?mode=memory",
        "sqlite:///./throttle.db",
    ],
)
def test_throttle_db_path_rejects_protected_dbs_and_uris(bad_path: str):
    with pytest.raises((ValidationError, ValueError)):
        Settings(
            _env_file=None,
            ENVIRONMENT="development",
            AUTH_THROTTLE_DB_PATH=bad_path,
        )


def test_throttle_db_rejects_temp_dir_in_production():
    prod_temp_path = str(Path(tempfile.gettempdir()) / "prod_throttle.db")
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            ENVIRONMENT="production",
            SECRET_KEY="prod_jwt_alpha_9f8e7d6c5b4a3210_Zx9Qp2Lm8Vw4",
            CREDENTIAL_SIGNING_KEY="prod_cred_beta_1a2b3c4d5e6f7089_Ky7Mn3Rt6Hs5",
            AUTH_THROTTLE_DB_PATH=prod_temp_path,
        )


def test_default_throttle_db_path_is_persistent_and_non_public():
    dev = Settings(_env_file=None, ENVIRONMENT="development")
    resolved = Path(dev.resolved_auth_throttle_db_path)
    assert resolved == (BACKEND_DIR / ".runtime" / "auth_throttle.db").resolve()
    assert not str(resolved).lower().startswith(str(Path(tempfile.gettempdir()).resolve()).lower())

    gitignore_text = (BACKEND_DIR.parent / ".gitignore").read_text(encoding="utf-8")
    for pattern in ("*.db-wal", "*.db-shm", ".runtime/", ".auth_throttle.db*"):
        assert pattern in gitignore_text


def test_live_throttle_db_not_created_by_tests():
    # D15: live backend instances legitimately maintain .runtime/auth_throttle.db;
    # verify that the test suite's throttle store is isolated to a temp path and
    # test operations never create or mutate the live .runtime throttle DB.
    live_runtime_db = (BACKEND_DIR / ".runtime" / "auth_throttle.db").resolve()
    configured = Path(settings.resolved_auth_throttle_db_path).resolve()
    assert configured != live_runtime_db
    assert str(configured).lower().startswith(str(Path(tempfile.gettempdir()).resolve()).lower())

    pre_stat = live_runtime_db.stat() if live_runtime_db.exists() else None
    rate_limit_service.begin_login_attempt("198.51.100.77", "isolation-probe@example.com")
    rate_limit_service.reset_login_throttle_state()
    post_stat = live_runtime_db.stat() if live_runtime_db.exists() else None
    if pre_stat is None:
        assert post_stat is None
    else:
        assert post_stat is not None
        assert (post_stat.st_mtime_ns, post_stat.st_size) == (pre_stat.st_mtime_ns, pre_stat.st_size)
    assert not (BACKEND_DIR / ".auth_throttle.db").exists()


# ============================================================================
# SCOPE B — SQLITE ATOMICITY, EVICTION & FAIL-CLOSED 503
# ============================================================================


def test_concurrent_login_attempts_cannot_bypass_limit_via_toctou(tmp_path, monkeypatch):
    throttle_db = tmp_path / "concurrent_throttle.db"
    monkeypatch.setattr(settings, "AUTH_THROTTLE_DB_PATH", str(throttle_db))

    def try_slot(_idx: int) -> bool:
        allowed, _ = rate_limit_service.begin_login_attempt(
            "198.51.100.33", "burst@example.com"
        )
        return allowed

    with ThreadPoolExecutor(max_workers=10) as pool:
        results = list(pool.map(try_slot, range(12)))

    assert results.count(True) == rate_limit_service.MAX_LOGIN_FAILURES_PER_PAIR
    assert results.count(False) == 12 - rate_limit_service.MAX_LOGIN_FAILURES_PER_PAIR


def test_shared_campus_nat_legitimate_logins_do_not_exhaust_ip_limit(client, db_session, monkeypatch):
    monkeypatch.setattr(settings, "TRUST_PROXY_HEADERS", True)
    monkeypatch.setattr(settings, "TRUSTED_PROXY_IPS", "testclient,127.0.0.1")
    nat_headers = {"X-Forwarded-For": "203.0.113.100"}

    # Create 25 distinct student accounts behind same campus NAT and log them all in
    for idx in range(25):
        email = f"nat_student_{idx}@campus.edu"
        _create_user(db_session, email=email, password="StrongPass!2026")
        res = client.post(
            "/auth/login",
            json={"email": email, "password": "StrongPass!2026"},
            headers=nat_headers,
        )
        assert res.status_code == 200


def test_row_cap_evicts_unlocked_noise_without_dropping_active_lockout(tmp_path, monkeypatch):
    throttle_db = tmp_path / "eviction_throttle.db"
    monkeypatch.setattr(settings, "AUTH_THROTTLE_DB_PATH", str(throttle_db))
    monkeypatch.setattr(rate_limit_service, "MAX_THROTTLE_ROWS", 10)
    monkeypatch.setattr(rate_limit_service, "HARD_MAX_THROTTLE_ROWS", 25)

    t0 = time.time()
    # 1. Create an actively locked pair + IP record (updated earliest at t0)
    for idx in range(rate_limit_service.MAX_LOGIN_FAILURES_PER_PAIR):
        allowed, _ = rate_limit_service.begin_login_attempt(
            "198.51.100.5", "locked_attacker@example.com", now_ts=t0 + idx * 0.01
        )
        assert allowed is True
    assert rate_limit_service.is_login_throttled(
        "198.51.100.5", "locked_attacker@example.com", now_ts=t0 + 1
    ) is True

    # 2. Flood 20 distinct unlocked noise IPs/emails after t0 (exceeding MAX_THROTTLE_ROWS=10)
    for idx in range(20):
        allowed, _ = rate_limit_service.begin_login_attempt(
            f"198.51.101.{idx + 1}", f"noise_{idx}@example.com", now_ts=t0 + 2 + idx * 0.01
        )
        assert allowed is True

    # 3. Verify the oldest active locked record was NEVER prematurely evicted
    assert rate_limit_service.is_login_throttled(
        "198.51.100.5", "locked_attacker@example.com", now_ts=t0 + 5
    ) is True


def test_sqlite_failure_fails_closed_with_503_never_500_or_bypass(client, db_session, monkeypatch):
    _create_user(db_session, email="failclosed@example.com")

    def broken_connect(*args, **kwargs):
        raise sqlite3.OperationalError("database or disk is full")

    monkeypatch.setattr(rate_limit_service.sqlite3, "connect", broken_connect)
    monkeypatch.setattr(rate_limit_service, "_INITIALIZED_DB_PATHS", set())

    res = client.post(
        "/auth/login",
        json={"email": "failclosed@example.com", "password": "StrongPass!2026"},
    )
    assert res.status_code == 503
    assert res.headers.get("retry-after") == "60"
    assert "temporarily unavailable" in res.json()["detail"].lower()
    assert "disk is full" not in res.text


# ============================================================================
# SCOPE C — IP CANONICALIZATION, IPv6 PREFIX GROUPING & PROXY TRUST
# ============================================================================


def test_ip_canonicalization_unifies_variants_and_ipv6_prefix():
    assert rate_limit_service.canonicalize_client_ip("::ffff:198.51.100.1") == "198.51.100.1"
    assert rate_limit_service.canonicalize_client_ip("0:0:0:0:0:ffff:c633:6401") == "198.51.100.1"
    assert rate_limit_service.canonicalize_client_ip("2001:0db8:0000:0001::1") == "2001:db8:0:1::/64"
    assert rate_limit_service.canonicalize_client_ip("[2001:db8:0:1:dead:beef::99%eth0]") == "2001:db8:0:1::/64"
    assert rate_limit_service.canonicalize_client_ip("::1") == "::1"


def test_ipv6_prefix_rotation_and_ipv4_mapped_bypass_blocked(client, db_session, monkeypatch):
    _create_user(db_session, email="ipv6_victim@example.com")
    monkeypatch.setattr(settings, "TRUST_PROXY_HEADERS", True)
    monkeypatch.setattr(settings, "TRUSTED_PROXY_IPS", "testclient,127.0.0.1")

    # 5 failures rotating IPv6 host bits within same /64 allocation
    v6_rotations = [
        "2001:0db8:0001:0002::1",
        "2001:db8:1:2::2",
        "2001:db8:1:2:aaaa::3",
        "2001:db8:1:2:bbbb::4",
        "[2001:db8:1:2::5]",
    ]
    for ip_str in v6_rotations:
        res = client.post(
            "/auth/login",
            json={"email": "ipv6_victim@example.com", "password": "WrongPassword!"},
            headers={"X-Forwarded-For": ip_str},
        )
        assert res.status_code == 401

    # 6th attempt from another address in same /64 is throttled (429)
    blocked = client.post(
        "/auth/login",
        json={"email": "ipv6_victim@example.com", "password": "StrongPass!2026"},
        headers={"X-Forwarded-For": "2001:db8:1:2:ffff::99"},
    )
    assert blocked.status_code == 429

    # Legitimate user from distinct /64 allocation still logs in cleanly (200)
    other_net_ok = client.post(
        "/auth/login",
        json={"email": "ipv6_victim@example.com", "password": "StrongPass!2026"},
        headers={"X-Forwarded-For": "2001:db8:9999:1::1"},
    )
    assert other_net_ok.status_code == 200

    # IPv4-mapped IPv6 mixes share exact IPv4 bucket
    _create_user(db_session, email="v4map@example.com")
    for idx in range(4):
        assert client.post(
            "/auth/login",
            json={"email": "v4map@example.com", "password": "Wrong!"},
            headers={"X-Forwarded-For": "198.51.100.40"},
        ).status_code == 401
    assert client.post(
        "/auth/login",
        json={"email": "v4map@example.com", "password": "Wrong!"},
        headers={"X-Forwarded-For": "::ffff:198.51.100.40"},
    ).status_code == 401
    assert client.post(
        "/auth/login",
        json={"email": "v4map@example.com", "password": "StrongPass!2026"},
        headers={"X-Forwarded-For": "198.51.100.40"},
    ).status_code == 429


def test_rightmost_untrusted_proxy_ip_extraction_stops_leftmost_spoofing(monkeypatch):
    def fake_req(peer: str, xff: str | None = None):
        headers = {"x-forwarded-for": xff} if xff is not None else {}
        return SimpleNamespace(client=SimpleNamespace(host=peer), headers=headers)

    # Default: TRUST_PROXY_HEADERS=False ignores X-Forwarded-For
    monkeypatch.setattr(settings, "TRUST_PROXY_HEADERS", False)
    assert rate_limit_service.extract_client_ip(fake_req("198.51.100.20", "1.2.3.4")) == "198.51.100.20"

    # Enabled, but peer is NOT a trusted proxy -> XFF still ignored
    monkeypatch.setattr(settings, "TRUST_PROXY_HEADERS", True)
    monkeypatch.setattr(settings, "TRUSTED_PROXY_IPS", "127.0.0.1,10.0.0.0/8")
    assert rate_limit_service.extract_client_ip(fake_req("198.51.100.20", "1.2.3.4")) == "198.51.100.20"

    # Trusted proxy peer -> ignores client-spoofed leftmost IP and uses rightmost untrusted IP
    assert (
        rate_limit_service.extract_client_ip(fake_req("127.0.0.1", "9.9.9.9, 198.51.100.77, 10.0.1.5"))
        == "198.51.100.77"
    )


# ============================================================================
# SCOPE D — UNICODE NFKC, 72-BYTE BOUNDARY & LEGACY COMPATIBILITY
# ============================================================================


def test_password_policy_unicode_nfkc_whitespace_and_72_byte_boundary(client, db_session):
    bad_unicode = [
        "\u3000\u00a0\u3000\u00a0\u3000\u00a0\u3000\u00a0",  # 8 Unicode whitespace chars
        "ｐａｓｓｗｏｒｄ",  # Fullwidth NFKC -> "password"
        "Ｐａｓｓｗｏｒｄ１２３",  # Fullwidth NFKC -> "password123"
        "A" * 73,  # 73 UTF-8 bytes -> rejected cleanly
        "अ" * 25,  # 25 chars * 3 bytes = 75 UTF-8 bytes -> rejected cleanly
    ]

    for idx, pw in enumerate(bad_unicode):
        res_stu = client.post(
            "/auth/signup",
            json={
                "email": f"u_stu_{idx}@example.com",
                "password": pw,
                "full_name": "Unicode Tester",
                "university_registration_number": f"REG-U-{idx}",
                "college_code": "CAMPUS-2026",
                "consent_given": True,
            },
        )
        assert res_stu.status_code == 422, f"Expected 422 for student signup password {pw!r}"

        res_hr = client.post(
            "/recruitment/hr-signup",
            json={
                "name": "Unicode HR",
                "email": f"u_hr_{idx}@corp.example",
                "password": pw,
                "company_name": "Corp Example",
            },
        )
        assert res_hr.status_code == 422, f"Expected 422 for HR signup password {pw!r}"

    # Exact 72-byte boundaries succeed
    for idx, good_pw in enumerate(("B" * 72, "अ" * 24)):
        res_ok = client.post(
            "/auth/signup",
            json={
                "email": f"ok72_{idx}@example.com",
                "password": good_pw,
                "full_name": "Boundary Tester",
                "university_registration_number": f"REG-72B-{idx}",
                "college_code": "CAMPUS-2026",
                "consent_given": True,
            },
        )
        assert res_ok.status_code == 201


def test_legacy_pre_sec014a_credentials_remain_valid_for_login(client, db_session):
    legacy_long_pw = "LegacyUserSecret_" + ("z" * 70)  # 87 bytes created under prior [:72] truncation
    legacy_hash = bcrypt.hashpw(
        legacy_long_pw.encode("utf-8")[:72], bcrypt.gensalt()
    ).decode("utf-8")
    user = User(
        email="legacy_long@example.com",
        hashed_password=legacy_hash,
        full_name="Legacy Long Password User",
        role="student",
        college_id=1,
        consent_given=True,
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()

    res = client.post(
        "/auth/login",
        json={"email": "legacy_long@example.com", "password": legacy_long_pw},
    )
    assert res.status_code == 200
    assert "access_token" in res.json()
