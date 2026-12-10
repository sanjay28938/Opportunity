"""Isolated Security Regression Tests for OpportunityAI Main — Batch 1 (SEC-001, SEC-003..SEC-007)."""

from datetime import datetime, timezone
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.config import settings
from app.database import Base, get_db
import app.models  # noqa: F401
from app.main import app
from app.models.college import College
from app.models.company import (
    Company,
    JobPosting,
    RecruitmentRequest,
    RecruitmentShortlist,
    ShortlistCandidate,
    RecruitmentInterview,
)
from app.models.curriculum import Concept, CurriculumDay, CurriculumWeek
from app.models.domain import Domain
from app.models.idea_board import BoardIdea, Report
from app.models.profile import Profile
from app.models.project import ProjectTemplate, StudentProject
from app.models.understanding import ConceptUnderstandingRecord
from app.models.user import User
from app.services.auth_service import create_access_token, hash_password


def _auth(user: User) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token(subject=str(user.id))}"}


@pytest.fixture()
def sec_env():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()

    c1 = College(id=1, name="Alpha Institute", city="Pune", college_code="ALPHA-INVITE-101", status="active")
    c2 = College(id=2, name="Beta University", city="Jaipur", college_code="BETA-INVITE-202", status="active")
    d1 = Domain(id=1, name="Python Developer", description="Python track")
    db.add_all([c1, c2, d1])
    db.flush()

    wk = CurriculumWeek(id=1, domain_id=1, week_number=1, title="Week 1", goal="Goal", status="published")
    db.add(wk)
    db.flush()
    dy = CurriculumDay(id=1, week_id=1, day_number=1, title="Day 1", goal="Goal", status="published")
    db.add(dy)
    db.flush()
    con = Concept(id="py_w1d1_c1", day_id=1, order_index=1, title="Python Vars", estimated_minutes=15, status="published")
    db.add(con)

    tpl = ProjectTemplate(
        id=1,
        domain_id=1,
        slug="sec-api-proj",
        title="Secure API Capstone",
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
    hr_pending = User(id=9, email="pending@newco.com", hashed_password=pw, full_name="HR Pending", role="hr_pending", consent_given=True, is_active=True)
    db.add_all([head_admin, ca1, ca2, s1, s1_peer, s2, hr1, hr2, hr_pending])
    db.flush()

    db.add_all([
        Profile(user_id=4, college_name="Alpha Institute", year_of_study=2, hours_per_week=15, course="BCA", domain_id=1, target_role="Python Developer", skills=["Python", "SQL"]),
        Profile(user_id=6, college_name="Beta University", year_of_study=2, hours_per_week=15, course="MCA", domain_id=1, target_role="Python Developer", skills=["Python"]),
        ConceptUnderstandingRecord(user_id=4, concept_id="py_w1d1_c1", cui=0.88, transfer_score=0.9, debug_score=0.86, mastery_status="VERIFIED_MASTERED", active_pedagogy_tier="intermediate"),
    ])

    comp1 = Company(id=1, name="Acme Corp", slug="acme", website="https://acme.example", industry="Tech", description="Acme", created_by_user_id=7, is_verified=True)
    comp2 = Company(id=2, name="Rival Corp", slug="rival", website="https://rival.example", industry="Tech", description="Rival", created_by_user_id=8, is_verified=True)
    db.add_all([comp1, comp2])
    db.flush()

    job1 = JobPosting(id=1, company_id=1, title="Acme Intern", slug="acme-intern", domain_id=1, description="Python intern", required_skills=["Python"], status="active")
    db.add(job1)

    req1 = RecruitmentRequest(
        id=1, company_id=1, hr_user_id=7, title="Acme Campus Drive",
        description="Python backend internship drive at Alpha Institute",
        location="Remote", college_scope="specific", target_college_id=1,
        domain_id=1, required_skills=["Python"], matching_threshold=10.0, status="active",
    )
    req2 = RecruitmentRequest(
        id=2, company_id=2, hr_user_id=8, title="Rival Beta Drive",
        description="Backend internship drive at Beta University",
        location="Remote", college_scope="specific", target_college_id=2,
        domain_id=1, required_skills=["Python"], matching_threshold=10.0, status="active",
    )
    db.add_all([req1, req2])
    db.flush()

    sl1 = RecruitmentShortlist(id=1, recruitment_request_id=1, company_id=1, submitted_by_hr_id=7, status="approved")
    sl2 = RecruitmentShortlist(id=2, recruitment_request_id=2, company_id=2, submitted_by_hr_id=8, status="pending_admin_approval")
    db.add_all([sl1, sl2])
    db.flush()

    db.add_all([
        ShortlistCandidate(shortlist_id=1, recruitment_request_id=1, student_id=4, match_score=90.0, status="approved"),
        ShortlistCandidate(shortlist_id=2, recruitment_request_id=2, student_id=6, match_score=85.0, status="proposed"),
    ])

    itv1 = RecruitmentInterview(
        id=1, recruitment_request_id=1, company_id=1, student_id=4,
        scheduled_by_hr_id=7, round_title="Tech Round 1",
        interview_date="2026-12-20", interview_time="10:00",
        mode="online", meeting_link_or_location="https://meet.example/r1", status="scheduled",
    )
    db.add(itv1)

    proj1 = StudentProject(id=1, user_id=4, template_id=1, status="submitted")
    proj2 = StudentProject(id=2, user_id=6, template_id=1, status="submitted")
    db.add_all([proj1, proj2])

    idea1 = BoardIdea(
        id=1, college_id=1, author_id=4, title="Alpha Anonymous Idea",
        problem="Need better lab booking coordination across campus labs.",
        stage="concept", display_nickname="QuietFalcon", reveal_name=False,
        consent_featured=True, status="open",
    )
    db.add(idea1)
    db.flush()
    rep1 = Report(id=1, reporter_id=5, college_id=1, target_type="idea", target_id=1, reason="spam", status="pending")
    db.add(rep1)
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
            "hr_pending": hr_pending,
            "proj1": proj1,
        }

    settings.AI_MOCK_MODE = prev_mock
    if old_override is not None:
        app.dependency_overrides[get_db] = old_override
    else:
        app.dependency_overrides.pop(get_db, None)
    db.close()
    engine.dispose()


def test_sec001_talent_api_rbac_and_ownership(sec_env):
    c = sec_env["client"]
    s1, s2 = sec_env["s1"], sec_env["s2"]
    hr1, hr2, hr_pending = sec_env["hr1"], sec_env["hr2"], sec_env["hr_pending"]
    ca1, head = sec_env["ca1"], sec_env["head_admin"]

    company_payload = {"name": "RogueCo", "slug": "rogue-co", "website": "https://rogue.example", "industry": "Tech", "description": "Test"}
    assert c.post("/api/talent/companies", json=company_payload, headers=_auth(s1)).status_code == 403
    assert c.post("/api/talent/companies", json=company_payload, headers=_auth(hr_pending)).status_code == 403
    assert c.post("/api/talent/companies", json=company_payload, headers=_auth(ca1)).status_code == 403

    job_payload = {"title": "Hijacked Role", "slug": "hijack-1", "domain_id": 1, "description": "Test", "required_skills": ["Python"]}
    assert c.post("/api/talent/jobs?company_id=1", json=job_payload, headers=_auth(s1)).status_code == 403
    assert c.post("/api/talent/jobs?company_id=1", json=job_payload, headers=_auth(hr_pending)).status_code == 403
    assert c.post("/api/talent/jobs?company_id=1", json=job_payload, headers=_auth(hr2)).status_code == 403

    # Search restrictions
    assert c.get("/api/talent/search", headers=_auth(s1)).status_code == 403
    assert c.get("/api/talent/search", headers=_auth(hr_pending)).status_code == 403
    assert c.get("/api/talent/search?college_id=2", headers=_auth(ca1)).status_code == 403

    # Invitations ownership & role
    inv_payload = {"company_id": 1, "job_posting_id": 1, "student_id": s1.id, "message": "Hello"}
    assert c.post("/api/talent/invitations", json=inv_payload, headers=_auth(s1)).status_code == 403
    assert c.post("/api/talent/invitations", json=inv_payload, headers=_auth(hr2)).status_code == 403
    assert c.post("/api/talent/invitations", json=inv_payload, headers=_auth(hr_pending)).status_code == 403

    # Job applications only by students
    assert c.post("/api/talent/jobs/1/apply", json={"cover_note": "Hi"}, headers=_auth(hr1)).status_code == 403
    assert c.post("/api/talent/jobs/1/apply", json={"cover_note": "Hi"}, headers=_auth(hr_pending)).status_code == 403

    # Positive controls
    assert c.post("/api/talent/jobs?company_id=1", json={"title": "Valid Role", "slug": "valid-role-1", "domain_id": 1, "description": "Valid", "required_skills": ["Python"]}, headers=_auth(hr1)).status_code == 201
    assert c.post("/api/talent/invitations", json=inv_payload, headers=_auth(hr1)).status_code == 201
    ca1_search = c.get("/api/talent/search", headers=_auth(ca1))
    assert ca1_search.status_code == 200
    assert all(cand["user_id"] != s2.id for cand in ca1_search.json()["candidates"])
    assert c.get("/api/talent/search", headers=_auth(head)).status_code == 200
    assert c.post("/api/talent/jobs/1/apply", json={"cover_note": "Applying"}, headers=_auth(s1)).status_code == 201


def test_sec003_project_review_authorization(sec_env):
    c = sec_env["client"]
    db = sec_env["db"]
    s1_peer, s2 = sec_env["s1_peer"], sec_env["s2"]
    ca1, ca2, head = sec_env["ca1"], sec_env["ca2"], sec_env["head_admin"]
    hr1, hr_pending, proj1 = sec_env["hr1"], sec_env["hr_pending"], sec_env["proj1"]

    faculty_approve = {"review_type": "FACULTY", "rubric_evaluation": {"correctness": 100.0}, "comments": "Approve", "decision": "APPROVED"}
    assert c.post("/projects/1/review", json=faculty_approve, headers=_auth(hr_pending)).status_code == 403
    assert c.post("/projects/1/review", json=faculty_approve, headers=_auth(hr1)).status_code == 403
    assert c.post("/projects/1/review", json=faculty_approve, headers=_auth(s1_peer)).status_code == 403
    assert c.post("/projects/1/review", json=faculty_approve, headers=_auth(s2)).status_code == 403
    assert c.post("/projects/1/review", json=faculty_approve, headers=_auth(ca2)).status_code == 403

    # Cross-college peer blocked
    peer_approve = {"review_type": "PEER", "rubric_evaluation": {"correctness": 90.0}, "comments": "Looks good", "decision": "APPROVED"}
    assert c.post("/projects/1/review", json=peer_approve, headers=_auth(s2)).status_code == 403

    # Same-college peer review succeeds for feedback ONLY, never verifying project status
    peer_res = c.post("/projects/1/review", json=peer_approve, headers=_auth(s1_peer))
    assert peer_res.status_code == 200
    assert peer_res.json()["project_status"] == "submitted"
    db.refresh(proj1)
    assert proj1.status == "submitted"

    # Authorized same-college College Admin FACULTY review verifies project; Head Admin also allowed
    ca1_res = c.post("/projects/1/review", json=faculty_approve, headers=_auth(ca1))
    assert ca1_res.status_code == 200
    assert ca1_res.json()["project_status"] == "verified"

    assert c.post("/projects/2/review", json=faculty_approve, headers=_auth(head)).status_code == 200


def test_sec004_recruitment_cross_tenant_and_college_code(sec_env):
    c = sec_env["client"]
    s1, s2 = sec_env["s1"], sec_env["s2"]
    ca1, ca2, head = sec_env["ca1"], sec_env["ca2"], sec_env["head_admin"]
    hr1, hr2, hr_pending = sec_env["hr1"], sec_env["hr2"], sec_env["hr_pending"]

    # 1. /recruitment/colleges must block student & hr_pending and NEVER leak college_code
    assert c.get("/recruitment/colleges", headers=_auth(s1)).status_code == 403
    assert c.get("/recruitment/colleges", headers=_auth(hr_pending)).status_code == 403
    col_res = c.get("/recruitment/colleges", headers=_auth(hr1))
    assert col_res.status_code == 200
    assert "ALPHA-INVITE-101" not in col_res.text
    assert "college_code" not in col_res.text

    # 2. Cross-company HR isolation
    assert c.get("/recruitment/requests/1", headers=_auth(hr2)).status_code == 403
    assert c.get("/recruitment/requests/1/candidates", headers=_auth(hr2)).status_code == 403
    assert c.get("/recruitment/requests/1/shortlist", headers=_auth(hr2)).status_code == 403
    assert c.post("/recruitment/requests/1/shortlist", json={"student_ids": [s1.id]}, headers=_auth(hr2)).status_code == 403
    assert c.post("/recruitment/requests/1/assessments", json={"title": "Test", "external_url": "https://x.test/1", "instructions": "Solve these tasks now.", "deadline": "2026-12-30", "candidate_ids": [s1.id]}, headers=_auth(hr2)).status_code == 403
    assert c.get("/recruitment/requests/1/assessments", headers=_auth(hr2)).status_code == 403
    assert c.post("/recruitment/requests/1/interviews", json={"student_id": s1.id, "round_title": "R2", "interview_date": "2026-12-21", "interview_time": "11:00", "mode": "online", "meeting_link_or_location": "https://meet.example/r2"}, headers=_auth(hr2)).status_code == 403
    assert c.patch("/recruitment/interviews/1", json={"status": "cancelled"}, headers=_auth(hr2)).status_code == 403
    assert c.get("/recruitment/requests/1/interviews", headers=_auth(hr2)).status_code == 403
    assert c.get(f"/recruitment/candidates/{s1.id}/portfolio", headers=_auth(hr2)).status_code == 403

    # 3. Cross-college admin isolation
    assert c.get("/recruitment/requests/1", headers=_auth(ca2)).status_code == 403
    assert c.get("/recruitment/requests/1/candidates", headers=_auth(ca2)).status_code == 403
    assert c.get(f"/recruitment/candidates/{s1.id}/portfolio", headers=_auth(ca2)).status_code == 403
    assert c.get(f"/recruitment/candidates/{s1.id}/portfolio", headers=_auth(s2)).status_code == 403

    ca1_shortlists = c.get("/recruitment/admin/shortlists", headers=_auth(ca1))
    assert ca1_shortlists.status_code == 200
    assert "Rival Beta Drive" not in ca1_shortlists.text
    assert "Alpha Institute" in ca1_shortlists.text

    # 4. Positive controls & absence of college_code on HR matches/portfolio
    hr1_cand = c.get("/recruitment/requests/1/candidates", headers=_auth(hr1))
    assert hr1_cand.status_code == 200
    assert "ALPHA-INVITE-101" not in hr1_cand.text

    hr1_port = c.get(f"/recruitment/candidates/{s1.id}/portfolio", headers=_auth(hr1))
    assert hr1_port.status_code == 200
    assert hr1_port.json()["college_code"] is None
    assert "ALPHA-INVITE-101" not in hr1_port.text

    assert c.get(f"/recruitment/candidates/{s1.id}/portfolio", headers=_auth(ca1)).status_code == 200
    assert c.get(f"/recruitment/candidates/{s1.id}/portfolio", headers=_auth(head)).status_code == 200


def test_sec005_adaptive_profile_user_scoping(sec_env):
    c = sec_env["client"]
    s1, s2 = sec_env["s1"], sec_env["s2"]
    ca1, ca2, head = sec_env["ca1"], sec_env["ca2"], sec_env["head_admin"]
    hr1, hr_pending = sec_env["hr1"], sec_env["hr_pending"]

    tier_payload = {"user_id": s1.id, "concept_id": "py_w1d1_c1", "latest_score": 0.25, "detected_misconceptions": ["M1"]}
    assert c.post("/api/adaptive/evaluate-tier", json=tier_payload, headers=_auth(s2)).status_code == 403
    assert c.post("/api/adaptive/evaluate-tier", json=tier_payload, headers=_auth(hr1)).status_code == 403
    assert c.post("/api/adaptive/evaluate-tier", json=tier_payload, headers=_auth(hr_pending)).status_code == 403
    assert c.post("/api/adaptive/evaluate-tier", json=tier_payload, headers=_auth(ca2)).status_code == 403

    sched_payload = {"user_id": s1.id, "concept_id": "py_w1d1_c1", "recall_score": 0.4}
    assert c.post("/api/adaptive/spaced-reviews/schedule", json=sched_payload, headers=_auth(s2)).status_code == 403
    assert c.post("/api/adaptive/spaced-reviews/schedule", json=sched_payload, headers=_auth(hr_pending)).status_code == 403
    assert c.post("/api/adaptive/spaced-reviews/schedule", json=sched_payload, headers=_auth(ca2)).status_code == 403

    # Positive controls: self, same-college admin, head admin
    assert c.post("/api/adaptive/evaluate-tier", json=tier_payload, headers=_auth(s1)).status_code == 200
    assert c.post("/api/adaptive/evaluate-tier", json=tier_payload, headers=_auth(ca1)).status_code == 200
    assert c.post("/api/adaptive/spaced-reviews/schedule", json=sched_payload, headers=_auth(head)).status_code == 200


def test_sec006_competency_profile_idor(sec_env):
    c = sec_env["client"]
    s1, s1_peer, s2 = sec_env["s1"], sec_env["s1_peer"], sec_env["s2"]
    ca1, ca2, head = sec_env["ca1"], sec_env["ca2"], sec_env["head_admin"]
    hr1, hr2, hr_pending = sec_env["hr1"], sec_env["hr2"], sec_env["hr_pending"]

    assert c.get(f"/api/badges/competency-profile/{s1.id}", headers=_auth(s1_peer)).status_code == 403
    assert c.get(f"/api/badges/competency-profile/{s1.id}", headers=_auth(s2)).status_code == 403
    assert c.get(f"/api/badges/competency-profile/{s1.id}", headers=_auth(ca2)).status_code == 403
    assert c.get(f"/api/badges/competency-profile/{s1.id}", headers=_auth(hr2)).status_code == 403
    assert c.get(f"/api/badges/competency-profile/{s1.id}", headers=_auth(hr_pending)).status_code == 403

    # Permitted: self, same-college admin, head admin, and HR with approved shortlist
    assert c.get(f"/api/badges/competency-profile/{s1.id}", headers=_auth(s1)).status_code == 200
    assert c.get(f"/api/badges/competency-profile/{s1.id}", headers=_auth(ca1)).status_code == 200
    assert c.get(f"/api/badges/competency-profile/{s1.id}", headers=_auth(head)).status_code == 200
    assert c.get(f"/api/badges/competency-profile/{s1.id}", headers=_auth(hr1)).status_code == 200


def test_sec007_idea_board_college_isolation_and_anonymity(sec_env):
    c = sec_env["client"]
    s1_peer, s2 = sec_env["s1_peer"], sec_env["s2"]
    ca1, ca2, head = sec_env["ca1"], sec_env["ca2"], sec_env["head_admin"]
    hr1 = sec_env["hr1"]

    # Peer sees nickname only (anonymous author protected)
    peer_detail = c.get("/ideas/1", headers=_auth(s1_peer))
    assert peer_detail.status_code == 200
    assert peer_detail.json()["author"]["display_name"] == "QuietFalcon"
    assert peer_detail.json()["author"]["real_name"] is None
    assert peer_detail.json()["author"]["real_email"] is None

    # HR & cross-college student/admin blocked from reading, patching, featuring, or moderating
    assert c.get("/ideas/1", headers=_auth(hr1)).status_code == 403
    assert c.get("/ideas/1", headers=_auth(s2)).status_code == 404
    assert c.get("/ideas/1", headers=_auth(ca2)).status_code == 404
    assert c.patch("/ideas/1", json={"title": "Tampered Title"}, headers=_auth(ca2)).status_code == 403
    assert c.put("/ideas/1/team-space", json={"notes": "snooped", "links": []}, headers=_auth(ca2)).status_code == 403
    assert c.post("/college/ideas/1/feature", json={"is_featured": True}, headers=_auth(ca2)).status_code == 403
    assert c.post("/college/ideas/1/moderate", json={"action": "hide"}, headers=_auth(ca2)).status_code == 403
    assert c.post("/college/ideas/reports/1/review", json={"status": "dismissed", "action_taken": "none"}, headers=_auth(ca2)).status_code == 403

    # Legitimate same-college admin & head_admin retain authorized moderation access
    ca1_detail = c.get("/ideas/1", headers=_auth(ca1))
    assert ca1_detail.status_code == 200
    assert ca1_detail.json()["author"]["real_name"] == "Alice Alpha"
    assert c.post("/college/ideas/1/feature", json={"is_featured": True}, headers=_auth(ca1)).status_code == 200
    assert c.get("/ideas/1", headers=_auth(head)).status_code == 200
