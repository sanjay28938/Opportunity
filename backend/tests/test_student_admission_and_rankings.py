"""Comprehensive backend tests for Student Admission, Verified College Access, Domain/Set Releases, and CUI Rankings."""

from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from app.models.audit_log import AuditLog
from app.models.college import College
from app.models.curriculum import (
    Concept,
    CurriculumDay,
    CurriculumWeek,
    StudentConceptProgress,
    StudentDayProgress,
)
from app.models.domain import Domain
from app.models.diagnostic_test import DiagnosticTest
from app.models.profile import Profile
from app.models.question import TestSet
from app.models.understanding import ConceptUnderstandingRecord
from app.models.user import User
from app.services import auth_service


def _make_admin(db_session, *, email: str, role: str, college_id: int | None = None) -> tuple[User, dict[str, str]]:
    user = User(
        email=email,
        full_name=f"{role.title()} Tester",
        hashed_password=auth_service.hash_password("StrongAdmin!2026"),
        role=role,
        college_id=college_id,
        consent_given=True,
        admission_status="APPROVED",
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    token = auth_service.create_access_token(
        subject=user.id,
        token_version=auth_service.get_user_token_version(db_session, user.id),
    )
    return user, {"Authorization": f"Bearer {token}"}


def _signup_student(
    client,
    *,
    email: str,
    full_name: str = "Admission Student",
    reg_no: str = "2026REG101",
    college_code: str = "CAMPUS-2026",
):
    return client.post(
        "/auth/signup",
        json={
            "email": email,
            "password": "StrongPass!2026",
            "full_name": full_name,
            "university_registration_number": reg_no,
            "college_code": college_code,
            "consent_given": True,
        },
    )


def _login(client, email: str, password: str = "StrongPass!2026") -> tuple[dict, dict[str, str]]:
    res = client.post("/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, res.text
    data = res.json()
    return data, {"Authorization": f"Bearer {data['access_token']}"}


def _setup_two_colleges_and_weeks(db_session):
    c2 = db_session.execute(select(College).where(College.college_code == "BETA-2026")).scalar_one_or_none()
    if not c2:
        c2 = College(
            id=22,
            name="Beta Engineering College",
            city="Hyderabad",
            college_code="BETA-2026",
            status="active",
        )
        db_session.add(c2)

    inactive_col = db_session.execute(select(College).where(College.college_code == "OLD-2020")).scalar_one_or_none()
    if not inactive_col:
        inactive_col = College(
            id=23,
            name="Inactive Legacy College",
            city="Chennai",
            college_code="OLD-2020",
            status="inactive",
        )
        db_session.add(inactive_col)

    # Ensure Week 1 (Set 1) and Week 8 (Set 2) exist and are published in Python Developer (domain 2)
    for w_num, d_title in ((1, "Week 1 Foundations"), (8, "Week 8 Intermediate")):
        w = db_session.execute(
            select(CurriculumWeek).where(CurriculumWeek.domain_id == 2, CurriculumWeek.week_number == w_num)
        ).scalar_one_or_none()
        if not w:
            w = CurriculumWeek(
                domain_id=2,
                week_number=w_num,
                title=d_title,
                goal="Master core concepts",
                status="published",
            )
            db_session.add(w)
            db_session.flush()
            d = CurriculumDay(
                week_id=w.id,
                day_number=1,
                title=f"Day {w_num}.1",
                goal="Lesson",
                estimated_minutes=150,
                status="published",
            )
            db_session.add(d)
            db_session.flush()
            c = Concept(
                id=f"py_w{w_num}d1_adm_c1",
                day_id=d.id,
                order_index=1,
                title=f"Concept W{w_num}",
                estimated_minutes=10,
                status="published",
            )
            db_session.add(c)
    db_session.commit()
    return c2, inactive_col


# ---------------------------------------------------------------------------
# 1. STUDENT ADMISSION LIFECYCLE & GATING
# ---------------------------------------------------------------------------


def test_pending_student_blocked_from_all_learning_until_head_admin_approves(client, db_session):
    _setup_two_colleges_and_weeks(db_session)
    _head, head_headers = _make_admin(db_session, email="head_adm_1@example.com", role="head_admin")

    # Registration requires registration number and stays PENDING_APPROVAL even with active college code
    bad_missing_reg = client.post(
        "/auth/signup",
        json={
            "email": "noreg@example.com",
            "password": "StrongPass!2026",
            "full_name": "Missing Reg",
            "college_code": "CAMPUS-2026",
            "consent_given": True,
        },
    )
    assert bad_missing_reg.status_code == 422

    reg_res = _signup_student(
        client,
        email="pending_stu@example.com",
        full_name="Pending Student",
        reg_no="2026/CSE/0099",
        college_code="CAMPUS-2026",
    )
    assert reg_res.status_code == 201
    created = reg_res.json()
    assert created["admission_status"] == "PENDING_APPROVAL"
    assert created["college_id"] is None
    assert created["university_registration_number"] == "2026/CSE/0099"

    # Student may sign in ONLY for status screen
    login_data, stu_headers = _login(client, "pending_stu@example.com")
    assert login_data["admission_status"] == "PENDING_APPROVAL"
    assert login_data["college_id"] is None

    status_res = client.get("/admission/status", headers=stu_headers)
    assert status_res.status_code == 200
    assert status_res.json()["admission_status"] == "PENDING_APPROVAL"
    assert status_res.json()["college_id"] is None

    # Protected learning & onboarding endpoints MUST fail closed (403)
    assert client.get("/profile", headers=stu_headers).status_code == 403
    assert client.put(
        "/profile",
        json={
            "college_name": "Demo Institute of Technology",
            "course": "BCA",
            "year_of_study": 1,
            "skills": ["Python"],
            "interests": ["Backend"],
            "target_role": "Python Developer",
            "domain_id": 2,
            "hours_per_week": 10,
            "onboarding_completed": True,
        },
        headers=stu_headers,
    ).status_code == 403
    assert client.post("/diagnostic/start-as-beginner", json={"domain_id": 2}, headers=stu_headers).status_code == 403
    assert client.get("/curriculum/weeks", headers=stu_headers).status_code == 403
    assert client.get("/curriculum/days/1/1?domain_id=2", headers=stu_headers).status_code == 403
    assert client.get("/plans", headers=stu_headers).status_code == 403
    assert client.get("/admission/college-access", headers=stu_headers).status_code == 403

    # Head Admin searches pending applications and approves atomically
    apps_res = client.get("/admin/admissions?status=PENDING_APPROVAL&search=2026/CSE/0099", headers=head_headers)
    assert apps_res.status_code == 200
    items = apps_res.json()["items"]
    assert len(items) == 1
    app_row = items[0]
    assert app_row["campus_code_status"] == "matched_active"
    assert app_row["matched_college_id"] == 1

    approve_res = client.post(f"/admin/admissions/{app_row['id']}/approve", json={"note": "Verified roster"}, headers=head_headers)
    assert approve_res.status_code == 200
    assert approve_res.json()["status"] == "APPROVED"
    assert approve_res.json()["assigned_college_id"] == 1

    # Duplicate/idempotent approval succeeds cleanly
    dup_res = client.post(f"/admin/admissions/{app_row['id']}/approve", headers=head_headers)
    assert dup_res.status_code == 200
    assert dup_res.json()["assigned_college_id"] == 1

    # After approval, student can access onboarding, college access, diagnostic, and curriculum!
    assert client.get("/admission/status", headers=stu_headers).json()["admission_status"] == "APPROVED"
    access_res = client.get("/admission/college-access", headers=stu_headers)
    assert access_res.status_code == 200
    assert access_res.json()["college_id"] == 1

    # Attempt to spoof college_name during onboarding is ignored cleanly in favor of assigned college
    prof_res = client.put(
        "/profile",
        json={
            "college_name": "Spoofed University",
            "course": "BCA",
            "year_of_study": 1,
            "skills": ["Python"],
            "interests": ["Backend"],
            "target_role": "Python Developer",
            "domain_id": 2,
            "hours_per_week": 10,
            "onboarding_completed": True,
        },
        headers=stu_headers,
    )
    assert prof_res.status_code == 200
    assert prof_res.json()["college_name"] == "Demo Institute of Technology"

    diag_res = client.post("/diagnostic/start-as-beginner", json={"domain_id": 2}, headers=stu_headers)
    assert diag_res.status_code == 200
    assert client.get("/curriculum/days/1/1?domain_id=2", headers=stu_headers).status_code == 200


def test_invalid_inactive_campus_code_rejects_reject_suspend_and_transfer(client, db_session):
    c2, _inactive = _setup_two_colleges_and_weeks(db_session)
    _head, head_headers = _make_admin(db_session, email="head_adm_2@example.com", role="head_admin")

    # 1. Invalid campus code remains pending & Head Admin cannot approve
    _signup_student(client, email="badcode_stu@example.com", reg_no="REG-BAD-1", college_code="NO-SUCH-CODE")
    apps = client.get("/admin/admissions?search=badcode_stu@example.com", headers=head_headers).json()["items"]
    assert apps[0]["campus_code_status"] == "unmapped"
    bad_app_res = client.post(f"/admin/admissions/{apps[0]['id']}/approve", headers=head_headers)
    assert bad_app_res.status_code == 400
    assert client.get("/admin/admissions?search=badcode_stu@example.com", headers=head_headers).json()["items"][0]["status"] == "PENDING_APPROVAL"

    # 2. Inactive college campus code cannot be approved
    _signup_student(client, email="inact_stu@example.com", reg_no="REG-INACT-1", college_code="OLD-2020")
    apps_inact = client.get("/admin/admissions?search=inact_stu@example.com", headers=head_headers).json()["items"]
    assert apps_inact[0]["campus_code_status"] == "inactive_college"
    assert client.post(f"/admin/admissions/{apps_inact[0]['id']}/approve", headers=head_headers).status_code == 400

    # 3. Reject blocks student learning APIs with optional reason
    rej_res = client.post(
        f"/admin/admissions/{apps[0]['id']}/reject",
        json={"reason": "Unrecognized campus code"},
        headers=head_headers,
    )
    assert rej_res.status_code == 200
    assert rej_res.json()["status"] == "REJECTED"
    _d, rej_headers = _login(client, "badcode_stu@example.com")
    assert client.get("/admission/status", headers=rej_headers).json()["decision_reason"] == "Unrecognized campus code"
    assert client.get("/curriculum/weeks", headers=rej_headers).status_code == 403

    # 4. Approve -> Suspend -> Reactivate -> College Transfer
    _signup_student(client, email="xfer_stu@example.com", reg_no="REG-XFER-1", college_code="CAMPUS-2026")
    xfer_app = client.get("/admin/admissions?search=xfer_stu@example.com", headers=head_headers).json()["items"][0]
    assert client.post(f"/admin/admissions/{xfer_app['id']}/approve", headers=head_headers).status_code == 200

    # Suspend blocks learning APIs (invalidates old token; even fresh login is 403 on learning)
    assert client.post(
        f"/admin/admissions/{xfer_app['id']}/suspend",
        json={"reason": "Semester audit hold"},
        headers=head_headers,
    ).status_code == 200
    _d2, susp_headers = _login(client, "xfer_stu@example.com")
    assert client.get("/admission/status", headers=susp_headers).json()["admission_status"] == "SUSPENDED"
    assert client.get("/plans", headers=susp_headers).status_code == 403

    # Reactivate restores access
    assert client.post(f"/admin/admissions/{xfer_app['id']}/reactivate", headers=head_headers).status_code == 200
    _d3, active_headers = _login(client, "xfer_stu@example.com")

    # Student cannot transfer themselves (403)
    stu_id = xfer_app["user_id"]
    assert client.post(
        f"/admin/students/{stu_id}/transfer-college",
        json={"target_college_id": c2.id, "reason": "Self transfer attempt"},
        headers=active_headers,
    ).status_code == 403

    # Head Admin transfers student cleanly with audit trail
    xfer_ok = client.post(
        f"/admin/students/{stu_id}/transfer-college",
        json={"target_college_id": c2.id, "reason": "Approved campus transfer"},
        headers=head_headers,
    )
    assert xfer_ok.status_code == 200
    assert xfer_ok.json()["college_id"] == c2.id
    audit_xfer = db_session.execute(
        select(AuditLog).where(
            AuditLog.action == "student_college_transferred",
            AuditLog.target_user_id == stu_id,
        )
    ).scalar_one_or_none()
    assert audit_xfer is not None
    assert audit_xfer.target_college_id == c2.id


# ---------------------------------------------------------------------------
# 2. COLLEGE-SPECIFIC DOMAIN ENABLEMENT & LEARNING SET RELEASES
# ---------------------------------------------------------------------------


def test_college_domain_and_set_releases_are_isolated_and_server_enforced(client, db_session):
    c2, _ = _setup_two_colleges_and_weeks(db_session)
    _head, head_headers = _make_admin(db_session, email="head_rel@example.com", role="head_admin")

    # Two approved students: one in College 1, one in College 22
    s1 = User(
        email="rel_c1@example.com",
        full_name="C1 Student",
        hashed_password=auth_service.hash_password("StrongPass!2026"),
        role="student",
        college_id=1,
        admission_status="APPROVED",
        university_registration_number="REG-REL-1",
        consent_given=True,
    )
    s2 = User(
        email="rel_c2@example.com",
        full_name="C2 Student",
        hashed_password=auth_service.hash_password("StrongPass!2026"),
        role="student",
        college_id=c2.id,
        admission_status="APPROVED",
        university_registration_number="REG-REL-2",
        consent_given=True,
    )
    db_session.add_all([s1, s2])
    db_session.flush()
    db_session.add_all([
        Profile(
            user_id=s1.id,
            college_name="Demo Institute of Technology",
            course="BCA",
            year_of_study=1,
            skills=["Python"],
            interests=["Backend"],
            target_role="Python Developer",
            domain_id=2,
            hours_per_week=10,
            onboarding_completed=True,
        ),
        Profile(
            user_id=s2.id,
            college_name=c2.name,
            course="BCA",
            year_of_study=1,
            skills=["Python"],
            interests=["Backend"],
            target_role="Python Developer",
            domain_id=2,
            hours_per_week=10,
            onboarding_completed=True,
        ),
    ])
    db_session.commit()

    _, h1 = _login(client, "rel_c1@example.com")
    _, h2 = _login(client, "rel_c2@example.com")

    # Initially Set 1 unlocked, Set 2 locked for both colleges -> direct API to Set 2 or Week 8 fails 403
    assert client.get("/curriculum/sets/1?domain_id=2", headers=h1).status_code == 200
    assert client.get("/curriculum/sets/2?domain_id=2", headers=h1).status_code == 403
    assert client.get("/curriculum/days/8/1?domain_id=2", headers=h1).status_code == 403
    assert client.get("/curriculum/days/8/1?domain_id=2", headers=h2).status_code == 403

    # Release next set (Set 2) ONLY for College 1
    rel_res = client.post("/admin/colleges/1/domains/2/release-next-set", headers=head_headers)
    assert rel_res.status_code == 200
    assert rel_res.json()["set_number"] == 2
    assert rel_res.json()["effective_unlocked"] is True

    # College 1 student gets automatic access to Set 2 & Week 8; College 2 remains locked!
    assert client.get("/curriculum/sets/2?domain_id=2", headers=h1).status_code == 200
    assert client.get("/curriculum/days/8/1?domain_id=2", headers=h1).status_code == 200
    assert client.get("/curriculum/sets/2?domain_id=2", headers=h2).status_code == 403
    assert client.get("/curriculum/days/8/1?domain_id=2", headers=h2).status_code == 403

    # Future scheduled Set 3 stays locked for College 1; past scheduled unlocks
    future = (datetime.now(timezone.utc) + timedelta(days=5)).isoformat()
    sched_res = client.put(
        "/admin/colleges/1/domains/2/sets/3",
        json={"status": "scheduled", "scheduled_release_at": future},
        headers=head_headers,
    )
    assert sched_res.status_code == 200
    assert sched_res.json()["status"] == "scheduled"
    assert sched_res.json()["effective_unlocked"] is False
    assert client.get("/curriculum/sets/3?domain_id=2", headers=h1).status_code == 403

    # Disable Domain 2 for College 1 ONLY -> College 1 student blocked on curriculum & diagnostic, College 2 unaffected
    dis_res = client.put("/admin/colleges/1/domains/2", json={"is_enabled": False}, headers=head_headers)
    assert dis_res.status_code == 200
    assert dis_res.json()["college_enabled"] is False

    assert client.get("/curriculum/weeks?domain_id=2", headers=h1).status_code == 403
    assert client.get("/curriculum/days/1/1?domain_id=2", headers=h1).status_code == 403
    assert client.post("/diagnostic/start-as-beginner", json={"domain_id": 2}, headers=h1).status_code == 403
    assert client.get("/curriculum/weeks?domain_id=2", headers=h2).status_code == 200

    # Verify College 1 access history includes domain toggle & set release audit entries
    overview = client.get("/admin/colleges/1/access", headers=head_headers).json()
    actions = [h["action"] for h in overview["history"]]
    assert "college_learning_set_unlocked" in actions
    assert "college_learning_set_scheduled" in actions
    assert "college_domain_disabled" in actions


# ---------------------------------------------------------------------------
# 3. CUI PERFORMANCE RANKINGS & TENANT ISOLATION
# ---------------------------------------------------------------------------


def test_cui_rankings_methodology_and_college_admin_isolation(client, db_session):
    c2, _ = _setup_two_colleges_and_weeks(db_session)
    _head, head_headers = _make_admin(db_session, email="head_rk@example.com", role="head_admin")
    _ca1, ca1_headers = _make_admin(db_session, email="ca1_rk@example.com", role="college_admin", college_id=1)

    w1 = db_session.execute(
        select(CurriculumWeek).where(CurriculumWeek.domain_id == 2, CurriculumWeek.week_number == 1)
    ).scalar_one()
    d1 = db_session.execute(select(CurriculumDay).where(CurriculumDay.week_id == w1.id)).scalars().first()
    c1_concept = db_session.execute(select(Concept).where(Concept.day_id == d1.id)).scalars().first()

    # College 1 Student A: ESTABLISHED CUI (has Transfer, Debug, Prediction, Retention -> verified mastered)
    stu_a = User(
        email="rk_a@example.com",
        full_name="Ananya Established",
        hashed_password=auth_service.hash_password("StrongPass!2026"),
        role="student",
        college_id=1,
        admission_status="APPROVED",
        university_registration_number="REG-RK-A",
        consent_given=True,
    )
    # College 1 Student B: High completion (day+concept done) but ZERO CUI evidence -> INSUFFICIENT_EVIDENCE
    stu_b = User(
        email="rk_b@example.com",
        full_name="Bharat CompletionOnly",
        hashed_password=auth_service.hash_password("StrongPass!2026"),
        role="student",
        college_id=1,
        admission_status="APPROVED",
        university_registration_number="REG-RK-B",
        consent_given=True,
    )
    # College 2 Student C: High CUI in College 2 -> MUST NEVER leak to College 1 Admin
    stu_c = User(
        email="rk_c@example.com",
        full_name="Chetan SiblingCollege",
        hashed_password=auth_service.hash_password("StrongPass!2026"),
        role="student",
        college_id=c2.id,
        admission_status="APPROVED",
        university_registration_number="REG-RK-C",
        consent_given=True,
    )
    # College 1 Student D: PENDING_APPROVAL -> excluded from rankings
    stu_pending = User(
        email="rk_pend@example.com",
        full_name="Deepa Pending",
        hashed_password=auth_service.hash_password("StrongPass!2026"),
        role="student",
        college_id=1,
        admission_status="PENDING_APPROVAL",
        university_registration_number="REG-RK-P",
        consent_given=True,
    )
    db_session.add_all([stu_a, stu_b, stu_c, stu_pending])
    db_session.flush()

    for s, cid_name in ((stu_a, "Demo Institute of Technology"), (stu_b, "Demo Institute of Technology"), (stu_c, c2.name)):
        db_session.add(
            Profile(
                user_id=s.id,
                college_name=cid_name,
                course="BCA",
                year_of_study=1,
                skills=["Python"],
                interests=["Backend"],
                target_role="Python Developer",
                domain_id=2,
                hours_per_week=10,
                onboarding_completed=True,
            )
        )

    db_session.add_all([
        ConceptUnderstandingRecord(
            user_id=stu_a.id,
            concept_id=c1_concept.id,
            transfer_score=0.90,
            debug_score=0.88,
            prediction_score=0.85,
            retention_score=0.92,
            cui=0.889,
            mastery_status="VERIFIED_MASTERED",
        ),
        ConceptUnderstandingRecord(
            user_id=stu_c.id,
            concept_id=c1_concept.id,
            transfer_score=0.95,
            debug_score=0.95,
            prediction_score=0.95,
            retention_score=0.95,
            cui=0.95,
            mastery_status="VERIFIED_MASTERED",
        ),
        StudentConceptProgress(user_id=stu_b.id, concept_id=c1_concept.id, status="completed"),
        StudentDayProgress(user_id=stu_b.id, day_id=d1.id, status="completed"),
    ])
    db_session.commit()

    # College Admin cannot request another college's rankings
    assert client.get(f"/college-admin/rankings?college_id={c2.id}", headers=ca1_headers).status_code == 403

    # College Admin sees only College 1 approved students, sorted understanding-first
    ca_res = client.get("/college-admin/rankings?domain_id=2", headers=ca1_headers)
    assert ca_res.status_code == 200
    data = ca_res.json()
    assert data["college_id"] == 1
    assert data["methodology"]["cui_weights"] == {
        "transfer": 0.35,
        "debug": 0.25,
        "prediction": 0.20,
        "retention": 0.20,
    }
    names = [r["full_name"] for r in data["rankings"]]
    assert "Chetan SiblingCollege" not in names
    assert "Deepa Pending" not in names
    assert names == ["Ananya Established", "Bharat CompletionOnly"]
    assert data["rankings"][0]["evidence_status"] == "ESTABLISHED"
    assert data["rankings"][0]["is_provisional"] is False
    assert data["rankings"][1]["evidence_status"] == "INSUFFICIENT_EVIDENCE"
    assert data["rankings"][1]["is_provisional"] is True
    assert data["rankings"][1]["avg_cui"] is None  # never fabricated!

    # Head Admin sees cross-college comparison and can filter by college & domain
    ha_all = client.get("/admin/rankings?domain_id=2", headers=head_headers)
    assert ha_all.status_code == 200
    ha_data = ha_all.json()
    comp_ids = [c["college_id"] for c in ha_data["college_comparisons"]]
    assert c2.id in comp_ids and 1 in comp_ids
    # College 2 leads College 1 in Python Developer CUI
    assert ha_data["college_comparisons"][0]["college_id"] == c2.id
    assert [r["full_name"] for r in ha_data["student_rankings"]] == [
        "Chetan SiblingCollege",
        "Ananya Established",
        "Bharat CompletionOnly",
    ]

    ha_filtered = client.get(f"/admin/rankings?college_id=1&domain_id=2", headers=head_headers).json()
    assert len(ha_filtered["college_comparisons"]) == 1
    assert ha_filtered["college_comparisons"][0]["college_id"] == 1
    assert all(r["college_id"] == 1 for r in ha_filtered["student_rankings"])


def test_rankings_with_completed_diagnostic_tests(client, db_session):
    """Regression test: completed DiagnosticTest records must resolve DiagnosticTest.percentage cleanly
    on both /admin/rankings and /college-admin/rankings without changing CUI methodology."""
    c2, _ = _setup_two_colleges_and_weeks(db_session)
    _head, head_headers = _make_admin(db_session, email="head_diag@example.com", role="head_admin")
    _ca1, ca1_headers = _make_admin(db_session, email="ca1_diag@example.com", role="college_admin", college_id=1)

    w1 = db_session.execute(
        select(CurriculumWeek).where(CurriculumWeek.domain_id == 2, CurriculumWeek.week_number == 1)
    ).scalar_one()
    d1 = db_session.execute(select(CurriculumDay).where(CurriculumDay.week_id == w1.id)).scalars().first()
    c1_concept = db_session.execute(select(Concept).where(Concept.day_id == d1.id)).scalars().first()

    test_set = TestSet(domain_id=2, name="Regression Set", status="published")
    db_session.add(test_set)
    db_session.flush()

    stu_cui = User(
        email="diag_cui@example.com",
        full_name="Meera Verified",
        hashed_password=auth_service.hash_password("StrongPass!2026"),
        role="student",
        college_id=1,
        admission_status="APPROVED",
        university_registration_number="REG-DG-1",
        consent_given=True,
    )
    stu_diag_only = User(
        email="diag_only@example.com",
        full_name="Rohan DiagnosticOnly",
        hashed_password=auth_service.hash_password("StrongPass!2026"),
        role="student",
        college_id=1,
        admission_status="APPROVED",
        university_registration_number="REG-DG-2",
        consent_given=True,
    )
    stu_col2 = User(
        email="diag_col2@example.com",
        full_name="Tara CollegeTwo",
        hashed_password=auth_service.hash_password("StrongPass!2026"),
        role="student",
        college_id=c2.id,
        admission_status="APPROVED",
        university_registration_number="REG-DG-3",
        consent_given=True,
    )
    db_session.add_all([stu_cui, stu_diag_only, stu_col2])
    db_session.flush()

    for s, cname in (
        (stu_cui, "Demo Institute of Technology"),
        (stu_diag_only, "Demo Institute of Technology"),
        (stu_col2, c2.name),
    ):
        db_session.add(
            Profile(
                user_id=s.id,
                college_name=cname,
                course="BCA",
                year_of_study=1,
                skills=["Python"],
                interests=["Backend"],
                target_role="Python Developer",
                domain_id=2,
                hours_per_week=10,
                onboarding_completed=True,
            )
        )

    db_session.add(
        ConceptUnderstandingRecord(
            user_id=stu_cui.id,
            concept_id=c1_concept.id,
            transfer_score=0.80,
            debug_score=0.75,
            prediction_score=0.85,
            retention_score=0.90,
            cui=0.8175,
            mastery_status="VERIFIED_MASTERED",
        )
    )

    now = datetime.now(timezone.utc)
    db_session.add_all([
        DiagnosticTest(
            user_id=stu_cui.id,
            domain_id=2,
            test_set_id=test_set.id,
            random_seed=101,
            is_completed=True,
            completed_at=now - timedelta(days=2),
            score=15,
            percentage=50.0,
        ),
        DiagnosticTest(
            user_id=stu_cui.id,
            domain_id=2,
            test_set_id=test_set.id,
            random_seed=102,
            is_completed=True,
            completed_at=now - timedelta(hours=1),
            score=21,
            percentage=73.34,
        ),
        DiagnosticTest(
            user_id=stu_diag_only.id,
            domain_id=2,
            test_set_id=test_set.id,
            random_seed=103,
            is_completed=True,
            completed_at=now - timedelta(hours=2),
            score=27,
            percentage=90.0,
        ),
        DiagnosticTest(
            user_id=stu_col2.id,
            domain_id=2,
            test_set_id=test_set.id,
            random_seed=104,
            is_completed=True,
            completed_at=now - timedelta(hours=1),
            score=18,
            percentage=60.0,
        ),
    ])
    db_session.commit()

    # Head Admin: unfiltered and domain-filtered rankings succeed with 200 OK
    for path in ("/admin/rankings", "/admin/rankings?domain_id=2"):
        res = client.get(path, headers=head_headers)
        assert res.status_code == 200, res.text
        payload = res.json()
        assert payload["methodology"]["cui_weights"] == {
            "transfer": 0.35,
            "debug": 0.25,
            "prediction": 0.20,
            "retention": 0.20,
        }
        by_name = {r["full_name"]: r for r in payload["student_rankings"]}
        assert by_name["Meera Verified"]["diagnostic_score"] == 73.3
        assert by_name["Rohan DiagnosticOnly"]["diagnostic_score"] == 90.0
        assert by_name["Rohan DiagnosticOnly"]["evidence_status"] == "INSUFFICIENT_EVIDENCE"
        assert by_name["Meera Verified"]["rank"] < by_name["Rohan DiagnosticOnly"]["rank"]
        assert by_name["Tara CollegeTwo"]["diagnostic_score"] == 60.0

    # College Admin: /college-admin/rankings succeeds and preserves college isolation
    assert client.get(f"/college-admin/rankings?college_id={c2.id}", headers=ca1_headers).status_code == 403
    for path in ("/college-admin/rankings", "/college-admin/rankings?domain_id=2"):
        ca_res = client.get(path, headers=ca1_headers)
        assert ca_res.status_code == 200, ca_res.text
        ca_data = ca_res.json()
        assert ca_data["college_id"] == 1
        ca_by_name = {r["full_name"]: r for r in ca_data["rankings"]}
        assert "Tara CollegeTwo" not in ca_by_name
        assert ca_by_name["Meera Verified"]["diagnostic_score"] == 73.3
        assert ca_by_name["Rohan DiagnosticOnly"]["diagnostic_score"] == 90.0
        assert ca_by_name["Rohan DiagnosticOnly"]["evidence_status"] == "INSUFFICIENT_EVIDENCE"
