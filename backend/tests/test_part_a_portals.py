import pytest
from app.models.college import College
from app.models.user import User
from app.models.profile import Profile
from app.models.plan import Plan
from app.models.checkpoint import CheckpointAttempt
from app.models.audit_log import AuditLog
from app.services.auth_service import hash_password


def create_user_helper(db_session, email: str, role: str, college_id: int | None = None, must_change: bool = False, is_active: bool = True) -> User:
    user = User(
        email=email,
        hashed_password=hash_password("SecretPassword123!"),
        full_name=f"{role.capitalize()} Test User",
        role=role,
        college_id=college_id,
        consent_given=True,
        must_change_password=must_change,
        is_active=is_active,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def get_auth_headers(client, email: str, password: str = "SecretPassword123!") -> dict:
    res = client.post("/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, f"Login failed for {email}: {res.text}"
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


# =====================================================================
# 1. COLLEGE MANAGEMENT & AUDIT LOGGING
# =====================================================================

def test_head_admin_college_crud_lifecycle_and_audit(client, db_session):
    head_admin = create_user_helper(db_session, "head_admin_colleges@opportunity.internal", role="head_admin")
    h_headers = get_auth_headers(client, head_admin.email)

    # 1. Create college
    create_res = client.post(
        "/admin/colleges",
        json={"name": "Metropolitan Engineering Institute", "city": "Hyderabad", "college_code": "MEI-2026"},
        headers=h_headers,
    )
    assert create_res.status_code == 201
    college_data = create_res.json()
    college_id = college_data["id"]
    assert college_data["name"] == "Metropolitan Engineering Institute"
    assert college_data["status"] == "active"

    # 2. Edit college
    edit_res = client.patch(
        f"/admin/colleges/{college_id}",
        json={"name": "Metropolitan University of Technology", "city": "Secunderabad"},
        headers=h_headers,
    )
    assert edit_res.status_code == 200
    assert edit_res.json()["name"] == "Metropolitan University of Technology"
    assert edit_res.json()["city"] == "Secunderabad"

    # 3. Regenerate invite code
    regen_res = client.post(f"/admin/colleges/{college_id}/regenerate-code", headers=h_headers)
    assert regen_res.status_code == 200
    new_code = regen_res.json()["college_code"]
    assert new_code != "MEI-2026"
    assert new_code.startswith("MUT-") or len(new_code) >= 6

    # 4. Deactivate college
    deact_res = client.patch(
        f"/admin/colleges/{college_id}/status",
        json={"status": "inactive"},
        headers=h_headers,
    )
    assert deact_res.status_code == 200
    assert deact_res.json()["status"] == "inactive"

    # Reactivate college
    react_res = client.patch(
        f"/admin/colleges/{college_id}/status",
        json={"status": "active"},
        headers=h_headers,
    )
    assert react_res.status_code == 200
    assert react_res.json()["status"] == "active"

    # 5. Verify Audit Logs were created for these actions
    audit_res = client.get("/admin/audit-logs?page=1&page_size=50", headers=h_headers)
    assert audit_res.status_code == 200
    audit_data = audit_res.json()
    actions = [log["action"] for log in audit_data["items"]]
    assert "college_create" in actions
    assert "college_edit" in actions
    assert "college_code_regenerate" in actions
    assert "college_deactivate" in actions
    assert "college_reactivate" in actions


# =====================================================================
# 2. COLLEGE ADMIN PROVISIONING & TEMPORARY PASSWORD GATE
# =====================================================================

def test_college_admin_provisioning_and_forced_password_gate(client, db_session):
    head_admin = create_user_helper(db_session, "head_admin_prov@opportunity.internal", role="head_admin")
    h_headers = get_auth_headers(client, head_admin.email)

    # Provision college admin
    prov_res = client.post(
        "/admin/colleges/1/admins",
        json={"email": "dean_tech@demo.edu", "full_name": "Dean of Engineering"},
        headers=h_headers,
    )
    assert prov_res.status_code == 201
    prov_data = prov_res.json()
    temp_password = prov_data["temporary_password"]
    assert temp_password is not None
    assert prov_data["must_change_password"] is True
    admin_id = prov_data["id"]

    # Login with temporary password
    login_res = client.post("/auth/login", json={"email": "dean_tech@demo.edu", "password": temp_password})
    assert login_res.status_code == 200
    login_data = login_res.json()
    assert login_data["must_change_password"] is True
    admin_token = login_data["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # FORCED PASSWORD CHANGE GATE: Calling protected business endpoints must be blocked with 403
    prot_res = client.get("/college-admin/my-college", headers=admin_headers)
    assert prot_res.status_code == 403
    assert "Password change required" in prot_res.json()["detail"]

    # Calling /auth/me is allowed so UI can recognize user state
    me_res = client.get("/auth/me", headers=admin_headers)
    assert me_res.status_code == 200
    assert me_res.json()["must_change_password"] is True

    # User changes password via /auth/change-password
    chg_res = client.post(
        "/auth/change-password",
        json={"current_password": temp_password, "new_password": "PermanentSecurePass123!"},
        headers=admin_headers,
    )
    assert chg_res.status_code == 200
    assert chg_res.json()["status"] == "ok"

    # SEC-009: Password change invalidates previously issued JWTs (401)
    me_after = client.get("/auth/me", headers=admin_headers)
    assert me_after.status_code == 401

    # Re-authenticate with new password and verify must_change_password is now False
    reauth_res = client.post(
        "/auth/login",
        json={"email": "dean_tech@demo.edu", "password": "PermanentSecurePass123!"},
    )
    assert reauth_res.status_code == 200
    assert reauth_res.json()["must_change_password"] is False
    fresh_admin_headers = {"Authorization": f"Bearer {reauth_res.json()['access_token']}"}

    # Now protected endpoints are unblocked with fresh token
    prot_res2 = client.get("/college-admin/my-college", headers=fresh_admin_headers)
    assert prot_res2.status_code == 200
    assert prot_res2.json()["college"]["name"] == "Demo Institute of Technology"

    # Head admin resets college admin's password
    reset_res = client.post(f"/admin/colleges/admins/{admin_id}/reset-password", headers=h_headers)
    assert reset_res.status_code == 200
    new_temp_pass = reset_res.json()["temporary_password"]
    assert new_temp_pass != temp_password

    # Old password no longer works
    bad_login = client.post("/auth/login", json={"email": "dean_tech@demo.edu", "password": "PermanentSecurePass123!"})
    assert bad_login.status_code == 401

    # Login with new temp password succeeds and re-engages must_change_password
    new_login = client.post("/auth/login", json={"email": "dean_tech@demo.edu", "password": new_temp_pass})
    assert new_login.status_code == 200
    assert new_login.json()["must_change_password"] is True


# =====================================================================
# 3. ACCOUNT DEACTIVATION & ACCESS ENFORCEMENT
# =====================================================================

def test_deactivated_admin_cannot_login_or_call_api(client, db_session):
    head_admin = create_user_helper(db_session, "head_admin_deact@opportunity.internal", role="head_admin")
    h_headers = get_auth_headers(client, head_admin.email)

    admin_user = create_user_helper(db_session, "active_then_deact@demo.edu", role="college_admin", college_id=1)
    admin_headers = get_auth_headers(client, admin_user.email)

    # Active admin can query my-college
    res_ok = client.get("/college-admin/my-college", headers=admin_headers)
    assert res_ok.status_code == 200

    # Head admin deactivates account
    deact_res = client.patch(
        f"/admin/colleges/admins/{admin_user.id}/status",
        json={"is_active": False},
        headers=h_headers,
    )
    assert deact_res.status_code == 200
    assert deact_res.json()["is_active"] is False

    # Deactivated admin CANNOT login
    login_attempt = client.post("/auth/login", json={"email": admin_user.email, "password": "SecretPassword123!"})
    assert login_attempt.status_code == 403
    assert "deactivated" in login_attempt.json()["detail"].lower()

    # SEC-009: Deactivation invalidates existing JWT token immediately (401 Unauthorized)
    api_attempt = client.get("/college-admin/my-college", headers=admin_headers)
    assert api_attempt.status_code == 401
    assert "invalidated" in api_attempt.json()["detail"].lower()

    # Head admin reactivates account
    react_res = client.patch(
        f"/admin/colleges/admins/{admin_user.id}/status",
        json={"is_active": True},
        headers=h_headers,
    )
    assert react_res.status_code == 200
    assert react_res.json()["is_active"] is True

    # Login works again
    relogin = client.post("/auth/login", json={"email": admin_user.email, "password": "SecretPassword123!"})
    assert relogin.status_code == 200


# =====================================================================
# 4. STRICT COLLEGE ISOLATION & STUDENT DETAIL VIEW AUDITING
# =====================================================================

def test_college_isolation_and_audited_student_detail_view(client, db_session):
    # Setup College A and College B
    college_b = College(id=2, name="National Institute of Science", city="Mumbai", college_code="NIS-2026", status="active")
    db_session.add(college_b)
    db_session.commit()

    # Admin A belongs to College 1, Admin B belongs to College 2
    admin_a = create_user_helper(db_session, "admin_a@demo.edu", role="college_admin", college_id=1)
    admin_b = create_user_helper(db_session, "admin_b@nis.edu", role="college_admin", college_id=2)

    # Student A belongs to College 1, Student B belongs to College 2
    student_a = create_user_helper(db_session, "student_a@demo.edu", role="student", college_id=1)
    student_b = create_user_helper(db_session, "student_b@nis.edu", role="student", college_id=2)

    # Attach profile, plan & checkpoint attempt to Student A
    prof_a = Profile(
        user_id=student_a.id,
        college_name="Demo Institute of Technology",
        course="Computer Science",
        year_of_study=3,
        target_role="Full Stack Web Developer",
        hours_per_week=15,
        skills=["Python", "FastAPI"],
        interests=["Web Development"],
    )
    plan_a = Plan(
        user_id=student_a.id,
        target_role="Full Stack Web Developer",
        duration_months=3,
        roadmap_pattern="pattern_2",
        starting_level="beginner",
        checkpoint_schedule=[],
        result_json={"overview": "Test Plan"},
    )
    db_session.add_all([prof_a, plan_a])
    db_session.commit()
    db_session.refresh(plan_a)

    attempt_a = CheckpointAttempt(
        user_id=student_a.id,
        plan_id=plan_a.id,
        checkpoint_index=1,
        phase_name="Core Foundations",
        score=8,
        total_questions=10,
        percentage=80.0,
        passed=True,
    )
    db_session.add(attempt_a)
    db_session.commit()

    headers_a = get_auth_headers(client, admin_a.email)
    headers_b = get_auth_headers(client, admin_b.email)

    # 1. Admin A views Student A -> SUCCESS (200)
    view_res = client.get(f"/college-admin/students/{student_a.id}", headers=headers_a)
    assert view_res.status_code == 200
    detail = view_res.json()
    assert detail["student"]["id"] == student_a.id
    assert detail["student"]["email"] == student_a.email
    assert detail["profile"]["course"] == "Computer Science"
    assert len(detail["recent_checkpoint_attempts"]) == 1
    # Check rule 5: Admins never see question answer keys, only scores and aggregates
    assert "questions" not in detail["recent_checkpoint_attempts"][0]
    assert "answer_key" not in detail["recent_checkpoint_attempts"][0]
    assert detail["recent_checkpoint_attempts"][0]["percentage"] == 80.0

    # 2. ISOLATION CHECK: Admin A tries to view Student B from College 2 -> FORBIDDEN (403)
    cross_res = client.get(f"/college-admin/students/{student_b.id}", headers=headers_a)
    assert cross_res.status_code == 403
    assert "cannot access records belonging to another college" in cross_res.json()["detail"].lower()

    # 3. Student tries to view student detail -> FORBIDDEN (403)
    student_headers = get_auth_headers(client, student_a.email)
    student_call = client.get(f"/college-admin/students/{student_a.id}", headers=student_headers)
    assert student_call.status_code == 403

    # 4. Verify audit log entry for student_detail_view was recorded
    audit_entry = db_session.query(AuditLog).filter_by(
        action="student_detail_view",
        target_user_id=student_a.id,
    ).first()
    assert audit_entry is not None
    assert audit_entry.actor_user_id == admin_a.id
    assert audit_entry.actor_email == admin_a.email
    assert audit_entry.target_college_id == 1
    assert "student_email" in audit_entry.details_json
