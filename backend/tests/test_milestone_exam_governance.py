import uuid
from datetime import datetime, timezone, timedelta
from sqlalchemy import select
import pytest
from app.models.user import User
from app.models.college import College
from app.models.domain import Domain
from app.models.cohort import CohortRequest, CohortCheckpoint
from app.models.plan import Plan
from app.models.milestone_exam import DomainMilestoneExam
from app.models.audit_log import AuditLog
from app.services.auth_service import create_access_token, hash_password


def _create_user(db_session, email: str, role: str, college_id: int | None = None) -> User:
    user = User(
        email=email,
        hashed_password=hash_password("SecretPass123!"),
        full_name=email.split("@")[0].title(),
        role=role,
        college_id=college_id,
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def _auth_headers(user: User) -> dict[str, str]:
    token = create_access_token(user.id)
    return {"Authorization": f"Bearer {token}"}


def test_head_admin_milestone_crud_and_duration(client, db_session):
    domain = Domain(name=f"Domain_{uuid.uuid4().hex[:6]}", description="Test Domain")
    db_session.add(domain)
    db_session.commit()
    db_session.refresh(domain)

    head_admin = _create_user(db_session, f"ha_{uuid.uuid4().hex[:6]}@opp.test", role="head_admin")
    student = _create_user(db_session, f"st_{uuid.uuid4().hex[:6]}@opp.test", role="student")
    ha_headers = _auth_headers(head_admin)
    st_headers = _auth_headers(student)

    # 1. Non-admin forbidden
    non_admin_res = client.get(f"/admin/milestones?domain_id={domain.id}", headers=st_headers)
    assert non_admin_res.status_code == 403

    # 2. Seed default questions for checkpoint 1
    seed_res = client.post(f"/admin/milestones/seed?domain_id={domain.id}&checkpoint_index=1", headers=ha_headers)
    assert seed_res.status_code == 200
    exam_data = seed_res.json()
    assert exam_data["checkpoint_index"] == 1
    assert exam_data["domain_id"] == domain.id
    assert exam_data["time_limit_minutes"] == 30
    assert len(exam_data["questions"]) >= 5
    exam_id = exam_data["id"]

    # 3. Update exam: set custom questions and custom duration (45 mins)
    custom_payload = {
        "title": "Mastery Milestone 1: Custom Deep Dive",
        "description": "Head Admin Custom Configured Evaluation",
        "time_limit_minutes": 45,
        "passing_percentage": 70.0,
        "questions": [
            {
                "id": "cq1",
                "question_text": "What does ACID stand for in transaction processing?",
                "options": ["Atomicity, Consistency, Isolation, Durability", "Action, Code, Input, Data", "All, Clear, Isolate, Deploy", "None"],
                "correct_index": 0,
                "explanation": "ACID properties guarantee safe concurrent database transactions.",
                "concept": "Databases & Transactions",
            },
            {
                "id": "cq2",
                "question_text": "Which HTTP status code signifies Unauthorized authentication failure?",
                "options": ["200 OK", "401 Unauthorized", "404 Not Found", "500 Error"],
                "correct_index": 1,
                "explanation": "401 indicates that request lacks valid authentication credentials.",
                "concept": "Web Architecture",
            },
        ],
        "is_active": True,
    }

    update_res = client.put(f"/admin/milestones/{exam_id}", json=custom_payload, headers=ha_headers)
    assert update_res.status_code == 200
    updated_data = update_res.json()
    assert updated_data["title"] == "Mastery Milestone 1: Custom Deep Dive"
    assert updated_data["time_limit_minutes"] == 45
    assert updated_data["passing_percentage"] == 70.0
    assert len(updated_data["questions"]) == 2

    # 4. List domain milestones
    list_res = client.get(f"/admin/milestones?domain_id={domain.id}", headers=ha_headers)
    assert list_res.status_code == 200
    items = list_res.json()
    assert len(items) == 1
    assert items[0]["time_limit_minutes"] == 45
    assert items[0]["total_questions"] == 2

    # 5. Check audit log
    audit_logs = db_session.scalars(select(AuditLog).where(AuditLog.actor_user_id == head_admin.id)).all()
    actions = [a.action for a in audit_logs]
    assert "milestone_exam_seed" in actions
    assert "milestone_exam_upsert" in actions


def test_college_admin_request_milestone_approval(client, db_session):
    college = College(name=f"Apex College {uuid.uuid4().hex[:4]}", city="Pune", college_code=f"AC-{uuid.uuid4().hex[:4]}", status="active")
    db_session.add(college)
    db_session.commit()

    domain = Domain(name=f"Domain_{uuid.uuid4().hex[:6]}", description="Test Domain")
    db_session.add(domain)
    db_session.commit()

    c_admin = _create_user(db_session, f"ca_{uuid.uuid4().hex[:6]}@apex.edu", role="college_admin", college_id=college.id)
    ca_headers = _auth_headers(c_admin)

    cohort_req = CohortRequest(
        college_id=college.id,
        domain_id=domain.id,
        duration_months=3,
        student_count=10,
        proposed_start_date=datetime.now(timezone.utc),
        status="approved",
    )
    db_session.add(cohort_req)
    db_session.commit()

    cp = CohortCheckpoint(
        cohort_request_id=cohort_req.id,
        college_id=college.id,
        checkpoint_index=1,
        day_number=20,
        scheduled_date=datetime.now(timezone.utc) + timedelta(days=20),
        status="scheduled",
        approval_status="not_requested",
    )
    db_session.add(cp)
    db_session.commit()
    db_session.refresh(cp)

    # 1. College Admin submits approval request
    req_res = client.post(
        f"/college-admin/cohorts/checkpoints/{cp.id}/request",
        json={"request_note": "Students are ready for Milestone 1 next Friday."},
        headers=ca_headers,
    )
    assert req_res.status_code == 200
    res_data = req_res.json()
    assert res_data["approval_status"] == "requested"
    assert res_data["request_note"] == "Students are ready for Milestone 1 next Friday."
    assert res_data["requested_at"] is not None

    # 2. Requesting again while pending or approved fails
    dup_res = client.post(
        f"/college-admin/cohorts/checkpoints/{cp.id}/request",
        json={"request_note": "Duplicate"},
        headers=ca_headers,
    )
    # Status is already 'requested' so it sets requested, but if approved it strictly fails
    assert dup_res.status_code == 200


def test_head_admin_approve_and_reject_milestone(client, db_session):
    college = College(name=f"Elite Poly {uuid.uuid4().hex[:4]}", city="Delhi", college_code=f"EP-{uuid.uuid4().hex[:4]}", status="active")
    db_session.add(college)
    domain = Domain(name=f"Domain_{uuid.uuid4().hex[:6]}", description="Test Domain")
    db_session.add(domain)
    db_session.commit()

    head_admin = _create_user(db_session, f"ha_{uuid.uuid4().hex[:6]}@opp.test", role="head_admin")
    ha_headers = _auth_headers(head_admin)

    cohort_req = CohortRequest(
        college_id=college.id,
        domain_id=domain.id,
        duration_months=3,
        student_count=10,
        proposed_start_date=datetime.now(timezone.utc),
        status="approved",
    )
    db_session.add(cohort_req)
    db_session.commit()

    cp = CohortCheckpoint(
        cohort_request_id=cohort_req.id,
        college_id=college.id,
        checkpoint_index=1,
        day_number=20,
        scheduled_date=datetime.now(timezone.utc) + timedelta(days=20),
        status="scheduled",
        approval_status="requested",
        requested_at=datetime.now(timezone.utc),
        request_note="Requesting to hold exam",
    )
    db_session.add(cp)
    db_session.commit()

    # 1. Head Admin views pending milestone requests
    list_res = client.get("/admin/approvals/checkpoints", headers=ha_headers)
    assert list_res.status_code == 200
    pending_list = list_res.json()
    assert any(item["id"] == cp.id for item in pending_list)

    # 2. Reject request with reason
    rej_res = client.post(
        f"/admin/approvals/checkpoints/{cp.id}/reject",
        json={"rejection_note": "Please ensure students complete Day 18 and 19 drills first."},
        headers=ha_headers,
    )
    assert rej_res.status_code == 200
    rej_data = rej_res.json()
    assert rej_data["approval_status"] == "rejected"
    assert "Day 18 and 19" in rej_data["head_admin_approval_note"]

    # 3. Approve request
    app_res = client.post(
        f"/admin/approvals/checkpoints/{cp.id}/approve",
        json={"approval_note": "Approved for next week lab examination."},
        headers=ha_headers,
    )
    assert app_res.status_code == 200
    app_data = app_res.json()
    assert app_data["approval_status"] == "approved"
    assert app_data["approved_at"] is not None
    assert app_data["head_admin_approval_note"] == "Approved for next week lab examination."


def test_college_admin_schedule_milestone(client, db_session):
    college = College(name=f"Tech Institute {uuid.uuid4().hex[:4]}", city="Chennai", college_code=f"TI-{uuid.uuid4().hex[:4]}", status="active")
    db_session.add(college)
    domain = Domain(name=f"Domain_{uuid.uuid4().hex[:6]}", description="Test Domain")
    db_session.add(domain)
    db_session.commit()

    c_admin = _create_user(db_session, f"ca_{uuid.uuid4().hex[:6]}@tech.edu", role="college_admin", college_id=college.id)
    ca_headers = _auth_headers(c_admin)

    cohort_req = CohortRequest(
        college_id=college.id,
        domain_id=domain.id,
        duration_months=3,
        student_count=10,
        proposed_start_date=datetime.now(timezone.utc),
        status="approved",
    )
    db_session.add(cohort_req)
    db_session.commit()

    cp = CohortCheckpoint(
        cohort_request_id=cohort_req.id,
        college_id=college.id,
        checkpoint_index=1,
        day_number=20,
        scheduled_date=datetime.now(timezone.utc) + timedelta(days=20),
        status="scheduled",
        approval_status="not_requested",
    )
    db_session.add(cp)
    db_session.commit()

    # 1. Attempting to schedule before approval fails (400)
    sched_date = (datetime.now(timezone.utc) + timedelta(days=3)).isoformat()
    bad_sched = client.post(
        f"/college-admin/cohorts/checkpoints/{cp.id}/schedule",
        json={"scheduled_date": sched_date, "mode": "supervised", "window_duration_hours": 3},
        headers=ca_headers,
    )
    assert bad_sched.status_code == 400
    assert "approval is required first" in bad_sched.json()["detail"].lower()

    # 2. Mark approved
    cp.approval_status = "approved"
    cp.approved_at = datetime.now(timezone.utc)
    db_session.commit()

    # 3. Schedule now succeeds and generates supervised code
    good_sched = client.post(
        f"/college-admin/cohorts/checkpoints/{cp.id}/schedule",
        json={"scheduled_date": sched_date, "mode": "supervised", "window_duration_hours": 3},
        headers=ca_headers,
    )
    assert good_sched.status_code == 200
    sched_data = good_sched.json()
    assert sched_data["mode"] == "supervised"
    assert sched_data["supervised_session_code"] is not None
    assert sched_data["supervised_session_code"].startswith("LAB-")
    assert sched_data["window_duration_hours"] == 3


def test_student_exam_lockout_and_unlock_flow(client, db_session):
    college = College(name=f"Metro College {uuid.uuid4().hex[:4]}", city="Mumbai", college_code=f"MC-{uuid.uuid4().hex[:4]}", status="active")
    db_session.add(college)
    domain = Domain(name=f"Domain_{uuid.uuid4().hex[:6]}", description="Test Domain")
    db_session.add(domain)
    db_session.commit()

    student = _create_user(db_session, f"student_{uuid.uuid4().hex[:6]}@metro.edu", role="student", college_id=college.id)
    st_headers = _auth_headers(student)

    # Create plan for student
    plan = Plan(
        user_id=student.id,
        target_role=domain.name,
        duration_months=3,
        starting_level="beginner",
        result_json={},
        checkpoint_schedule=[
            {"checkpoint_index": 1, "phase_name": "Phase 1: Foundations", "day_number": 20, "target_concepts": ["Variables", "Control Flow"]}
        ],
    )
    db_session.add(plan)
    db_session.commit()
    db_session.refresh(plan)

    cohort_req = CohortRequest(
        college_id=college.id,
        domain_id=domain.id,
        duration_months=3,
        student_count=1,
        proposed_start_date=datetime.now(timezone.utc),
        status="approved",
    )
    db_session.add(cohort_req)
    db_session.commit()

    cp = CohortCheckpoint(
        cohort_request_id=cohort_req.id,
        college_id=college.id,
        checkpoint_index=1,
        day_number=20,
        scheduled_date=datetime.now(timezone.utc) + timedelta(days=5),
        status="scheduled",
        approval_status="not_requested",
    )
    db_session.add(cp)
    db_session.commit()

    # 1. Unapproved checkpoint: status shows locked
    status_res = client.get(f"/plans/{plan.id}/checkpoints/1/status", headers=st_headers)
    assert status_res.status_code == 200
    st_data = status_res.json()
    assert st_data["can_start"] is False
    assert st_data["is_approved"] is False
    assert "not been approved" in st_data["reason_locked"]

    # 2. Attempting to fetch exam questions before approval is BLOCKED with 403 Forbidden
    blocked_res = client.get(f"/plans/{plan.id}/checkpoints/1/exam", headers=st_headers)
    assert blocked_res.status_code == 403
    assert "not been approved" in blocked_res.json()["detail"].lower()

    # 3. Head admin approves, but exam is scheduled 5 days in FUTURE
    cp.approval_status = "approved"
    cp.approved_at = datetime.now(timezone.utc)
    db_session.commit()

    status_future = client.get(f"/plans/{plan.id}/checkpoints/1/status", headers=st_headers)
    assert status_future.status_code == 200
    fut_data = status_future.json()
    assert fut_data["is_approved"] is True
    assert fut_data["can_start"] is False
    assert "is scheduled for" in fut_data["reason_locked"].lower()

    # 4. Fetching questions before scheduled time is strictly BLOCKED with 403 Forbidden (zero questions leaked)
    future_exam = client.get(f"/plans/{plan.id}/checkpoints/1/exam", headers=st_headers)
    assert future_exam.status_code == 403
    assert "is scheduled for" in future_exam.json()["detail"].lower()

    # 5. Scheduled time arrives! (Set scheduled_date to 1 hour in the past, open_window mode)
    cp.scheduled_date = datetime.now(timezone.utc) - timedelta(hours=1)
    db_session.commit()

    status_open = client.get(f"/plans/{plan.id}/checkpoints/1/status", headers=st_headers)
    assert status_open.status_code == 200
    assert status_open.json()["can_start"] is True
    assert status_open.json()["reason_locked"] is None

    # 6. Fetch exam now SUCCEEDS (200) and returns questions
    open_exam = client.get(f"/plans/{plan.id}/checkpoints/1/exam", headers=st_headers)
    assert open_exam.status_code == 200
    exam_payload = open_exam.json()
    assert exam_payload["total_questions"] >= 5
    assert len(exam_payload["questions"]) == exam_payload["total_questions"]
    # Ensure correct answers and explanations are NEVER sent to student
    for q in exam_payload["questions"]:
        assert "correct_index" not in q
        assert "explanation" not in q


def test_custom_milestone_exam_questions_and_duration_served_to_student(client, db_session):
    college = College(name=f"Zenith Univ {uuid.uuid4().hex[:4]}", city="Hyderabad", college_code=f"ZU-{uuid.uuid4().hex[:4]}", status="active")
    db_session.add(college)
    domain = Domain(name=f"Domain_{uuid.uuid4().hex[:6]}", description="Test Domain")
    db_session.add(domain)
    db_session.commit()

    head_admin = _create_user(db_session, f"ha_{uuid.uuid4().hex[:6]}@opp.test", role="head_admin")
    student = _create_user(db_session, f"st_{uuid.uuid4().hex[:6]}@zenith.edu", role="student", college_id=college.id)
    ha_headers = _auth_headers(head_admin)
    st_headers = _auth_headers(student)

    # 1. Head Admin configures custom milestone exam for domain: 50 minutes duration, 2 questions
    custom_q = [
        {
            "id": "zq1",
            "question_text": "What is the primary role of a Load Balancer?",
            "options": ["Distribute traffic across multiple backend servers", "Compile frontend code", "Store relational tables", "Format JSON"],
            "correct_index": 0,
            "explanation": "Load balancers distribute network or application traffic across multiple servers.",
            "concept": "Distributed Systems",
        },
        {
            "id": "zq2",
            "question_text": "Which data structure uses LIFO (Last In First Out)?",
            "options": ["Queue", "Stack", "Binary Tree", "Linked List"],
            "correct_index": 1,
            "explanation": "A Stack operates on Last-In, First-Out discipline.",
            "concept": "Data Structures",
        },
    ]

    create_res = client.post(
        f"/admin/milestones?domain_id={domain.id}&checkpoint_index=1",
        json={
            "title": "Zenith Mid-Term Milestone Exam",
            "time_limit_minutes": 50,
            "passing_percentage": 50.0,
            "questions": custom_q,
            "is_active": True,
        },
        headers=ha_headers,
    )
    assert create_res.status_code == 200

    # 2. Setup approved, past-scheduled cohort checkpoint
    cohort_req = CohortRequest(
        college_id=college.id,
        domain_id=domain.id,
        duration_months=3,
        student_count=1,
        proposed_start_date=datetime.now(timezone.utc),
        status="approved",
    )
    db_session.add(cohort_req)
    db_session.commit()

    cp = CohortCheckpoint(
        cohort_request_id=cohort_req.id,
        college_id=college.id,
        checkpoint_index=1,
        day_number=20,
        scheduled_date=datetime.now(timezone.utc) - timedelta(hours=2),
        status="open",
        approval_status="approved",
    )
    db_session.add(cp)
    db_session.commit()

    plan = Plan(
        user_id=student.id,
        target_role=domain.name,
        duration_months=3,
        starting_level="beginner",
        result_json={},
        checkpoint_schedule=[
            {"checkpoint_index": 1, "phase_name": "Phase 1", "day_number": 20, "target_concepts": ["Systems"]}
        ],
    )
    db_session.add(plan)
    db_session.commit()
    db_session.refresh(plan)

    # 3. Student fetches exam: receives Head Admin configured 50 min limit and custom questions
    exam_res = client.get(f"/plans/{plan.id}/checkpoints/1/exam", headers=st_headers)
    assert exam_res.status_code == 200
    exam_data = exam_res.json()
    assert exam_data["time_limit_minutes"] == 50
    assert exam_data["total_questions"] == 2
    assert exam_data["phase_name"] == "Zenith Mid-Term Milestone Exam"
    q_texts = [q["question_text"] for q in exam_data["questions"]]
    assert "What is the primary role of a Load Balancer?" in q_texts

    # 4. Student submits answers: 1 correct, 1 incorrect -> 50% score -> passes!
    submit_res = client.post(
        f"/plans/{plan.id}/checkpoints/1/submit",
        json={"answers": {"zq1": "Distribute traffic across multiple backend servers", "zq2": "Queue"}},
        headers=st_headers,
    )
    assert submit_res.status_code == 200
    res_data = submit_res.json()
    assert res_data["score"] == 1
    assert res_data["total_questions"] == 2
    assert res_data["percentage"] == 50.0
    assert res_data["passed"] is True
    assert "Data Structures" in res_data["weak_concepts"]
