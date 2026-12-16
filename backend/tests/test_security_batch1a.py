"""Isolated HTTP Security Regression Tests for OpportunityAI Main — Batch 1A Residual Authorization Fixes."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.config import settings
from app.database import Base, get_db
import app.models  # noqa: F401
from app.main import app
from app.models.college import College
from app.models.company import (
    Company,
    HRAccessRequest,
    JobPosting,
    RecruitmentRequest,
    RecruitmentShortlist,
    ShortlistCandidate,
    StudentRecruitmentMockInterview,
    StudentRecruitmentPreparation,
    StudentRecruitmentTopicProgress,
)
from app.models.domain import Domain
from app.models.idea_board import BoardComment, BoardIdea, Report
from app.models.profile import Profile
from app.models.project import ProjectMilestoneAttempt, ProjectTemplate, StudentProject
from app.models.user import User
from app.services.auth_service import create_access_token, hash_password


def _auth(user: User) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token(subject=str(user.id))}"}


@pytest.fixture()
def batch1a_env():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()

    c1 = College(id=1, name="Alpha Institute", city="Pune", college_code="ALPHA-101", status="active")
    c2 = College(id=2, name="Beta University", city="Jaipur", college_code="BETA-202", status="active")
    d1 = Domain(id=1, name="Python Developer", description="Python track")
    db.add_all([c1, c2, d1])
    db.flush()

    tpl = ProjectTemplate(
        id=1,
        domain_id=1,
        slug="batch1a-api-proj",
        title="Batch 1A API Capstone",
        difficulty_level=2,
        tier="intermediate",
        summary="Build API",
        problem_statement="Build REST API",
        rubrics={"correctness": 1.0},
        milestones=[{"title": "M1", "description": "Setup"}],
        is_active=True,
    )
    db.add(tpl)

    pw = hash_password("StrongPass!123")
    head_admin = User(id=1, email="head@opp.ai", hashed_password=pw, full_name="Head Admin", role="head_admin", consent_given=True, is_active=True)
    ca1 = User(id=2, email="ca1@alpha.edu", hashed_password=pw, full_name="Alpha Admin", role="college_admin", college_id=1, consent_given=True, is_active=True)
    ca2 = User(id=3, email="ca2@beta.edu", hashed_password=pw, full_name="Beta Admin", role="college_admin", college_id=2, consent_given=True, is_active=True)
    s1 = User(id=4, email="s1@alpha.edu", hashed_password=pw, full_name="Alice Alpha", role="student", college_id=1, consent_given=True, is_active=True)
    s1_peer = User(id=5, email="s1b@alpha.edu", hashed_password=pw, full_name="Aaron Alpha", role="student", college_id=1, consent_given=True, is_active=True)
    s2 = User(id=6, email="s2@beta.edu", hashed_password=pw, full_name="Bob Beta", role="student", college_id=2, consent_given=True, is_active=True)
    hr1 = User(id=7, email="hr1@acme.com", hashed_password=pw, full_name="HR Acme", role="hr", consent_given=True, is_active=True)
    hr2 = User(id=8, email="hr2@rival.com", hashed_password=pw, full_name="HR Rival", role="hr", consent_given=True, is_active=True)
    hr_new = User(id=9, email="hrnew@freshco.com", hashed_password=pw, full_name="HR Fresh", role="hr", consent_given=True, is_active=True)
    hr_pending = User(id=10, email="pending@newco.com", hashed_password=pw, full_name="HR Pending", role="hr_pending", consent_given=True, is_active=True)
    db.add_all([head_admin, ca1, ca2, s1, s1_peer, s2, hr1, hr2, hr_new, hr_pending])
    db.flush()

    db.add_all([
        Profile(user_id=4, college_name="Alpha Institute", year_of_study=2, hours_per_week=15, course="BCA", domain_id=1, target_role="Python Developer", skills=["Python", "SQL"]),
        Profile(user_id=5, college_name="Alpha Institute", year_of_study=2, hours_per_week=12, course="BCA", domain_id=1, target_role="Python Developer", skills=["Python"]),
        Profile(user_id=6, college_name="Beta University", year_of_study=2, hours_per_week=15, course="MCA", domain_id=1, target_role="Python Developer", skills=["Python"]),
    ])

    db.add(
        HRAccessRequest(
            id=1,
            user_id=10,
            company_name="NewCo Pvt Ltd",
            hr_name="HR Pending",
            official_email="pending@newco.com",
            contact_phone="+91-9999900000",
            company_website="https://newco.example",
            industry="Software",
            status="pending",
        )
    )

    comp1 = Company(id=1, name="Acme Corp", slug="acme", website="https://acme.example", industry="Tech", description="Acme", created_by_user_id=7, is_verified=True)
    comp2 = Company(id=2, name="Rival Corp", slug="rival", website="https://rival.example", industry="Tech", description="Rival", created_by_user_id=8, is_verified=True)
    db.add_all([comp1, comp2])
    db.flush()

    job1 = JobPosting(id=1, company_id=1, title="Acme Intern", slug="acme-intern", domain_id=1, description="Python intern", required_skills=["Python"], status="active")
    db.add(job1)

    req1 = RecruitmentRequest(
        id=1, company_id=1, hr_user_id=7, title="Acme Drive 1",
        description="Python backend internship drive at Alpha Institute",
        location="Remote", college_scope="specific", target_college_id=1,
        domain_id=1, required_skills=["Python", "SQL"], matching_threshold=10.0, status="active",
    )
    req2 = RecruitmentRequest(
        id=2, company_id=2, hr_user_id=8, title="Rival Drive 2",
        description="Pending shortlist drive for s2 only",
        location="Remote", college_scope="specific", target_college_id=2,
        domain_id=1, required_skills=["Python"], matching_threshold=10.0, status="active",
    )
    req3 = RecruitmentRequest(
        id=3, company_id=2, hr_user_id=8, title="Rival Approved Drive 3",
        description="Approved shortlist drive exclusively for s2",
        location="Remote", college_scope="specific", target_college_id=2,
        domain_id=1, required_skills=["SQL"], matching_threshold=10.0, status="active",
    )
    req4 = RecruitmentRequest(
        id=4, company_id=1, hr_user_id=7, title="Acme Second Drive 4",
        description="Second approved drive for s1",
        location="Remote", college_scope="specific", target_college_id=1,
        domain_id=1, required_skills=["FastAPI"], matching_threshold=10.0, status="active",
    )
    req_declined = RecruitmentRequest(
        id=5, company_id=1, hr_user_id=7, title="Acme Declined Drive 5",
        description="Drive where s1 declined participation",
        location="Remote", college_scope="specific", target_college_id=1,
        domain_id=1, required_skills=["Python"], matching_threshold=10.0, status="active",
    )
    db.add_all([req1, req2, req3, req4, req_declined])
    db.flush()

    sl1 = RecruitmentShortlist(id=1, recruitment_request_id=1, company_id=1, submitted_by_hr_id=7, status="approved")
    sl2 = RecruitmentShortlist(id=2, recruitment_request_id=2, company_id=2, submitted_by_hr_id=8, status="pending_admin_approval")
    sl3 = RecruitmentShortlist(id=3, recruitment_request_id=3, company_id=2, submitted_by_hr_id=8, status="approved")
    sl4 = RecruitmentShortlist(id=4, recruitment_request_id=4, company_id=1, submitted_by_hr_id=7, status="approved")
    sl5 = RecruitmentShortlist(id=5, recruitment_request_id=5, company_id=1, submitted_by_hr_id=7, status="approved")
    db.add_all([sl1, sl2, sl3, sl4, sl5])
    db.flush()

    db.add_all([
        ShortlistCandidate(shortlist_id=1, recruitment_request_id=1, student_id=4, match_score=91.0, status="approved"),
        ShortlistCandidate(shortlist_id=2, recruitment_request_id=2, student_id=6, match_score=85.0, status="proposed"),
        ShortlistCandidate(shortlist_id=3, recruitment_request_id=3, student_id=6, match_score=88.0, status="approved"),
        ShortlistCandidate(shortlist_id=4, recruitment_request_id=4, student_id=4, match_score=86.0, status="approved"),
        ShortlistCandidate(shortlist_id=5, recruitment_request_id=5, student_id=4, match_score=82.0, status="approved", student_consent="declined"),
    ])

    proj1 = StudentProject(id=1, user_id=4, template_id=1, status="in_progress")
    proj2 = StudentProject(id=2, user_id=6, template_id=1, status="in_progress")
    db.add_all([proj1, proj2])
    db.flush()

    att1 = ProjectMilestoneAttempt(
        id=1, student_project_id=1, milestone_index=0, milestone_version=1,
        test_suite_version="v1.0.0", passed=True, functional_score=100.0, rubric_score=95.0,
    )
    att2 = ProjectMilestoneAttempt(
        id=2, student_project_id=2, milestone_index=0, milestone_version=1,
        test_suite_version="v1.0.0", passed=True, functional_score=100.0, rubric_score=95.0,
    )
    db.add_all([att1, att2])

    idea1 = BoardIdea(
        id=1, college_id=1, author_id=4, title="Alpha Idea 1",
        problem="Shared lab scheduler for Alpha campus labs.",
        stage="concept", display_nickname="QuietFalcon", reveal_name=False,
        consent_featured=True, status="open",
    )
    idea2 = BoardIdea(
        id=2, college_id=1, author_id=5, title="Alpha Idea 2",
        problem="Peer mentoring matching board for Alpha students.",
        stage="concept", display_nickname="BrightOtter", reveal_name=False,
        consent_featured=True, status="open",
    )
    idea_beta = BoardIdea(
        id=3, college_id=2, author_id=6, title="Beta Idea 3",
        problem="Beta campus bus tracker idea.",
        stage="concept", display_nickname="SwiftHeron", reveal_name=False,
        consent_featured=True, status="open",
    )
    db.add_all([idea1, idea2, idea_beta])
    db.flush()

    comment_idea2 = BoardComment(id=1, idea_id=2, user_id=4, content="Great idea for mentoring!", status="visible")
    comment_beta = BoardComment(id=2, idea_id=3, user_id=6, content="Helpful bus tracking.", status="visible")
    db.add_all([comment_idea2, comment_beta])
    db.commit()

    def override_get_db():
        try:
            yield db
        finally:
            pass

    old_override = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = override_get_db
    prev_mock = settings.AI_MOCK_MODE
    settings.AI_MOCK_MODE = True

    with TestClient(app) as client:
        yield {
            "client": client,
            "db": db,
            "head_admin": head_admin,
            "ca1": ca1,
            "ca2": ca2,
            "s1": s1,
            "s1_peer": s1_peer,
            "s2": s2,
            "hr1": hr1,
            "hr2": hr2,
            "hr_new": hr_new,
            "job1": job1,
            "proj1": proj1,
            "proj2": proj2,
            "att1": att1,
            "att2": att2,
            "comment_idea2": comment_idea2,
            "comment_beta": comment_beta,
        }

    settings.AI_MOCK_MODE = prev_mock
    if old_override is not None:
        app.dependency_overrides[get_db] = old_override
    else:
        app.dependency_overrides.pop(get_db, None)
    db.close()
    engine.dispose()


def _assert_non_disclosing_404(resp):
    assert resp.status_code == 404
    assert resp.json()["detail"] == "Recruitment opportunity not found or not authorized."


def test_batch1a_student_recruitment_prep_idor_and_cross_drive_isolation(batch1a_env):
    c = batch1a_env["client"]
    db = batch1a_env["db"]
    s1, s1_peer, s2 = batch1a_env["s1"], batch1a_env["s1_peer"], batch1a_env["s2"]

    # 1. Legitimate shortlisted student workflow succeeds on req1
    roadmap = c.get("/recruitment/student/jobs/1/preparation-roadmap", headers=_auth(s1))
    assert roadmap.status_code == 200
    assert roadmap.json()["job_title"] == "Acme Drive 1"
    assert roadmap.json()["match_score"] == 91.0

    assert c.post("/recruitment/student/jobs/1/roadmap/generate", headers=_auth(s1)).status_code == 200
    assert c.put("/recruitment/student/jobs/1/checklist", json={"checklist_state": {"review_jd_requirements": True}}, headers=_auth(s1)).status_code == 200
    assert c.get("/recruitment/student/jobs/1/tailored-resume", headers=_auth(s1)).status_code == 200
    assert c.post("/recruitment/student/jobs/1/resume/generate", headers=_auth(s1)).status_code == 200
    assert c.put("/recruitment/student/jobs/1/resume", json={"professional_summary": "Verified Python engineer"}, headers=_auth(s1)).status_code == 200
    assert c.post("/recruitment/student/jobs/1/resume/regenerate-section", json={"section": "summary"}, headers=_auth(s1)).status_code == 200
    assert c.post(
        "/recruitment/student/jobs/1/resume/external-item",
        json={"title": "Open Source CLI", "role": "Contributor", "duration": "2026", "description": "CLI tool"},
        headers=_auth(s1),
    ).status_code == 200
    assert c.post("/recruitment/student/jobs/1/approve-resume", headers=_auth(s1)).status_code == 200
    assert c.get("/recruitment/student/jobs/1/topics/python", headers=_auth(s1)).status_code == 200
    assert c.post(
        "/recruitment/student/jobs/1/practice/submit",
        json={
            "topic_key": "sql",
            "question_id": "sql-q1",
            "submission": "SELECT customer_id, COUNT(order_id) FROM orders GROUP BY customer_id HAVING COUNT(order_id) > 3;",
        },
        headers=_auth(s1),
    ).status_code == 200
    assert c.get("/recruitment/student/jobs/1/project-defense", headers=_auth(s1)).status_code == 200

    mock_start = c.post("/recruitment/student/jobs/1/mock-interview/start?round_type=technical", headers=_auth(s1))
    assert mock_start.status_code == 200
    session_id = mock_start.json()["session_id"]

    mock_submit = c.post(
        "/recruitment/student/jobs/1/mock-interview/submit",
        json={"session_id": session_id, "question_index": 0, "answer": "I evaluate latency vs consistency, add structured observability, and profile query plans before caching."},
        headers=_auth(s1),
    )
    assert mock_submit.status_code == 200
    assert c.get(f"/recruitment/student/jobs/1/mock-interview/{session_id}", headers=_auth(s1)).status_code == 200

    # 2. Cross-drive request_id access by authorized student (req1 session used under req4) must fail
    assert c.post(
        "/recruitment/student/jobs/4/mock-interview/submit",
        json={"session_id": session_id, "question_index": 0, "answer": "Cross drive session tampering attempt."},
        headers=_auth(s1),
    ).status_code == 404
    assert c.get(f"/recruitment/student/jobs/4/mock-interview/{session_id}", headers=_auth(s1)).status_code == 404

    prep_before = db.execute(select(func.count(StudentRecruitmentPreparation.id))).scalar_one()
    prog_before = db.execute(select(func.count(StudentRecruitmentTopicProgress.id))).scalar_one()
    mock_before = db.execute(select(func.count(StudentRecruitmentMockInterview.id))).scalar_one()

    # 3. Unauthorized cases must all return identical non-disclosing 404:
    #    - unshortlisted same-college peer on req1
    #    - s1 on req3 (approved for s2 only)
    #    - s1 on nonexistent 999999
    #    - s2 on req2 (pending shortlist approval only)
    #    - s1 on req5 (student_consent == "declined")
    unauthorized_targets = [
        (s1_peer, 1),
        (s1, 3),
        (s1, 999999),
        (s2, 2),
        (s1, 5),
    ]
    for actor, req_id in unauthorized_targets:
        hdr = _auth(actor)
        _assert_non_disclosing_404(c.get(f"/recruitment/student/jobs/{req_id}/preparation-roadmap", headers=hdr))
        _assert_non_disclosing_404(c.post(f"/recruitment/student/jobs/{req_id}/roadmap/generate", headers=hdr))
        _assert_non_disclosing_404(c.put(f"/recruitment/student/jobs/{req_id}/checklist", json={"checklist_state": {"review_jd_requirements": True}}, headers=hdr))
        _assert_non_disclosing_404(c.get(f"/recruitment/student/jobs/{req_id}/tailored-resume", headers=hdr))
        _assert_non_disclosing_404(c.post(f"/recruitment/student/jobs/{req_id}/resume/generate", headers=hdr))
        _assert_non_disclosing_404(c.put(f"/recruitment/student/jobs/{req_id}/resume", json={"professional_summary": "x"}, headers=hdr))
        _assert_non_disclosing_404(c.post(f"/recruitment/student/jobs/{req_id}/resume/regenerate-section", json={"section": "summary"}, headers=hdr))
        _assert_non_disclosing_404(c.post(f"/recruitment/student/jobs/{req_id}/resume/external-item", json={"title": "T", "role": "R", "duration": "D", "description": "X"}, headers=hdr))
        _assert_non_disclosing_404(c.post(f"/recruitment/student/jobs/{req_id}/approve-resume", headers=hdr))
        _assert_non_disclosing_404(c.get(f"/recruitment/student/jobs/{req_id}/topics/python", headers=hdr))
        _assert_non_disclosing_404(c.post(f"/recruitment/student/jobs/{req_id}/practice/submit", json={"topic_key": "sql", "question_id": "sql-q1", "submission": "SELECT 1 FROM orders GROUP BY customer_id;"}, headers=hdr))
        _assert_non_disclosing_404(c.get(f"/recruitment/student/jobs/{req_id}/project-defense", headers=hdr))
        _assert_non_disclosing_404(c.post(f"/recruitment/student/jobs/{req_id}/mock-interview/start?round_type=technical", headers=hdr))
        _assert_non_disclosing_404(c.post(f"/recruitment/student/jobs/{req_id}/mock-interview/submit", json={"session_id": session_id, "question_index": 0, "answer": "Tamper"}, headers=hdr))
        _assert_non_disclosing_404(c.get(f"/recruitment/student/jobs/{req_id}/mock-interview/{session_id}", headers=hdr))

    # Ensure zero state writes happened for unauthorized requests
    assert db.execute(select(func.count(StudentRecruitmentPreparation.id))).scalar_one() == prep_before
    assert db.execute(select(func.count(StudentRecruitmentTopicProgress.id))).scalar_one() == prog_before
    assert db.execute(select(func.count(StudentRecruitmentMockInterview.id))).scalar_one() == mock_before


def test_batch1a_hr_requests_restricted_to_head_admin(batch1a_env):
    c = batch1a_env["client"]
    head, ca1, ca2 = batch1a_env["head_admin"], batch1a_env["ca1"], batch1a_env["ca2"]
    s1, hr1 = batch1a_env["s1"], batch1a_env["hr1"]

    # College admins, students, and HRs must be denied global HR access request listing
    assert c.get("/recruitment/admin/hr-requests", headers=_auth(ca1)).status_code == 403
    assert c.get("/recruitment/admin/hr-requests", headers=_auth(ca2)).status_code == 403
    assert c.get("/recruitment/admin/hr-requests", headers=_auth(s1)).status_code == 403
    assert c.get("/recruitment/admin/hr-requests", headers=_auth(hr1)).status_code == 403
    # M-SEC-20 (Batch C): deprecated /api/recruitment alias mount was removed -> 404.
    assert c.get("/api/recruitment/admin/hr-requests", headers=_auth(ca1)).status_code == 404

    # Head admin retains global visibility
    res = c.get("/recruitment/admin/hr-requests", headers=_auth(head))
    assert res.status_code == 200
    rows = res.json()
    assert len(rows) == 1
    assert rows[0]["official_email"] == "pending@newco.com"


def test_batch1a_idea_report_target_consistency(batch1a_env):
    c = batch1a_env["client"]
    db = batch1a_env["db"]
    s1_peer = batch1a_env["s1_peer"]
    comment_idea2 = batch1a_env["comment_idea2"]
    comment_beta = batch1a_env["comment_beta"]

    before_count = db.execute(select(func.count(Report.id))).scalar_one()

    # Mismatched target_type='idea' target_id != route idea_id must be rejected cleanly
    bad_idea = c.post(
        "/ideas/1/report",
        json={"target_type": "idea", "target_id": 2, "reason": "spam", "details": "Target mismatch"},
        headers=_auth(s1_peer),
    )
    assert bad_idea.status_code == 400
    assert db.execute(select(func.count(Report.id))).scalar_one() == before_count

    # Comment belonging to another idea in same college must be rejected
    bad_comment = c.post(
        "/ideas/1/report",
        json={"target_type": "comment", "target_id": comment_idea2.id, "reason": "spam", "details": "Wrong parent idea"},
        headers=_auth(s1_peer),
    )
    assert bad_comment.status_code == 400
    assert db.execute(select(func.count(Report.id))).scalar_one() == before_count

    # Comment belonging to another college must return non-disclosing 404
    cross_college_comment = c.post(
        "/ideas/1/report",
        json={"target_type": "comment", "target_id": comment_beta.id, "reason": "spam"},
        headers=_auth(s1_peer),
    )
    assert cross_college_comment.status_code == 404
    assert db.execute(select(func.count(Report.id))).scalar_one() == before_count

    # Matching report target succeeds
    ok = c.post(
        "/ideas/1/report",
        json={"target_type": "idea", "target_id": 1, "reason": "inappropriate", "details": "Consistent target"},
        headers=_auth(s1_peer),
    )
    assert ok.status_code == 201
    assert ok.json()["target_type"] == "idea"
    assert ok.json()["target_id"] == 1
    assert db.execute(select(func.count(Report.id))).scalar_one() == before_count + 1


def test_batch1a_sec001_talent_positive_company_and_cross_company_job(batch1a_env):
    c = batch1a_env["client"]
    hr1, hr2, hr_new = batch1a_env["hr1"], batch1a_env["hr2"], batch1a_env["hr_new"]
    head, s1 = batch1a_env["head_admin"], batch1a_env["s1"]
    job1 = batch1a_env["job1"]

    # Positive HTTP test for authorized HR creating a company
    create_resp = c.post(
        "/api/talent/companies",
        json={
            "name": "FreshCo Labs",
            "slug": "freshco-labs",
            "website": "https://freshco.example",
            "industry": "Developer Tools",
            "description": "Engineering tooling platform",
        },
        headers=_auth(hr_new),
    )
    assert create_resp.status_code == 201
    assert create_resp.json()["slug"] == "freshco-labs"

    # Cross-company HR cannot inspect another company's job posting directly
    assert c.get(f"/api/talent/jobs/{job1.id}", headers=_auth(hr2)).status_code == 403
    # Owning HR, Head Admin, and students browsing active jobs are authorized
    assert c.get(f"/api/talent/jobs/{job1.id}", headers=_auth(hr1)).status_code == 200
    assert c.get(f"/api/talent/jobs/{job1.id}", headers=_auth(head)).status_code == 200
    assert c.get(f"/api/talent/jobs/{job1.id}", headers=_auth(s1)).status_code == 200


def test_batch1a_sec003_unauthorized_project_milestone_submit_http_403(batch1a_env):
    c = batch1a_env["client"]
    s1, s2 = batch1a_env["s1"], batch1a_env["s2"]
    proj1, proj2 = batch1a_env["proj1"], batch1a_env["proj2"]
    att1, att2 = batch1a_env["att1"], batch1a_env["att2"]

    # Non-owner student cannot submit milestone attempt on another student's project
    res_other = c.post(
        f"/projects/{proj1.id}/milestones/0/submit?attempt_id={att1.id}",
        headers=_auth(s2),
    )
    assert res_other.status_code == 403

    # Owner cannot submit another project's attempt_id against their own project
    res_cross_attempt = c.post(
        f"/projects/{proj1.id}/milestones/0/submit?attempt_id={att2.id}",
        headers=_auth(s1),
    )
    assert res_cross_attempt.status_code == 404

    # Owner submitting own passing attempt succeeds
    res_ok = c.post(
        f"/projects/{proj1.id}/milestones/0/submit?attempt_id={att1.id}",
        headers=_auth(s1),
    )
    assert res_ok.status_code == 200
    assert res_ok.json()["success"] is True

    # Ensure second project was never modified
    assert proj2.current_milestone_index == 0
