from datetime import datetime, timezone, timedelta
import pytest
from app.models.college import College
from app.models.domain import Domain
from app.models.user import User
from app.models.profile import Profile
from app.models.plan import Plan
from app.models.cohort import CohortRequest, CohortCheckpoint
from app.models.notification import Notification
from app.models.audit_log import AuditLog
from app.services.auth_service import hash_password


def create_user_helper(
    db_session,
    email: str,
    role: str,
    college_id: int | None = None,
    must_change: bool = False,
    is_active: bool = True,
) -> User:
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
# 1. COHORT GROUPING & MINIMUM COHORT SIZE ENFORCEMENT
# =====================================================================

def test_cohort_grouping_and_min_size_blocking(client, db_session):
    # Setup College and College Admin
    college = College(id=10, name="St. Xavier Institute", city="Goa", college_code="SXI-2026", status="active")
    db_session.add(college)
    db_session.commit()

    admin = create_user_helper(db_session, "sxi_admin@sxi.edu", role="college_admin", college_id=10)
    admin_headers = get_auth_headers(client, admin.email)

    # Initially: 0 students enrolled
    res_empty = client.get("/college-admin/cohorts", headers=admin_headers)
    assert res_empty.status_code == 200
    data_empty = res_empty.json()
    assert data_empty["total_students"] == 0
    java_3m = next((i for i in data_empty["items"] if i["domain_id"] == 1 and i["duration_months"] == 3), None)
    assert java_3m is not None
    assert java_3m["student_count"] == 0
    assert java_3m["is_eligible"] is False

    # Enroll 3 students in Domain 1 (Java Developer), 3-month track
    for idx in range(1, 4):
        s = create_user_helper(db_session, f"student_sxi_{idx}@sxi.edu", role="student", college_id=10)
        p = Profile(
            user_id=s.id,
            college_name="St. Xavier Institute",
            course="B.Tech",
            year_of_study=3,
            target_role="Java Developer",
            domain_id=1,
            duration_months=3,
            hours_per_week=15,
            skills=["Java"],
            interests=["Enterprise"],
        )
        db_session.add(p)
    db_session.commit()

    # Query cohorts again: count=3, is_eligible=False (< 5 students)
    res_three = client.get("/college-admin/cohorts", headers=admin_headers)
    assert res_three.status_code == 200
    group_3 = next((i for i in res_three.json()["items"] if i["domain_id"] == 1 and i["duration_months"] == 3), None)
    assert group_3["student_count"] == 3
    assert group_3["is_eligible"] is False

    # Attempt to request program start with only 3 students -> BLOCKED with 400
    now = datetime.now(timezone.utc)
    block_req = client.post(
        "/college-admin/cohorts/request",
        json={
            "domain_id": 1,
            "duration_months": 3,
            "proposed_start_date": (now + timedelta(days=7)).isoformat(),
            "note": "Early launch request",
        },
        headers=admin_headers,
    )
    assert block_req.status_code == 400
    assert "Minimum cohort size of 5 students" in block_req.json()["detail"]

    # Now enroll 2 more students -> Total 5 students (eligible)
    for idx in range(4, 6):
        s = create_user_helper(db_session, f"student_sxi_{idx}@sxi.edu", role="student", college_id=10)
        p = Profile(
            user_id=s.id,
            college_name="St. Xavier Institute",
            course="B.Tech",
            year_of_study=3,
            target_role="Java Developer",
            domain_id=1,
            duration_months=3,
            hours_per_week=15,
            skills=["Java"],
            interests=["Enterprise"],
        )
        db_session.add(p)
    db_session.commit()

    # Check eligibility: is_eligible=True
    res_five = client.get("/college-admin/cohorts", headers=admin_headers)
    group_5 = next((i for i in res_five.json()["items"] if i["domain_id"] == 1 and i["duration_months"] == 3), None)
    assert group_5["student_count"] == 5
    assert group_5["is_eligible"] is True

    # Now request program start succeeds (201 Created)
    ok_req = client.post(
        "/college-admin/cohorts/request",
        json={
            "domain_id": 1,
            "duration_months": 3,
            "proposed_start_date": (now + timedelta(days=7)).isoformat(),
            "note": "Ready to launch Java Batch",
        },
        headers=admin_headers,
    )
    assert ok_req.status_code == 201
    created_cohort = ok_req.json()
    assert created_cohort["status"] == "requested"
    assert created_cohort["student_count"] == 5
    assert created_cohort["domain_id"] == 1


# =====================================================================
# 2. HEAD ADMIN APPROVAL FLOW & CHECKPOINT CALENDAR GENERATION
# =====================================================================

def test_cohort_request_to_approval_and_calendar_generation(client, db_session):
    # Setup College, College Admin, Head Admin
    college = College(id=11, name="Trinity Engineering", city="Pune", college_code="TEC-2026", status="active")
    db_session.add(college)
    db_session.commit()

    c_admin = create_user_helper(db_session, "trinity_admin@tec.edu", role="college_admin", college_id=11)
    h_admin = create_user_helper(db_session, "superadmin_b@opportunity.internal", role="head_admin")

    c_headers = get_auth_headers(client, c_admin.email)
    h_headers = get_auth_headers(client, h_admin.email)

    # Enroll 5 students in Domain 2 (Python Developer), 6-month track
    for idx in range(1, 6):
        s = create_user_helper(db_session, f"student_tec_{idx}@tec.edu", role="student", college_id=11)
        p = Profile(
            user_id=s.id,
            college_name="Trinity Engineering",
            course="Computer Engineering",
            year_of_study=2,
            target_role="Python Developer",
            domain_id=2,
            duration_months=6,
            hours_per_week=20,
            skills=["Python"],
            interests=["Backend"],
        )
        db_session.add(p)
    db_session.commit()

    # 1. College Admin submits program start request
    start_date = datetime(2026, 12, 1, 0, 0, 0, tzinfo=timezone.utc)
    sub_res = client.post(
        "/college-admin/cohorts/request",
        json={
            "domain_id": 2,
            "duration_months": 6,
            "proposed_start_date": start_date.isoformat(),
            "note": "Requesting 6-month Python track start",
        },
        headers=c_headers,
    )
    assert sub_res.status_code == 201
    request_id = sub_res.json()["id"]

    # 2. Verify Head Admin received in-app notification
    h_notifs = client.get("/notifications", headers=h_headers).json()
    assert h_notifs["unread_count"] >= 1
    new_req_alert = next((n for n in h_notifs["items"] if n["type"] == "new_request"), None)
    assert new_req_alert is not None
    assert "Trinity Engineering" in new_req_alert["message"]

    # 3. Head Admin views approval queue
    queue_res = client.get("/admin/cohorts/requests?status=requested", headers=h_headers)
    assert queue_res.status_code == 200
    requests = queue_res.json()
    assert any(r["id"] == request_id for r in requests)

    # 4. Head Admin approves request
    approved_date = datetime(2026, 12, 5, 0, 0, 0, tzinfo=timezone.utc)
    app_res = client.post(
        f"/admin/cohorts/requests/{request_id}/approve",
        json={
            "approved_start_date": approved_date.isoformat(),
            "note": "Approved with adjusted start date to align with campus calendar",
        },
        headers=h_headers,
    )
    assert app_res.status_code == 200
    app_data = app_res.json()
    assert app_data["status"] == "approved"
    assert app_data["approved_start_date"] is not None

    # 5. Verify Checkpoint Calendar: 6-month duration -> 9 checkpoints (Day 20 to 180)
    checkpoints = app_data["checkpoints"]
    assert len(checkpoints) == 9
    assert checkpoints[0]["checkpoint_index"] == 1
    assert checkpoints[0]["day_number"] == 20
    assert checkpoints[8]["checkpoint_index"] == 9
    assert checkpoints[8]["day_number"] == 180

    # 6. Verify College Admin received "request_approved" notification
    c_notifs = client.get("/notifications", headers=c_headers).json()
    approved_alert = next((n for n in c_notifs["items"] if n["type"] == "request_approved"), None)
    assert approved_alert is not None
    assert "is approved" in approved_alert["message"].lower()


# =====================================================================
# 3. CHECKPOINT RESCHEDULING & REASON REQUIREMENT
# =====================================================================

def test_checkpoint_reschedule_requires_reason(client, db_session):
    college = College(id=12, name="Modern Polytechnic", city="Kolkata", college_code="MPC-2026", status="active")
    db_session.add(college)
    db_session.commit()

    admin = create_user_helper(db_session, "mpc_admin@mpc.edu", role="college_admin", college_id=12)
    admin_headers = get_auth_headers(client, admin.email)

    # Create dummy approved request with 1 checkpoint
    req = CohortRequest(
        college_id=12,
        domain_id=1,
        duration_months=3,
        student_count=5,
        proposed_start_date=datetime.now(timezone.utc),
        status="approved",
    )
    db_session.add(req)
    db_session.commit()
    db_session.refresh(req)

    cp = CohortCheckpoint(
        cohort_request_id=req.id,
        college_id=12,
        checkpoint_index=1,
        day_number=20,
        scheduled_date=datetime(2026, 12, 20, 0, 0, 0, tzinfo=timezone.utc),
        status="scheduled",
        mode="open_window",
    )
    db_session.add(cp)
    db_session.commit()
    db_session.refresh(cp)

    # 1. Reschedule without reason or empty reason -> Fails (422 or 400)
    bad_res = client.patch(
        f"/college-admin/cohorts/checkpoints/{cp.id}/reschedule",
        json={"new_scheduled_date": "2026-12-25T00:00:00Z", "reason": ""},
        headers=admin_headers,
    )
    assert bad_res.status_code in (400, 422)

    # 2. Reschedule with valid reason -> Succeeds (200)
    good_res = client.patch(
        f"/college-admin/cohorts/checkpoints/{cp.id}/reschedule",
        json={
            "new_scheduled_date": "2026-12-25T00:00:00Z",
            "reason": "College annual technical symposium on original date",
        },
        headers=admin_headers,
    )
    assert good_res.status_code == 200
    updated_cp = good_res.json()
    assert updated_cp["reschedule_reason"] == "College annual technical symposium on original date"

    # Verify audit log was recorded
    audit = db_session.query(AuditLog).filter_by(action="checkpoint_reschedule").first()
    assert audit is not None
    assert audit.target_college_id == 12
    assert "technical symposium" in audit.details_json["reason"]


# =====================================================================
# 4. SUPERVISED LAB MODE & SESSION CODE ENFORCEMENT
# =====================================================================

def test_supervised_mode_and_session_code_enforcement(client, db_session):
    college = College(id=13, name="Delhi Science Academy", city="New Delhi", college_code="DSA-2026", status="active")
    db_session.add(college)
    db_session.commit()

    admin = create_user_helper(db_session, "dsa_admin@dsa.edu", role="college_admin", college_id=13)
    student = create_user_helper(db_session, "dsa_student@dsa.edu", role="student", college_id=13)

    admin_headers = get_auth_headers(client, admin.email)
    student_headers = get_auth_headers(client, student.email)

    # Setup Plan for student
    plan = Plan(
        user_id=student.id,
        target_role="Java Developer",
        duration_months=3,
        roadmap_pattern="pattern_2",
        starting_level="beginner",
        checkpoint_schedule=[],
        result_json={"overview": "Test Plan"},
    )
    req = CohortRequest(
        college_id=13,
        domain_id=1,
        duration_months=3,
        student_count=5,
        proposed_start_date=datetime.now(timezone.utc),
        status="approved",
    )
    db_session.add_all([plan, req])
    db_session.commit()
    db_session.refresh(req)

    # Checkpoint is scheduled
    cp = CohortCheckpoint(
        cohort_request_id=req.id,
        college_id=13,
        checkpoint_index=1,
        day_number=20,
        scheduled_date=datetime.now(timezone.utc),
        status="open",
        mode="open_window",
    )
    db_session.add(cp)
    db_session.commit()
    db_session.refresh(cp)

    # 1. In open_window mode, student can access exam questions freely
    exam_res = client.get(f"/plans/{plan.id}/checkpoints/1/exam", headers=student_headers)
    assert exam_res.status_code == 200

    # 2. College Admin switches to "supervised" mode
    mode_res = client.patch(
        f"/college-admin/cohorts/checkpoints/{cp.id}/mode",
        json={"mode": "supervised"},
        headers=admin_headers,
    )
    assert mode_res.status_code == 200
    lab_data = mode_res.json()
    assert lab_data["mode"] == "supervised"
    session_code = lab_data["supervised_session_code"]
    assert session_code is not None
    assert session_code.startswith("LAB-")

    # 3. Now student fetching without session code is REJECTED with 400
    blocked_exam = client.get(f"/plans/{plan.id}/checkpoints/1/exam", headers=student_headers)
    assert blocked_exam.status_code == 400
    assert "supervised session code" in blocked_exam.json()["detail"].lower()

    # 4. Student submitting wrong session code is REJECTED with 400
    wrong_code = client.get(
        f"/plans/{plan.id}/checkpoints/1/exam?session_code=WRONG123",
        headers=student_headers,
    )
    assert wrong_code.status_code == 400

    # 5. Student providing the exact session code SUCCEEDS (200)
    ok_exam = client.get(
        f"/plans/{plan.id}/checkpoints/1/exam?session_code={session_code}",
        headers=student_headers,
    )
    assert ok_exam.status_code == 200


# =====================================================================
# 5. IDEMPOTENT SCHEDULER & AUTO-OPENING
# =====================================================================

def test_idempotent_scheduler_auto_opening(client, db_session):
    college = College(id=14, name="Bangalore City Institute", city="Bengaluru", college_code="BCI-2026", status="active")
    db_session.add(college)
    db_session.commit()

    admin = create_user_helper(db_session, "head_sched@opportunity.internal", role="head_admin")
    h_headers = get_auth_headers(client, admin.email)

    req = CohortRequest(
        college_id=14,
        domain_id=1,
        duration_months=3,
        student_count=5,
        proposed_start_date=datetime.now(timezone.utc),
        status="approved",
    )
    db_session.add(req)
    db_session.commit()
    db_session.refresh(req)

    # Checkpoint scheduled 1 hour in the PAST
    past_date = datetime.now(timezone.utc) - timedelta(hours=1)
    cp = CohortCheckpoint(
        cohort_request_id=req.id,
        college_id=14,
        checkpoint_index=1,
        day_number=20,
        scheduled_date=past_date,
        status="scheduled",
        mode="open_window",
    )
    db_session.add(cp)
    db_session.commit()
    db_session.refresh(cp)

    # 1. Trigger scheduler
    run_1 = client.post("/admin/scheduler/run", headers=h_headers)
    assert run_1.status_code == 200
    assert run_1.json()["opened"] >= 1

    # Check checkpoint transitioned to "open"
    db_session.refresh(cp)
    assert cp.status == "open"
    assert cp.opened_at is not None

    # 2. Trigger scheduler again -> IDEMPOTENT (no re-opening)
    run_2 = client.post("/admin/scheduler/run", headers=h_headers)
    assert run_2.status_code == 200
    assert run_2.json()["opened"] == 0


# =====================================================================
# 6. CROSS-COLLEGE ISOLATION IN PART B
# =====================================================================

def test_cross_college_isolation_part_b(client, db_session):
    # Setup College A and College B
    college_a = College(id=15, name="Alpha College", city="Chennai", college_code="ALP-2026", status="active")
    college_b = College(id=16, name="Beta College", city="Hyderabad", college_code="BET-2026", status="active")
    db_session.add_all([college_a, college_b])
    db_session.commit()

    admin_a = create_user_helper(db_session, "admin_a_b@alpha.edu", role="college_admin", college_id=15)
    admin_b = create_user_helper(db_session, "admin_b_b@beta.edu", role="college_admin", college_id=16)

    headers_b = get_auth_headers(client, admin_b.email)

    # Create approved request and checkpoint for College A
    req_a = CohortRequest(
        college_id=15,
        domain_id=1,
        duration_months=3,
        student_count=5,
        proposed_start_date=datetime.now(timezone.utc),
        status="approved",
    )
    db_session.add(req_a)
    db_session.commit()
    db_session.refresh(req_a)

    cp_a = CohortCheckpoint(
        cohort_request_id=req_a.id,
        college_id=15,
        checkpoint_index=1,
        day_number=20,
        scheduled_date=datetime.now(timezone.utc),
        status="scheduled",
        mode="open_window",
    )
    db_session.add(cp_a)
    db_session.commit()
    db_session.refresh(cp_a)

    # 1. Admin B tries to reschedule College A checkpoint -> 403 Forbidden
    cross_resched = client.patch(
        f"/college-admin/cohorts/checkpoints/{cp_a.id}/reschedule",
        json={"new_scheduled_date": "2026-12-30T00:00:00Z", "reason": "Hacking attempt"},
        headers=headers_b,
    )
    assert cross_resched.status_code == 403

    # 2. Admin B tries to alter mode of College A checkpoint -> 403 Forbidden
    cross_mode = client.patch(
        f"/college-admin/cohorts/checkpoints/{cp_a.id}/mode",
        json={"mode": "supervised"},
        headers=headers_b,
    )
    assert cross_mode.status_code == 403

    # 3. Admin B tries to open College A checkpoint early -> 403 Forbidden
    cross_early = client.post(
        f"/college-admin/cohorts/checkpoints/{cp_a.id}/open-early",
        headers=headers_b,
    )
    assert cross_early.status_code == 403
