import pytest
from datetime import datetime, timezone
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.main import app
from app.config import settings
from app.database import get_db, Base
from app.models.user import User
from app.models.college import College
from app.models.domain import Domain
from app.models.profile import Profile
from app.models.company import Company, HRAccessRequest, RecruitmentRequest, RecruitmentShortlist, ShortlistCandidate
from app.models.understanding import ConceptUnderstandingRecord
from app.models.curriculum import CurriculumWeek, CurriculumDay, Concept
from app.models.project import ProjectTemplate, StudentProject, ProjectCredential
from app.services import auth_service


@pytest.fixture
def db_session(tmp_path):
    db_file = tmp_path / "test_recruitment_workflow.db"
    test_engine = create_engine(
        f"sqlite:///{db_file}",
        connect_args={"check_same_thread": False},
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    db = TestingSessionLocal()
    try:
        # Seed minimal Curriculum hierarchy so Concept lookup succeeds in isolation
        dom = Domain(id=1, name="Full Stack Web Developer", description="Full stack engineering")
        db.add(dom)
        db.flush()
        wk = CurriculumWeek(id=1, domain_id=dom.id, week_number=1, title="Week 1", goal="Foundations")
        db.add(wk)
        db.flush()
        dy = CurriculumDay(
            id=1, week_id=wk.id, day_number=1, title="Day 1", goal="Core concepts",
            estimated_minutes=60, prepare_items=[], recap_questions=[], status="published",
        )
        db.add(dy)
        db.flush()
        c = Concept(
            id="concept_1", day_id=dy.id, order_index=1, title="REST API Fundamentals",
            estimated_minutes=15, is_core=True, difficulty="basic", tier="essential",
            content_blocks=[], status="published",
        )
        db.add(c)
        db.commit()
        yield db
    finally:
        db.close()
        test_engine.dispose()


@pytest.fixture
def isolated_client(db_session: Session, monkeypatch):
    monkeypatch.setattr(settings, "AI_MOCK_MODE", True)
    monkeypatch.setattr("app.services.plan_service.is_mock_mode_active", lambda: True)

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


def create_test_token(user: User) -> str:
    return auth_service.create_access_token(user.id)


def test_recruitment_workflow_complete(db_session: Session, isolated_client: TestClient):
    client = isolated_client
    timestamp = int(datetime.now(timezone.utc).timestamp())

    # 1. Setup Colleges
    college_a = College(name=f"IIT Bombay {timestamp}", college_code=f"IITB-{timestamp}", city="Mumbai")
    college_b = College(name=f"NIT Trichy {timestamp}", college_code=f"NITT-{timestamp}", city="Tiruchirappalli")
    db_session.add_all([college_a, college_b])
    db_session.commit()
    db_session.refresh(college_a)
    db_session.refresh(college_b)

    # 2. Setup Admin User
    admin = User(
        email=f"admin_{timestamp}@opportunity.ai",
        hashed_password=auth_service.hash_password("adminpass123"),
        full_name="Platform Head Admin",
        role="head_admin",
        is_active=True,
    )
    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)
    admin_token = create_test_token(admin)
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # 3. Setup Students with Real Evidence
    student_a = User(
        email=f"student_a_{timestamp}@iitb.ac.in",
        hashed_password=auth_service.hash_password("studentpass123"),
        full_name="Alice Sharma",
        role="student",
        college_id=college_a.id,
        is_active=True,
    )
    student_b = User(
        email=f"student_b_{timestamp}@nitt.ac.in",
        hashed_password=auth_service.hash_password("studentpass123"),
        full_name="Bob Patel",
        role="student",
        college_id=college_b.id,
        is_active=True,
    )
    db_session.add_all([student_a, student_b])
    db_session.commit()
    db_session.refresh(student_a)
    db_session.refresh(student_b)

    # Profiles & Evidence
    profile_a = Profile(
        user_id=student_a.id,
        college_name=college_a.name,
        course="B.Tech Computer Science",
        year_of_study=4,
        hours_per_week=20,
        interests=["Web Development", "Cloud"],
        target_role="Full Stack Developer",
        skills=["Python", "React", "SQL", "Git"],
        self_rated_skills=[{"skill": "Python", "rating": 5}, {"skill": "React", "rating": 4}, {"skill": "SQL", "rating": 4}],
    )
    profile_b = Profile(
        user_id=student_b.id,
        college_name=college_b.name,
        course="B.Tech Information Technology",
        year_of_study=4,
        hours_per_week=20,
        interests=["Backend Systems"],
        target_role="Java Backend Engineer",
        skills=["Java", "Spring Boot", "SQL", "Docker"],
        self_rated_skills=[{"skill": "Java", "rating": 5}, {"skill": "Spring Boot", "rating": 4}],
    )
    db_session.add_all([profile_a, profile_b])

    # Understanding / CUI Records
    first_concept = db_session.query(Concept).first()
    cid = first_concept.id if first_concept else "concept_1"

    cui_a = ConceptUnderstandingRecord(
        user_id=student_a.id,
        concept_id=cid,
        cui=0.88,
        mastery_status="VERIFIED_MASTERED",
    )
    cui_b = ConceptUnderstandingRecord(
        user_id=student_b.id,
        concept_id=cid,
        cui=0.92,
        mastery_status="VERIFIED_MASTERED",
    )
    db_session.add_all([cui_a, cui_b])

    # Project template
    template = ProjectTemplate(
        domain_id=1,
        slug=f"capstone-proj-{timestamp}",
        title="Full Stack Capstone System",
        difficulty_level=2,
        tier="intermediate",
        summary="End to end enterprise web platform",
        problem_statement="Build and test full stack app",
    )
    db_session.add(template)
    db_session.commit()
    db_session.refresh(template)

    # Practical Projects & Credentials for Alice
    proj_a = StudentProject(
        user_id=student_a.id,
        template_id=template.id,
        status="completed",
        rubric_scores={"code_quality": 95, "testing": 90},
    )
    db_session.add(proj_a)
    db_session.commit()
    db_session.refresh(proj_a)

    cred_a = ProjectCredential(
        credential_id=f"urn:uuid:cred-alice-{timestamp}",
        student_project_id=proj_a.id,
        key_id="k1",
        project_template_version=1,
        test_suite_version="v1.0.0",
        user_public_id=str(student_a.id),
        evidence_digest="sha256:abc12345",
        test_results_digest="sha256:pass123",
        rubric_evidence_digest="sha256:rubric123",
        verification_tier="CRYPTOGRAPHIC_PROOF",
        canonical_payload="{}",
        hmac_signature="sig_alice_proof_123",
        expires_at=datetime.now(timezone.utc),
    )
    db_session.add(cred_a)
    db_session.commit()

    student_a_token = create_test_token(student_a)
    student_a_headers = {"Authorization": f"Bearer {student_a_token}"}

    # ========================================================================
    # 4. HR Registration & RBAC Gate Check
    # ========================================================================
    hr_reg_payload = {
        "name": f"Sarah HR {timestamp}",
        "email": f"hr_{timestamp}@techcorp.com",
        "password": "securehrpass123",
        "company_name": f"TechCorp Global {timestamp}",
        "contact_phone": "+91 9876543210",
        "company_website": "https://techcorp.example.com",
        "industry": "Software Engineering",
        "consent_given": True,  # M-SEC-16 (Batch C): HR consent required
    }
    reg_res = client.post("/recruitment/hr-signup", json=hr_reg_payload)
    assert reg_res.status_code == 201
    hr_req_data = reg_res.json()
    assert hr_req_data["status"] == "pending"
    assert hr_req_data["official_email"] == hr_reg_payload["email"]

    # Verify user created with role 'hr_pending'
    hr_user_id = hr_req_data["user_id"]
    hr_user = db_session.get(User, hr_user_id)
    assert hr_user is not None
    assert hr_user.role == "hr_pending"

    # Verify 'hr_pending' cannot access HR dashboard or create jobs (RBAC check)
    hr_pending_token = create_test_token(hr_user)
    hr_pending_headers = {"Authorization": f"Bearer {hr_pending_token}"}

    forbidden_res = client.get("/recruitment/hr/dashboard", headers=hr_pending_headers)
    assert forbidden_res.status_code == 403, "Pending HR must be forbidden from HR dashboard"

    # Verify student cannot access HR dashboard
    student_forbidden = client.get("/recruitment/hr/dashboard", headers=student_a_headers)
    assert student_forbidden.status_code == 403, "Student must be forbidden from HR dashboard"

    # ========================================================================
    # 5. Admin Approves HR Access
    # ========================================================================
    admin_list_reqs = client.get("/recruitment/admin/hr-requests", headers=admin_headers)
    assert admin_list_reqs.status_code == 200
    assert any(r["id"] == hr_req_data["id"] for r in admin_list_reqs.json())

    approve_res = client.post(
        f"/recruitment/admin/hr-requests/{hr_req_data['id']}/approve",
        headers=admin_headers,
        json={"admin_notes": "Verified business entity."},
    )
    assert approve_res.status_code == 200
    assert approve_res.json()["status"] == "approved"

    # User is now promoted to 'hr'
    db_session.refresh(hr_user)
    assert hr_user.role == "hr"

    # HR token now has full access
    hr_token = create_test_token(hr_user)
    hr_headers = {"Authorization": f"Bearer {hr_token}"}

    hr_dash = client.get("/recruitment/hr/dashboard", headers=hr_headers)
    assert hr_dash.status_code == 200
    assert hr_dash.json()["active_requests_count"] == 0

    # ========================================================================
    # 6. AI JD Parsing
    # ========================================================================
    jd_raw = """
    We are seeking a Full Stack Software Engineer to build scalable cloud web applications.
    Responsibilities:
    - Develop responsive web applications using React and Python.
    - Design and maintain relational databases using SQL and PostgreSQL.
    - Write robust unit tests and participate in code reviews.
    - Collaborate with product designers and engineering teams.
    Requirements:
    - Strong proficiency in Python, React, SQL, Git, and REST APIs.
    - Familiarity with Docker and Linux is a plus.
    - Bachelor's in Computer Science or related degree. Fresher or 0-1 years experience.
    """
    parse_res = client.post(
        "/recruitment/analyze-jd",
        headers=hr_headers,
        json={"job_title": "Full Stack Engineer", "jd_text": jd_raw},
    )
    assert parse_res.status_code == 200
    parsed = parse_res.json()
    assert "Python" in parsed["required_skills"]
    assert "React" in parsed["required_skills"]
    assert "SQL" in parsed["required_skills"]
    assert len(parsed["responsibilities"]) >= 3

    # ========================================================================
    # 7. Create Job Posting with Specific College Scope
    # ========================================================================
    # Create request scoped specifically to College A (IIT Bombay)
    job_payload_scoped = {
        "title": "Graduate Full Stack Engineer",
        "description": jd_raw,
        "location": "Bengaluru / Hybrid",
        "employment_type": "full_time",
        "deadline": "2026-12-31",
        "college_scope": "specific",
        "target_college_id": college_a.id,
        "required_skills": ["Python", "React", "SQL", "Git"],
        "optional_skills": ["Docker", "Linux"],
        "tools_technologies": ["Git", "PostgreSQL", "Docker"],
        "responsibilities": parsed["responsibilities"],
        "matching_threshold": 30.0,
    }
    job_scoped_res = client.post("/recruitment/requests", headers=hr_headers, json=job_payload_scoped)
    assert job_scoped_res.status_code == 200
    job_scoped = job_scoped_res.json()
    assert job_scoped["college_scope"] == "specific"
    assert job_scoped["target_college_id"] == college_a.id

    # Test Candidate Matching: ONLY College A students should appear!
    scoped_matches_res = client.get(f"/recruitment/requests/{job_scoped['id']}/candidates", headers=hr_headers)
    assert scoped_matches_res.status_code == 200
    scoped_candidates = scoped_matches_res.json()
    assert len(scoped_candidates) >= 1
    assert all(c["college_id"] == college_a.id for c in scoped_candidates), "College scope 'specific' must only return target college candidates"
    assert any(c["student_id"] == student_a.id for c in scoped_candidates)
    assert not any(c["student_id"] == student_b.id for c in scoped_candidates), "Student from College B must be excluded under specific college scope"

    # Create request with "all" colleges scope
    job_payload_all = dict(job_payload_scoped)
    job_payload_all["college_scope"] = "all"
    job_payload_all["target_college_id"] = None
    job_all_res = client.post("/recruitment/requests", headers=hr_headers, json=job_payload_all)
    assert job_all_res.status_code == 200
    job_all = job_all_res.json()

    all_matches_res = client.get(f"/recruitment/requests/{job_all['id']}/candidates", headers=hr_headers)
    assert all_matches_res.status_code == 200
    all_candidates = all_matches_res.json()
    # Both students should be eligible under "all" colleges scope
    student_ids_in_all = [c["student_id"] for c in all_candidates]
    assert student_a.id in student_ids_in_all
    assert student_b.id in student_ids_in_all

    # Inspect Explainable Matching Evidence on Alice
    alice_match = next(c for c in scoped_candidates if c["student_id"] == student_a.id)
    assert alice_match["match_score"] >= 60.0
    assert len(alice_match["matched_skills"]) >= 3
    assert len(alice_match["match_reasons"]) >= 1
    assert alice_match["verified_credentials_count"] == 1

    # ========================================================================
    # 8. HR Submits Shortlist & Admin Shortlist Approval
    # ========================================================================
    submit_sl_res = client.post(
        f"/recruitment/requests/{job_scoped['id']}/shortlist",
        headers=hr_headers,
        json={"student_ids": [student_a.id], "notes": "Top recommended talent from IIT Bombay."},
    )
    assert submit_sl_res.status_code == 200
    shortlist_data = submit_sl_res.json()
    assert shortlist_data["status"] == "pending_admin_approval"
    shortlist_id = shortlist_data["id"]

    # Verify HR cannot access candidate portfolio BEFORE admin approval
    unauthorized_portfolio = client.get(f"/recruitment/candidates/{student_a.id}/portfolio", headers=hr_headers)
    assert unauthorized_portfolio.status_code == 403, "HR must not access portfolio before admin shortlist approval"

    # Admin reviews and modifies shortlist: tests adding Bob then approving
    admin_review_res = client.post(
        f"/recruitment/admin/shortlists/{shortlist_id}/review",
        headers=admin_headers,
        json={"action": "approve", "admin_notes": "Approved for campus drive."},
    )
    assert admin_review_res.status_code == 200
    assert admin_review_res.json()["status"] == "approved"

    # Now HR CAN access candidate portfolio
    authorized_portfolio = client.get(f"/recruitment/candidates/{student_a.id}/portfolio", headers=hr_headers)
    assert authorized_portfolio.status_code == 200
    port_data = authorized_portfolio.json()
    assert port_data["student_id"] == student_a.id
    assert port_data["college_name"] == college_a.name
    assert port_data["cui_score"] > 0
    assert len(port_data["verified_credentials"]) == 1

    # ========================================================================
    # 9. Online Assessment Invitation
    # ========================================================================
    assessment_payload = {
        "title": "Full Stack Coding Evaluation",
        "description": "Solve 2 algorithm problems and 1 React debugging scenario.",
        "external_url": "https://hackerrank.com/test-challenge-123",
        "instructions": "Complete within 90 minutes. Plagiarism is monitored.",
        "deadline": "2026-11-30 23:59 IST",
        "candidate_ids": [student_a.id],
    }
    assm_res = client.post(f"/recruitment/requests/{job_scoped['id']}/assessments", headers=hr_headers, json=assessment_payload)
    assert assm_res.status_code == 200
    assm_data = assm_res.json()
    assert assm_data["external_url"] == assessment_payload["external_url"]
    assert len(assm_data["invites"]) == 1
    assert assm_data["invites"][0]["student_id"] == student_a.id

    # ========================================================================
    # 10. HR Interview Scheduling
    # ========================================================================
    interview_payload = {
        "student_id": student_a.id,
        "round_title": "Round 1: System Design & Coding Defense",
        "interview_date": "2026-11-25",
        "interview_time": "14:00 IST",
        "mode": "online",
        "meeting_link_or_location": "https://meet.google.com/abc-defg-hij",
        "instructions": "Be ready to share your screen and walk through your practical milestone project.",
    }
    itv_res = client.post(f"/recruitment/requests/{job_scoped['id']}/interviews", headers=hr_headers, json=interview_payload)
    assert itv_res.status_code == 200
    itv_data = itv_res.json()
    assert itv_data["status"] == "scheduled"
    assert itv_data["student_id"] == student_a.id

    # Update/reschedule interview
    patch_res = client.patch(
        f"/recruitment/interviews/{itv_data['id']}",
        headers=hr_headers,
        json={"interview_time": "15:30 IST", "status": "rescheduled"},
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["interview_time"] == "15:30 IST"
    assert patch_res.json()["status"] == "rescheduled"

    # ========================================================================
    # 11. Student Recruitment Hub, Preparation Roadmap & Tailored Resume
    # ========================================================================
    student_dash = client.get("/recruitment/student/dashboard", headers=student_a_headers)
    assert student_dash.status_code == 200
    s_data = student_dash.json()
    assert len(s_data["shortlisted_jobs"]) >= 1
    assert len(s_data["upcoming_assessments"]) >= 1
    assert len(s_data["upcoming_interviews"]) >= 1

    # Roadmap
    roadmap_res = client.get(f"/recruitment/student/jobs/{job_scoped['id']}/preparation-roadmap", headers=student_a_headers)
    assert roadmap_res.status_code == 200
    roadmap_data = roadmap_res.json()
    assert "modules" in roadmap_data["roadmap"]
    assert len(roadmap_data["roadmap"]["modules"]) >= 3

    # Update checklist
    chk_res = client.put(
        f"/recruitment/student/jobs/{job_scoped['id']}/checklist",
        headers=student_a_headers,
        json={"checklist_state": {"review_jd_requirements": True, "revise_core_skills": True}},
    )
    assert chk_res.status_code == 200
    assert chk_res.json()["checklist_state"]["review_jd_requirements"] is True

    # Tailored Resume (Strictly Factual)
    resume_res = client.get(f"/recruitment/student/jobs/{job_scoped['id']}/tailored-resume", headers=student_a_headers)
    assert resume_res.status_code == 200
    r_data = resume_res.json()
    assert r_data["student_name"] == "Alice Sharma"
    assert "Python" in r_data["highlighted_skills"]
    assert len(r_data["verified_credentials"]) == 1
    assert r_data["education"]["institution"] == college_a.name

    # Student Approves Resume
    appr_res = client.post(f"/recruitment/student/jobs/{job_scoped['id']}/approve-resume", headers=student_a_headers)
    assert appr_res.status_code == 200
    assert appr_res.json()["approved"] is True
