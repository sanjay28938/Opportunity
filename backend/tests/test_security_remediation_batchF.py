"""Batch F (D4, D5, D12) regression tests:
- D4 (M-SEC-03): Server-derived completion semantics, reference-solution gating,
  reflection day progress, adaptive tier server-side evidence.
- D5 (M-SEC-08/M-SEC-19): 15-min default access TTL, rotating refresh tokens,
  replay-detection family revocation, sibling-device isolation, logout & password change.
- D12: Single-use hashed password-reset tokens, enumeration safety, throttling,
  and full session invalidation on confirmation.
"""

from datetime import datetime, timedelta, timezone
import hashlib
from pathlib import Path

from sqlalchemy import select

from app.config import Settings, settings
from app.models.auth_security import PasswordResetToken, RefreshToken
from app.models.curriculum import (
    Concept,
    CurriculumDay,
    CurriculumWeek,
    DayTask,
    QuickCheckQuestion,
    StudentConceptProgress,
    StudentDayProgress,
    StudentTaskAttempt,
)
from app.models.plan import Plan, PlanStep
from app.models.understanding import ConceptUnderstandingRecord, UnderstandingAttemptHistory
from app.models.college import College
from app.models.user import User
from app.services import activity_service, auth_service, curriculum_service, email_service, rate_limit_service


def _signup_and_login(client, db_session, email: str, password: str = "StrongPass!2026"):
    res = client.post(
        "/auth/signup",
        json={
            "email": email,
            "password": password,
            "full_name": "Batch F Student",
            "university_registration_number": f"REG-{abs(hash(email)) % 1000000:06d}",
            "college_code": "CAMPUS-2026",
            "consent_given": True,
        },
    )
    assert res.status_code == 201, res.text
    user_id = res.json()["id"]
    user = db_session.get(User, user_id)
    user.admission_status = "APPROVED"
    user.college_id = 1
    db_session.commit()
    login_res = client.post("/auth/login", json={"email": email, "password": password})
    assert login_res.status_code == 200, login_res.text
    return user_id, login_res.json()


# ---------------------------------------------------------------------------
# D5: Rotating Refresh Tokens & Replay Protection
# ---------------------------------------------------------------------------


def test_d5_refresh_token_rotation_replay_and_sibling_isolation(client, db_session):
    user_id, login1 = _signup_and_login(client, db_session, "d5_rot@example.com")
    assert login1["expires_in"] == settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    # Code default for D5 is 15 min; live .env override (1440) is flagged for D1/D5 deployment window.
    assert Settings(_env_file=None, ENVIRONMENT="test").ACCESS_TOKEN_EXPIRE_MINUTES == 15
    rt1 = login1["refresh_token"]
    assert rt1 and len(rt1) >= 40

    # DB stores SHA-256 hash only, never raw token
    stored = db_session.execute(
        select(RefreshToken).where(RefreshToken.user_id == user_id)
    ).scalars().all()
    assert len(stored) == 1
    assert stored[0].token_hash == hashlib.sha256(rt1.encode("utf-8")).hexdigest()
    assert stored[0].token_hash != rt1

    # Sibling device logs in (distinct family)
    login2 = client.post("/auth/login", json={"email": "d5_rot@example.com", "password": "StrongPass!2026"}).json()
    rt_sibling = login2["refresh_token"]
    assert rt_sibling != rt1

    # Rotate rt1 -> rt2
    rot_res = client.post("/auth/refresh", json={"refresh_token": rt1})
    assert rot_res.status_code == 200
    rt2 = rot_res.json()["refresh_token"]
    assert rt2 != rt1
    assert rot_res.json()["access_token"]

    # Replay of rt1 -> 401 AND revokes entire family (so rt2 also becomes invalid)
    replay_res = client.post("/auth/refresh", json={"refresh_token": rt1})
    assert replay_res.status_code == 401
    victim_res = client.post("/auth/refresh", json={"refresh_token": rt2})
    assert victim_res.status_code == 401

    # Sibling session family remains intact and usable
    sib_res = client.post("/auth/refresh", json={"refresh_token": rt_sibling})
    assert sib_res.status_code == 200
    rt_sibling_2 = sib_res.json()["refresh_token"]

    # Logout with all_sessions=True revokes remaining sibling family and access token
    logout_res = client.post(
        "/auth/logout",
        json={"refresh_token": rt_sibling_2, "all_sessions": True},
        headers={"Authorization": f"Bearer {sib_res.json()['access_token']}"},
    )
    assert logout_res.status_code == 200
    assert client.post("/auth/refresh", json={"refresh_token": rt_sibling_2}).status_code == 401
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {sib_res.json()['access_token']}"}).status_code == 401


def test_d5_change_password_revokes_prior_refresh_families(client, db_session):
    _uid, login_res = _signup_and_login(client, db_session, "d5_pwchg@example.com")
    old_access = login_res["access_token"]
    old_refresh = login_res["refresh_token"]

    chg = client.post(
        "/auth/change-password",
        json={"current_password": "StrongPass!2026", "new_password": "NewStrongPass!2026"},
        headers={"Authorization": f"Bearer {old_access}"},
    )
    assert chg.status_code == 200
    new_access = chg.json()["access_token"]
    new_refresh = chg.json()["refresh_token"]
    assert new_refresh and new_refresh != old_refresh

    # Old access & old refresh fail; new access & new refresh work
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {old_access}"}).status_code == 401
    assert client.post("/auth/refresh", json={"refresh_token": old_refresh}).status_code == 401
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {new_access}"}).status_code == 200
    assert client.post("/auth/refresh", json={"refresh_token": new_refresh}).status_code == 200


# ---------------------------------------------------------------------------
# D12: Password Reset Flow
# ---------------------------------------------------------------------------


def test_d12_password_reset_enumeration_safe_single_use_and_revocation(client, db_session):
    uid, login_res = _signup_and_login(client, db_session, "d12_user@example.com")
    old_access = login_res["access_token"]
    old_refresh = login_res["refresh_token"]

    # Unknown email returns same 200 shape with no reset_token
    unknown = client.post("/auth/password-reset/request", json={"email": "nobody_here@example.com"})
    assert unknown.status_code == 200
    assert unknown.json()["reset_token"] is None

    # Inactive user also produces no token and identical message
    inactive = User(
        email="inactive_d12@example.com",
        full_name="Inactive",
        hashed_password=auth_service.hash_password("StrongPass!2026"),
        role="student",
        college_id=1,
        is_active=False,
    )
    db_session.add(inactive)
    db_session.commit()
    inact_res = client.post("/auth/password-reset/request", json={"email": "inactive_d12@example.com"})
    assert inact_res.status_code == 200
    assert inact_res.json()["detail"] == unknown.json()["detail"]
    assert inact_res.json()["reset_token"] is None

    # Valid active user receives token in test env; stored hashed only
    req_res = client.post("/auth/password-reset/request", json={"email": "d12_user@example.com"})
    assert req_res.status_code == 200
    assert req_res.json()["detail"] == unknown.json()["detail"]
    raw_token = req_res.json()["reset_token"]
    assert raw_token and len(raw_token) >= 40

    token_row = db_session.execute(
        select(PasswordResetToken).where(PasswordResetToken.user_id == uid)
    ).scalar_one()
    assert token_row.token_hash == hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
    assert token_row.token_hash != raw_token

    # Weak password rejected without consuming token
    weak_confirm = client.post(
        "/auth/password-reset/confirm",
        json={"token": raw_token, "new_password": "password"},
    )
    assert weak_confirm.status_code == 400
    db_session.refresh(token_row)
    assert token_row.used_at is None

    # Valid confirm updates password and invalidates all prior sessions
    ok_confirm = client.post(
        "/auth/password-reset/confirm",
        json={"token": raw_token, "new_password": "ResetStrongPass!2026"},
    )
    assert ok_confirm.status_code == 200

    assert client.get("/auth/me", headers={"Authorization": f"Bearer {old_access}"}).status_code == 401
    assert client.post("/auth/refresh", json={"refresh_token": old_refresh}).status_code == 401

    # Single-use: replaying the same reset token fails
    reuse = client.post(
        "/auth/password-reset/confirm",
        json={"token": raw_token, "new_password": "AnotherStrongPass!2026"},
    )
    assert reuse.status_code == 400

    # Expired token fails
    expired_raw = client.post("/auth/password-reset/request", json={"email": "d12_user@example.com"}).json()["reset_token"]
    exp_row = db_session.execute(
        select(PasswordResetToken).where(
            PasswordResetToken.token_hash == hashlib.sha256(expired_raw.encode("utf-8")).hexdigest()
        )
    ).scalar_one()
    exp_row.expires_at = datetime.now(timezone.utc) - timedelta(minutes=5)
    db_session.commit()
    assert client.post(
        "/auth/password-reset/confirm",
        json={"token": expired_raw, "new_password": "ExpiredTryStrong!2026"},
    ).status_code == 400

    # New password works for login
    relogin = client.post("/auth/login", json={"email": "d12_user@example.com", "password": "ResetStrongPass!2026"})
    assert relogin.status_code == 200


# ---------------------------------------------------------------------------
# D4 (M-SEC-03): Authoritative Server-Side Completion Semantics
# ---------------------------------------------------------------------------


def _seed_day_for_d4(db_session):
    week = CurriculumWeek(domain_id=1, week_number=1, title="W1", goal="Goal", status="published")
    db_session.add(week)
    db_session.flush()
    day = CurriculumDay(week_id=week.id, day_number=1, title="Day 1", goal="Goal", status="published")
    db_session.add(day)
    db_session.flush()
    c_with_qc = Concept(
        id="d4_c_qc",
        day_id=day.id,
        order_index=1,
        title="Concept With QC",
        estimated_minutes=10,
        status="published",
    )
    c_no_qc = Concept(
        id="d4_c_noqc",
        day_id=day.id,
        order_index=2,
        title="Concept Without QC",
        estimated_minutes=5,
        status="published",
    )
    db_session.add_all([c_with_qc, c_no_qc])
    db_session.flush()
    q1 = QuickCheckQuestion(
        concept_id=c_with_qc.id,
        question="Q1?",
        options=["A", "B", "C", "D"],
        correct_option_index=1,
        explanation="B is right",
        order_index=1,
    )
    q2 = QuickCheckQuestion(
        concept_id=c_with_qc.id,
        question="Q2?",
        options=["A", "B", "C", "D"],
        correct_option_index=2,
        explanation="C is right",
        order_index=2,
    )
    task = DayTask(
        day_id=day.id,
        task_key="d4_task_1",
        task_type="write_code",
        title="Write Code",
        statement="Print hello",
        requires_concepts=[c_with_qc.id],
        verification_criteria="Prints hello",
        reference_solution="print('hello')",
        starter_code="print('')",
        expected_output="hello",
        order_index=1,
    )
    db_session.add_all([q1, q2, task])
    db_session.commit()
    return day, c_with_qc, c_no_qc, [q1, q2], task


def test_d4_server_derived_completion_gates_and_solution_reveal(client, db_session):
    uid, login_res = _signup_and_login(client, db_session, "d4_student@example.com")
    headers = {"Authorization": f"Bearer {login_res['access_token']}"}
    day, c_qc, c_no_qc, [q1, q2], task = _seed_day_for_d4(db_session)

    # 1. Concept WITH quick checks cannot be marked completed without passing evidence
    res_forged = client.post(f"/curriculum/concepts/{c_qc.id}/complete", headers=headers)
    assert res_forged.status_code == 409
    assert db_session.execute(
        select(StudentConceptProgress).where(
            StudentConceptProgress.user_id == uid, StudentConceptProgress.concept_id == c_qc.id
        )
    ).scalar_one_or_none() is None

    # 2. Concept WITHOUT quick checks can be marked reviewed-complete
    res_no_qc = client.post(f"/curriculum/concepts/{c_no_qc.id}/complete", headers=headers)
    assert res_no_qc.status_code == 200
    assert res_no_qc.json()["status"] == "completed"

    # 3. Submitting ungraded task attempt does NOT set self_check_passed or reveal solution
    att = client.post(
        f"/curriculum/tasks/{task.id}/attempt",
        json={"attempt_text": "print('attempt')"},
        headers=headers,
    )
    assert att.status_code == 200
    assert att.json()["is_submitted"] is True
    assert att.json()["self_check_passed"] is False
    assert att.json()["reference_solution"] is None

    # 4. Submitting reflection before c_qc is passed keeps day in_progress (never fabricates completed)
    refl1 = client.post(
        f"/curriculum/days/{day.id}/reflection",
        json={"what_learned": "Learned variables", "what_confused": "Nothing major"},
        headers=headers,
    )
    assert refl1.status_code == 200
    day_prog = db_session.execute(
        select(StudentDayProgress).where(StudentDayProgress.user_id == uid, StudentDayProgress.day_id == day.id)
    ).scalar_one()
    assert day_prog.status == "in_progress"
    assert day_prog.concepts_completed is False

    # 5. Pass both quick checks -> concept completes; then reflection marks day completed
    assert client.post(
        f"/curriculum/quick-checks/{q1.id}/answer",
        json={"question_id": q1.id, "selected_option_index": 1},
        headers=headers,
    ).json()["is_correct"] is True
    assert client.post(
        f"/curriculum/quick-checks/{q2.id}/answer",
        json={"question_id": q2.id, "selected_option_index": 2},
        headers=headers,
    ).json()["is_correct"] is True
    assert client.post(f"/curriculum/concepts/{c_qc.id}/complete", headers=headers).status_code == 200

    refl2 = client.post(
        f"/curriculum/days/{day.id}/reflection",
        json={"what_learned": "Completed all checks", "what_confused": "All clear now"},
        headers=headers,
    )
    assert refl2.status_code == 200
    db_session.refresh(day_prog)
    assert day_prog.status == "completed"

    # 6. Adaptive tier ignores forged client latest_score=0.99 when no server history exists (test on c_no_qc)
    prof_forged = ConceptUnderstandingRecord(user_id=uid, concept_id=c_no_qc.id, active_pedagogy_tier="beginner")
    db_session.add(prof_forged)
    db_session.commit()
    tier_forged = client.post(
        "/api/adaptive/evaluate-tier",
        json={"user_id": uid, "concept_id": c_no_qc.id, "latest_score": 0.99, "detected_misconceptions": []},
        headers=headers,
    )
    assert tier_forged.status_code == 200
    assert tier_forged.json()["active_tier"] == "beginner"
    assert tier_forged.json()["direction"] == "maintained"

    # With 2 genuine server-recorded passing quick checks on c_qc, tier promotes server-side
    prof_real = ConceptUnderstandingRecord(user_id=uid, concept_id=c_qc.id, active_pedagogy_tier="beginner")
    db_session.add(prof_real)
    db_session.commit()
    tier_real = client.post(
        "/api/adaptive/evaluate-tier",
        json={"user_id": uid, "concept_id": c_qc.id, "latest_score": 0.1, "detected_misconceptions": []},
        headers=headers,
    )
    assert tier_real.status_code == 200
    assert tier_real.json()["active_tier"] == "intermediate"
    assert tier_real.json()["direction"] == "promoted"


def test_d4_activity_service_only_completes_with_server_evidence(db_session):
    user = User(
        email="d4_act@example.com",
        full_name="Activity Student",
        hashed_password=auth_service.hash_password("StrongPass!2026"),
        role="student",
        college_id=1,
        is_active=True,
    )
    db_session.add(user)
    db_session.flush()
    plan = Plan(user_id=user.id, target_role="Java Developer", result_json={})
    db_session.add(plan)
    db_session.flush()
    step = PlanStep(
        plan_id=plan.id,
        phase_name="Phase 1",
        title="Step 1",
        step_type="learn",
        description="Learn",
        estimated_hours=4,
        order_index=1,
        is_done=False,
    )
    db_session.add(step)
    db_session.commit()

    res = activity_service.record_step_activity(
        db_session,
        user_id=user.id,
        plan_step_id=step.id,
        activity_type="note",
        submission_content="just draft text without curriculum evidence",
    )
    assert res.step_is_done is False
    db_session.refresh(step)
    assert step.is_done is False


def test_d12_mock_email_transport_delivery_failure_and_prod_token_suppression(
    client, db_session, monkeypatch
):
    email_service.clear_mock_email_outbox()
    _uid, _login = _signup_and_login(client, db_session, "d12_mail@example.com")

    # 1. Mock email transport captures reset URL without leaking token in prod responses
    monkeypatch.setattr(settings, "EMAIL_TRANSPORT", "mock")
    req_ok = client.post("/auth/password-reset/request", json={"email": "d12_mail@example.com"})
    assert req_ok.status_code == 200
    outbox = email_service.get_mock_email_outbox()
    assert len(outbox) == 1
    assert outbox[0].to_email == "d12_mail@example.com"
    assert "/reset-password?token=" in (outbox[0].reset_url or "")

    # 2. In production/staging, reset_token echo is strictly suppressed even if dev flag is set
    monkeypatch.setattr(settings, "ENVIRONMENT", "production")
    monkeypatch.setattr(settings, "PASSWORD_RESET_EXPOSE_TOKEN_IN_DEV", True)
    monkeypatch.setattr(
        rate_limit_service,
        "_get_db_path",
        lambda: Path(settings.AUTH_THROTTLE_DB_PATH),
    )
    assert email_service.is_token_response_echo_allowed() is False
    prod_req = client.post("/auth/password-reset/request", json={"email": "d12_mail@example.com"})
    assert prod_req.status_code == 200
    assert prod_req.json()["reset_token"] is None

    # 3. Email transport failure (disabled / SMTP error) still returns generic 200 (no enumeration)
    monkeypatch.setattr(settings, "ENVIRONMENT", "test")
    monkeypatch.setattr(settings, "EMAIL_TRANSPORT", "disabled")
    fail_known = client.post("/auth/password-reset/request", json={"email": "d12_mail@example.com"})
    fail_unknown = client.post("/auth/password-reset/request", json={"email": "nobody_fail@example.com"})
    assert fail_known.status_code == 200
    assert fail_unknown.status_code == 200
    assert fail_known.json()["detail"] == fail_unknown.json()["detail"]
    email_service.clear_mock_email_outbox()


def test_d5_expired_access_token_rejected_and_refreshed_preserving_college_isolation(
    client, db_session
):
    c2 = College(id=99, name="Sibling College", city="Pune", college_code="SIB-2026", status="active")
    db_session.add(c2)
    ca1 = User(
        email="ca1_d5@example.com",
        full_name="College 1 Admin",
        hashed_password=auth_service.hash_password("StrongAdmin!2026"),
        role="college_admin",
        college_id=1,
        is_active=True,
    )
    stu2 = User(
        email="stu2_d5@example.com",
        full_name="College 2 Student",
        hashed_password=auth_service.hash_password("StrongPass!2026"),
        role="student",
        college_id=99,
        is_active=True,
    )
    db_session.add_all([c2, ca1, stu2])
    db_session.commit()

    # Expired access token is rejected (401)
    expired_access = auth_service.create_access_token(
        subject=ca1.id,
        expires_delta=timedelta(minutes=-5),
        token_version=auth_service.get_user_token_version(db_session, ca1.id),
    )
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {expired_access}"}).status_code == 401

    # Login + refresh keeps role & college_id isolation intact
    login_ca1 = client.post(
        "/auth/login",
        json={"email": "ca1_d5@example.com", "password": "StrongAdmin!2026"},
    )
    assert login_ca1.status_code == 200
    rot = client.post("/auth/refresh", json={"refresh_token": login_ca1.json()["refresh_token"]})
    assert rot.status_code == 200
    fresh_access = rot.json()["access_token"]
    assert rot.json()["role"] == "college_admin"
    assert rot.json()["college_id"] == 1

    # Refreshed college_admin (college 1) cannot access head_admin endpoints or college 99 students
    assert client.get("/admin/colleges", headers={"Authorization": f"Bearer {fresh_access}"}).status_code == 403
    assert client.get("/college-admin/cohorts", headers={"Authorization": f"Bearer {fresh_access}"}).status_code == 200
    assert client.get("/college-admin/my-college", headers={"Authorization": f"Bearer {fresh_access}"}).status_code == 200
    cross = client.post(
        "/api/adaptive/evaluate-tier",
        json={"user_id": stu2.id, "concept_id": "any_c", "detected_misconceptions": []},
        headers={"Authorization": f"Bearer {fresh_access}"},
    )
    assert cross.status_code == 403

