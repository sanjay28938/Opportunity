"""Security Batch 6 (SEC-010): Stored XSS / Unsafe URL Scheme Schema Tests.

Verifies rejection of javascript:, data:, vbscript:, mixed-case, whitespace,
control-character, HTML-entity, and percent-encoded URLs across recruitment,
talent, and Idea Board endpoints while preserving valid https:// links and
offline physical interview venues.
"""

import pytest

from app.models.company import Company, RecruitmentRequest, RecruitmentShortlist, ShortlistCandidate
from app.models.idea_board import BoardIdea
from app.models.user import User
from app.services import auth_service


UNSAFE_URLS = [
    "javascript:alert(1)",
    "JaVaScRiPt:alert(document.cookie)",
    "   javascript:alert(1)  ",
    "java\tscript:alert(1)",
    "java\nscript:alert(1)",
    "java%73cript:alert(1)",
    "%6a%61%76%61%73%63%72%69%70%74:alert(1)",
    "java&#x73;cript:alert(1)",
    "javascript\x00:alert(1)",
    "data:text/html,<script>alert(1)</script>",
    "vbscript:msgbox(1)",
    "file:///etc/passwd",
]


def _make_user(db_session, *, email: str, role: str, college_id: int | None = 1) -> tuple[User, dict[str, str]]:
    user = User(
        email=email,
        hashed_password=auth_service.hash_password("SecurePass123!"),
        full_name=f"{role.title()} User",
        role=role,
        college_id=college_id,
        consent_given=True,
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    token = auth_service.create_access_token(subject=user.id)
    return user, {"Authorization": f"Bearer {token}"}


@pytest.mark.parametrize("bad_url", UNSAFE_URLS)
def test_hr_signup_rejects_unsafe_company_website(client, bad_url: str):
    res = client.post(
        "/recruitment/hr-signup",
        json={
            "name": "Recruiter Name",
            "email": f"hr_{abs(hash(bad_url)) % 100000}@corp.example",
            "password": "Password123!",
            "company_name": "Evil Corp",
            "company_website": bad_url,
        },
    )
    assert res.status_code == 422, f"Expected 422 for {bad_url!r}, got {res.status_code}: {res.text}"


def _create_recruitment_fixture(db_session, *, suffix: str) -> tuple[User, dict[str, str], User, RecruitmentRequest]:
    hr_user, hr_headers = _make_user(
        db_session,
        email=f"hr_{suffix}@corp.example",
        role="hr",
        college_id=None,
    )
    student, _ = _make_user(
        db_session,
        email=f"stud_{suffix}@college.edu",
        role="student",
        college_id=1,
    )
    company = Company(
        name=f"SafeTech-{suffix}",
        slug=f"safetech-{suffix}",
        website="https://safetech.example.com",
        industry="Software",
        description="Safe tech company",
        is_verified=True,
    )
    db_session.add(company)
    db_session.flush()

    req = RecruitmentRequest(
        company_id=company.id,
        hr_user_id=hr_user.id,
        title="Backend Intern Role",
        description="Build safe APIs and automated unit tests.",
        college_scope="all",
        status="open",
    )
    db_session.add(req)
    db_session.flush()

    shortlist = RecruitmentShortlist(
        recruitment_request_id=req.id,
        company_id=company.id,
        submitted_by_hr_id=hr_user.id,
        status="approved",
    )
    db_session.add(shortlist)
    db_session.flush()
    db_session.add(
        ShortlistCandidate(
            shortlist_id=shortlist.id,
            recruitment_request_id=req.id,
            student_id=student.id,
            match_score=90.0,
            status="approved",
            student_consent="granted",
        )
    )
    db_session.commit()
    return hr_user, hr_headers, student, req


@pytest.mark.parametrize("bad_url", UNSAFE_URLS)
def test_assessment_and_interview_reject_unsafe_urls(client, db_session, bad_url: str):
    _, hr_headers, student, req = _create_recruitment_fixture(
        db_session, suffix=f"assm_{abs(hash(bad_url)) % 100000}"
    )

    # 1. Assessment external_url must reject unsafe schemes
    res_assm = client.post(
        f"/recruitment/requests/{req.id}/assessments",
        json={
            "title": "Coding Test",
            "external_url": bad_url,
            "instructions": "Complete within 60 minutes.",
            "deadline": "2027-01-01",
            "candidate_ids": [student.id],
        },
        headers=hr_headers,
    )
    assert res_assm.status_code == 422

    # 2. Online interview meeting_link_or_location must reject unsafe schemes
    res_itv = client.post(
        f"/recruitment/requests/{req.id}/interviews",
        json={
            "student_id": student.id,
            "round_title": "Technical Round 1",
            "interview_date": "2027-01-02",
            "interview_time": "10:00",
            "mode": "online",
            "meeting_link_or_location": bad_url,
        },
        headers=hr_headers,
    )
    assert res_itv.status_code == 422

    # 3. Even offline mode rejects javascript:/data:/vbscript:
    res_off_bad = client.post(
        f"/recruitment/requests/{req.id}/interviews",
        json={
            "student_id": student.id,
            "round_title": "On-Campus Round",
            "interview_date": "2027-01-02",
            "interview_time": "11:00",
            "mode": "offline",
            "meeting_link_or_location": bad_url,
        },
        headers=hr_headers,
    )
    assert res_off_bad.status_code == 422


def test_legitimate_https_urls_and_offline_venues_accepted(client, db_session):
    _, hr_headers, student, req = _create_recruitment_fixture(
        db_session, suffix="valid_urls"
    )

    # Valid offline physical location passes
    res_off = client.post(
        f"/recruitment/requests/{req.id}/interviews",
        json={
            "student_id": student.id,
            "round_title": "Campus Panel",
            "interview_date": "2027-02-01",
            "interview_time": "14:00",
            "mode": "offline",
            "meeting_link_or_location": "Placement Block, Room 304",
        },
        headers=hr_headers,
    )
    assert res_off.status_code == 200, res_off.text

    # Valid HTTPS URL passes
    res_on = client.post(
        f"/recruitment/requests/{req.id}/interviews",
        json={
            "student_id": student.id,
            "round_title": "Virtual Panel",
            "interview_date": "2027-02-02",
            "interview_time": "15:00",
            "mode": "online",
            "meeting_link_or_location": "https://meet.example.com/room-abc",
        },
        headers=hr_headers,
    )
    assert res_on.status_code == 200, res_on.text


@pytest.mark.parametrize("bad_url", UNSAFE_URLS)
def test_idea_board_team_space_and_talent_reject_unsafe_urls(client, db_session, bad_url: str):
    student, stud_headers = _make_user(
        db_session,
        email=f"idea_owner_{abs(hash(bad_url)) % 100000}@college.edu",
        role="student",
        college_id=1,
    )
    idea = BoardIdea(
        author_id=student.id,
        college_id=1,
        title="Campus Carpool App",
        problem="Need reliable student commute coordination across campus.",
        help_needed={"skills": ["React"], "roles": ["Frontend"]},
        stage="prototyping",
        tags=["mobility"],
        display_nickname="Commuter",
        status="open",
    )
    db_session.add(idea)
    db_session.commit()

    res_space = client.put(
        f"/ideas/{idea.id}/team-space",
        json={
            "notes": "Sprint 1",
            "links": [{"title": "Malicious Link", "url": bad_url}],
        },
        headers=stud_headers,
    )
    assert res_space.status_code == 422

    _, admin_headers = _make_user(
        db_session,
        email=f"admin_talent_{abs(hash(bad_url)) % 100000}@opp.ai",
        role="head_admin",
        college_id=None,
    )
    res_comp = client.post(
        "/api/talent/companies",
        json={
            "name": "BadUrlCo",
            "slug": f"badurlco-{abs(hash(bad_url)) % 100000}",
            "website": bad_url,
            "industry": "Tech",
            "description": "Test",
        },
        headers=admin_headers,
    )
    assert res_comp.status_code == 422
