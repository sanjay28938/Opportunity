import pytest
from app.models.audit_log import AuditLog
from app.models.checkpoint import CheckpointAttempt
from app.models.cohort import CohortRequest
from app.models.college import College
from app.models.diagnostic_test import DiagnosticTest
from app.models.domain import Domain
from app.models.notification import Notification
from app.models.plan import Plan, PlanStep
from app.models.profile import Profile
from app.models.user import User
from app.services.auth_service import hash_password


def get_token(client, email: str, password: str = "Password123!") -> str:
    res = client.post("/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, res.text
    return res.json()["access_token"]


@pytest.fixture
def part_c_setup(db_session, client):
    """Sets up two colleges, two college admins, a head admin, and students with plans and checkpoint attempts."""
    # Head admin
    head_admin = User(
        email="headadmin_c@opportunity.ai",
        full_name="Head Admin C",
        hashed_password=hash_password("Password123!"),
        role="head_admin",
        is_active=True,
        must_change_password=False,
    )
    # College 1
    college_1 = College(
        name="Apex Institute of Technology",
        city="Hyderabad",
        college_code="APEX-C",
        status="active",
    )
    # College 2
    college_2 = College(
        name="Zenith University",
        city="Bengaluru",
        college_code="ZEN-C",
        status="active",
    )
    db_session.add_all([head_admin, college_1, college_2])
    db_session.commit()
    db_session.refresh(head_admin)
    db_session.refresh(college_1)
    db_session.refresh(college_2)

    # College Admins
    admin_1 = User(
        email="admin_apex_c@opportunity.ai",
        full_name="Apex Admin",
        hashed_password=hash_password("Password123!"),
        role="college_admin",
        college_id=college_1.id,
        is_active=True,
        must_change_password=False,
    )
    admin_2 = User(
        email="admin_zen_c@opportunity.ai",
        full_name="Zenith Admin",
        hashed_password=hash_password("Password123!"),
        role="college_admin",
        college_id=college_2.id,
        is_active=True,
        must_change_password=False,
    )
    db_session.add_all([admin_1, admin_2])
    db_session.commit()

    # Domain
    domain = db_session.query(Domain).first()
    if not domain:
        domain = Domain(name="Web Development", slug="web-development", description="Web track")
        db_session.add(domain)
        db_session.commit()
        db_session.refresh(domain)

    # Students for College 1
    student_1a = User(
        email="student_apex_1@example.com",
        full_name="Apex Student Alpha",
        hashed_password=hash_password("Password123!"),
        role="student",
        college_id=college_1.id,
        consent_given=True,
        is_active=True,
    )
    student_1b = User(
        email="student_apex_2@example.com",
        full_name="Apex Student Beta",
        hashed_password=hash_password("Password123!"),
        role="student",
        college_id=college_1.id,
        consent_given=True,
        is_active=True,
    )
    # Student for College 2
    student_2 = User(
        email="student_zen_1@example.com",
        full_name="Zenith Student One",
        hashed_password=hash_password("Password123!"),
        role="student",
        college_id=college_2.id,
        consent_given=True,
        is_active=True,
    )
    db_session.add_all([student_1a, student_1b, student_2])
    db_session.commit()
    db_session.refresh(student_1a)
    db_session.refresh(student_1b)
    db_session.refresh(student_2)

    # Profiles
    prof_1a = Profile(
        user_id=student_1a.id,
        college_name="Apex Institute of Technology",
        target_role="Full Stack Web Developer",
        duration_months=6,
        course="B.Tech CSE",
        year_of_study=3,
        hours_per_week=15,
    )
    prof_1b = Profile(
        user_id=student_1b.id,
        college_name="Apex Institute of Technology",
        target_role="Full Stack Web Developer",
        duration_months=6,
        course="B.Tech IT",
        year_of_study=2,
        hours_per_week=12,
    )
    prof_2 = Profile(
        user_id=student_2.id,
        college_name="Zenith University",
        target_role="Data Science",
        duration_months=3,
        course="B.Sc CS",
        year_of_study=1,
        hours_per_week=10,
    )
    db_session.add_all([prof_1a, prof_1b, prof_2])

    from app.models.question import TestSet
    test_set = TestSet(domain_id=domain.id, name="Web Test Set 1", version=1, status="active")
    db_session.add(test_set)
    db_session.commit()
    db_session.refresh(test_set)

    # Diagnostic Tests
    diag_1a = DiagnosticTest(
        user_id=student_1a.id,
        domain_id=domain.id,
        test_set_id=test_set.id,
        random_seed=42,
        starting_level="intermediate",
        score=8,
        total_questions=10,
        percentage=80.0,
        is_completed=True,
    )
    diag_1b = DiagnosticTest(
        user_id=student_1b.id,
        domain_id=domain.id,
        test_set_id=test_set.id,
        random_seed=43,
        starting_level="beginner",
        score=5,
        total_questions=10,
        percentage=50.0,
        is_completed=True,
    )
    db_session.add_all([diag_1a, diag_1b])

    # Plans and Steps
    plan_1a = Plan(
        user_id=student_1a.id,
        target_role="Full Stack Web Developer",
        duration_months=6,
        roadmap_pattern="pattern_2",
        starting_level="intermediate",
        result_json={"overview": "Apex plan"},
        source="gemini",
    )
    db_session.add(plan_1a)
    db_session.commit()
    db_session.refresh(plan_1a)

    step_1a = PlanStep(
        plan_id=plan_1a.id,
        phase_name="Frontend Fundamentals",
        checkpoint_index=1,
        title="Setup React App",
        description="Initialize React project",
        estimated_hours=4,
        step_type="task",
        order_index=1,
        is_done=True,
    )
    db_session.add(step_1a)

    # Checkpoint attempts with weak concepts
    chk_1 = CheckpointAttempt(
        user_id=student_1a.id,
        plan_id=plan_1a.id,
        checkpoint_index=1,
        phase_name="Frontend Fundamentals",
        score=7,
        total_questions=10,
        percentage=70.0,
        passed=True,
        weak_concepts=["CSS Flexbox", "DOM Events"],
    )
    chk_2_failed = CheckpointAttempt(
        user_id=student_1b.id,
        plan_id=plan_1a.id,
        checkpoint_index=1,
        phase_name="Frontend Fundamentals",
        score=3,
        total_questions=10,
        percentage=30.0,
        passed=False,
        weak_concepts=["CSS Flexbox", "State Management"],
    )
    db_session.add_all([chk_1, chk_2_failed])

    # Notifications
    notif = Notification(
        user_id=student_1a.id,
        title="Checkpoint 1 Open",
        message="Your first 20-day checkpoint is open.",
        type="checkpoint_open",
    )
    db_session.add(notif)
    db_session.commit()

    return {
        "head_admin": head_admin,
        "college_1": college_1,
        "college_2": college_2,
        "admin_1": admin_1,
        "admin_2": admin_2,
        "student_1a": student_1a,
        "student_1b": student_1b,
        "student_2": student_2,
        "domain": domain,
        "plan_1a": plan_1a,
    }


def test_college_admin_isolation_on_dashboard_and_weak_concepts(client, part_c_setup):
    """Verify College A admin cannot read College B analytics and weak concepts are computed per college."""
    admin_1_token = get_token(client, "admin_apex_c@opportunity.ai")
    h1 = {"Authorization": f"Bearer {admin_1_token}"}

    # 1. College 1 Admin gets own analytics
    res = client.get("/college-admin/analytics", headers=h1)
    assert res.status_code == 200
    data = res.json()
    assert data["college_id"] == part_c_setup["college_1"].id
    assert data["total_students"] == 2
    assert "level_breakdown" in data
    assert any(lb["level"] == "intermediate" for lb in data["level_breakdown"])

    # 2. College 1 Admin gets weak concepts
    res_wc = client.get("/college-admin/analytics/weak-concepts", headers=h1)
    assert res_wc.status_code == 200
    wc_data = res_wc.json()
    assert wc_data["college_id"] == part_c_setup["college_1"].id
    # CSS Flexbox should be top weak concept (failed by 2 students)
    concepts = [c["concept"] for c in wc_data["weak_concepts"]]
    assert "CSS Flexbox" in concepts

    # 3. College Admin cannot access another college's dashboard view via head admin endpoint
    res_blocked = client.get(
        f"/admin/colleges/{part_c_setup['college_2'].id}/dashboard-view",
        headers=h1,
    )
    assert res_blocked.status_code == 403


def test_college_admin_csv_export_isolation_and_audit(client, db_session, part_c_setup):
    """Verify College A admin export contains ONLY College A students and logs audit entry."""
    admin_1_token = get_token(client, "admin_apex_c@opportunity.ai")
    h1 = {"Authorization": f"Bearer {admin_1_token}"}

    res = client.get("/college-admin/export/students.csv", headers=h1)
    assert res.status_code == 200
    assert "text/csv" in res.headers["content-type"]
    csv_text = res.text

    # Must contain College 1 students
    assert "Apex Student Alpha" in csv_text
    assert "student_apex_1@example.com" in csv_text
    assert "Apex Student Beta" in csv_text
    # Must NOT contain College 2 students
    assert "Zenith Student One" not in csv_text
    assert "student_zen_1@example.com" not in csv_text

    # Audit log check
    audit = db_session.query(AuditLog).filter_by(action="export_college_students_csv").first()
    assert audit is not None
    assert audit.target_college_id == part_c_setup["college_1"].id
    assert audit.actor_email == "admin_apex_c@opportunity.ai"

    # College admin cannot access cross-college export
    res_forbidden = client.get("/admin/export/all-colleges.csv", headers=h1)
    assert res_forbidden.status_code == 403


def test_head_admin_can_read_all_and_inspect_college(client, db_session, part_c_setup):
    """Verify Head Admin can view all colleges overview, system health, and inspect a specific college."""
    ha_token = get_token(client, "headadmin_c@opportunity.ai")
    ha_headers = {"Authorization": f"Bearer {ha_token}"}

    # 1. Overview across colleges
    res_overview = client.get("/admin/dashboard/overview", headers=ha_headers)
    assert res_overview.status_code == 200
    ov_data = res_overview.json()
    assert ov_data["total_colleges"] >= 2
    assert ov_data["total_students"] >= 3
    col_names = [c["name"] for c in ov_data["colleges"]]
    assert "Apex Institute of Technology" in col_names
    assert "Zenith University" in col_names

    # 2. System health (Question bank + AI telemetry)
    res_health = client.get("/admin/dashboard/health", headers=ha_headers)
    assert res_health.status_code == 200
    h_data = res_health.json()
    assert "question_bank_health" in h_data
    assert "ai_telemetry" in h_data
    assert h_data["ai_telemetry"]["total_plans_generated"] >= 1
    assert "recent_audit_logs" in h_data

    # 3. Read-only inspection of College 1
    res_inspect = client.get(
        f"/admin/colleges/{part_c_setup['college_1'].id}/dashboard-view",
        headers=ha_headers,
    )
    assert res_inspect.status_code == 200
    inspect_data = res_inspect.json()
    assert inspect_data["college_name"] == "Apex Institute of Technology"
    assert inspect_data["total_students"] == 2

    # Check inspection audit log
    audit = db_session.query(AuditLog).filter_by(action="head_admin_inspect_college").first()
    assert audit is not None
    assert audit.target_college_id == part_c_setup["college_1"].id
    assert audit.actor_email == "headadmin_c@opportunity.ai"


def test_head_admin_cross_college_csv_export_and_audit(client, db_session, part_c_setup):
    """Verify Head Admin cross-college CSV export contains all colleges and logs an audit entry."""
    ha_token = get_token(client, "headadmin_c@opportunity.ai")
    ha_headers = {"Authorization": f"Bearer {ha_token}"}

    res = client.get("/admin/export/all-colleges.csv", headers=ha_headers)
    assert res.status_code == 200
    assert "text/csv" in res.headers["content-type"]
    csv_text = res.text

    # Contains both colleges
    assert "Apex Institute of Technology" in csv_text
    assert "Zenith University" in csv_text
    assert "student_apex_1@example.com" in csv_text
    assert "student_zen_1@example.com" in csv_text

    # Audit log check
    audit = db_session.query(AuditLog).filter_by(action="export_all_colleges_students_csv").first()
    assert audit is not None
    assert audit.actor_email == "headadmin_c@opportunity.ai"


def test_student_detail_view_audited_and_answers_never_leaked(client, db_session, part_c_setup):
    """Verify student detail returns scores & notification history, audits the inspection, and never leaks answers."""
    admin_1_token = get_token(client, "admin_apex_c@opportunity.ai")
    h1 = {"Authorization": f"Bearer {admin_1_token}"}
    student_1a = part_c_setup["student_1a"]
    student_2 = part_c_setup["student_2"]

    # 1. Admin 1 views Student 1A (own college)
    res = client.get(f"/college-admin/students/{student_1a.id}", headers=h1)
    assert res.status_code == 200
    detail = res.json()
    assert detail["student"]["id"] == student_1a.id
    assert detail["status"] == "on_track"
    assert "score_history" in detail
    assert len(detail["score_history"]) >= 2  # Diagnostic + Checkpoint 1
    assert "notification_history" in detail
    assert len(detail["notification_history"]) >= 1

    # Rule 5: Admins never see question answer keys!
    detail_str = str(detail)
    assert "correct_answer" not in detail_str
    assert "options" not in detail_str
    assert "answer_key" not in detail_str

    # Audit check
    audit = db_session.query(AuditLog).filter_by(action="student_detail_view", target_user_id=student_1a.id).first()
    assert audit is not None
    assert audit.actor_email == "admin_apex_c@opportunity.ai"

    # 2. Admin 1 attempts to view Student 2 (other college) -> 403 Forbidden
    res_forbidden = client.get(f"/college-admin/students/{student_2.id}", headers=h1)
    assert res_forbidden.status_code == 403


def test_student_blocked_from_all_part_c_endpoints(client, part_c_setup):
    """Verify student accounts cannot call any Part C admin endpoints."""
    st_token = get_token(client, "student_apex_1@example.com")
    st_headers = {"Authorization": f"Bearer {st_token}"}

    endpoints = [
        "/college-admin/analytics/weak-concepts",
        "/college-admin/export/students.csv",
        "/admin/dashboard/overview",
        "/admin/dashboard/health",
        "/admin/export/all-colleges.csv",
        f"/admin/colleges/{part_c_setup['college_1'].id}/dashboard-view",
    ]

    for ep in endpoints:
        res = client.get(ep, headers=st_headers)
        assert res.status_code in [401, 403], f"Endpoint {ep} did not block student (got {res.status_code})"
