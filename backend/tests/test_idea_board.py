import pytest
from app.models.college import College
from app.models.user import User
from app.models.audit_log import AuditLog
from app.models.notification import Notification


def get_auth_headers(
    client,
    email: str = "ib_student@example.com",
    role: str = "student",
    college_code: str = "CAMPUS-2026",
    full_name: str = "Idea Student",
) -> dict[str, str]:
    from app.database import get_db
    from app.main import app

    signup_data = {
        "email": email,
        "password": "SecurePassword123!",
        "full_name": full_name,
        "university_registration_number": f"REG-{abs(hash(email)) % 1000000:06d}",
        "college_code": college_code,
        "consent_given": True,
    }
    client.post("/auth/signup", json=signup_data)
    db_gen = app.dependency_overrides[get_db]()
    s = next(db_gen)
    try:
        c = s.query(College).filter(College.college_code == college_code.upper()).one()
        u = s.query(User).filter(User.email == email).one()
        u.admission_status = "APPROVED"
        u.college_id = c.id
        s.commit()
    finally:
        try:
            next(db_gen)
        except StopIteration:
            pass
    login_res = client.post(
        "/auth/login",
        json={"email": email, "password": "SecurePassword123!"},
    )
    token = login_res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def setup_second_college(db_session):
    c2 = db_session.query(College).filter_by(college_code="ALT-2026").first()
    if not c2:
        c2 = College(
            name="Alternate State University",
            city="Metro City",
            college_code="ALT-2026",
            status="active",
        )
        db_session.add(c2)
        db_session.commit()
    return c2


def test_college_isolation(client, setup_second_college):
    # College 1 student
    c1_headers = get_auth_headers(
        client,
        email="c1_student@example.com",
        college_code="CAMPUS-2026",
        full_name="College One Student",
    )
    # College 2 student
    c2_headers = get_auth_headers(
        client,
        email="c2_student@example.com",
        college_code="ALT-2026",
        full_name="College Two Student",
    )

    # 1. College 1 student creates an idea
    idea_payload = {
        "title": "Smart Campus Shuttle Real-time GPS Tracker",
        "problem": "Students miss the morning shuttle because bus timings are unpredictable and there is no live telemetry.",
        "help_needed": {"skills": ["IoT", "React Native"], "roles": ["Embedded Engineer", "App Dev"]},
        "stage": "concept",
        "tags": ["iot", "mobile", "transit"],
        "display_nickname": "TransitFalcon",
        "reveal_name": False,
        "consent_featured": True,
        "accept_code_of_conduct": True,
    }
    res = client.post("/ideas", json=idea_payload, headers=c1_headers)
    assert res.status_code == 201
    c1_idea_id = res.json()["id"]

    # 2. College 2 student lists ideas: should NOT see College 1 idea
    c2_list = client.get("/ideas", headers=c2_headers)
    assert c2_list.status_code == 200
    c2_ideas = c2_list.json()
    assert not any(i["id"] == c1_idea_id for i in c2_ideas)

    # 3. College 2 student directly requests College 1 idea detail: 404
    c2_detail = client.get(f"/ideas/{c1_idea_id}", headers=c2_headers)
    assert c2_detail.status_code == 404

    # 4. College 2 student tries to react or comment: 404
    react_res = client.post(
        f"/ideas/{c1_idea_id}/react",
        json={"type": "great_idea"},
        headers=c2_headers,
    )
    assert react_res.status_code == 404

    comment_res = client.post(
        f"/ideas/{c1_idea_id}/comments",
        json={"content": "Can I join this from another campus?"},
        headers=c2_headers,
    )
    assert comment_res.status_code == 404


def test_nickname_privacy(client, db_session):
    author_headers = get_auth_headers(
        client,
        email="author_anon@example.com",
        college_code="CAMPUS-2026",
        full_name="Deepak Sharma",
    )
    peer_headers = get_auth_headers(
        client,
        email="peer_viewer@example.com",
        college_code="CAMPUS-2026",
        full_name="Pooja Rao",
    )

    # Make an admin account for CAMPUS-2026
    admin_user = db_session.query(User).filter_by(email="campus_admin@example.com").first()
    if not admin_user:
        admin_user = User(
            email="campus_admin@example.com",
            hashed_password="fake",
            full_name="Dr. Campus Administrator",
            role="college_admin",
            college_id=1,
            is_active=True,
            consent_given=True,
        )
        db_session.add(admin_user)
        db_session.commit()

    admin_headers = get_auth_headers(
        client,
        email="campus_admin_tester@example.com",
        role="college_admin",
        college_code="CAMPUS-2026",
        full_name="Faculty Reviewer",
    )
    # Promote to college_admin role in DB
    u_admin = db_session.query(User).filter_by(email="campus_admin_tester@example.com").first()
    u_admin.role = "college_admin"
    db_session.commit()

    # 1. Author posts idea with reveal_name = False
    idea_payload = {
        "title": "Autonomous Indoor Library Book Scanner",
        "problem": "Manual textbook shelf inventory takes 40 hours a week and leads to lost catalog references.",
        "help_needed": {"skills": ["Computer Vision", "Python"], "roles": ["CV Engineer"]},
        "stage": "prototyping",
        "tags": ["robotics", "cv"],
        "display_nickname": "SilentHawk",
        "reveal_name": False,
        "consent_featured": True,
        "accept_code_of_conduct": True,
    }
    create_res = client.post("/ideas", json=idea_payload, headers=author_headers)
    assert create_res.status_code == 201
    idea_id = create_res.json()["id"]

    # 2. Peer student views idea detail
    peer_detail = client.get(f"/ideas/{idea_id}", headers=peer_headers).json()
    assert peer_detail["author"]["display_name"] == "SilentHawk"
    assert peer_detail["author"]["real_name"] is None
    assert peer_detail["author"]["real_email"] is None
    assert peer_detail["author"]["is_name_revealed"] is False
    assert peer_detail["author"]["is_author"] is False

    # 3. College Admin views idea detail
    admin_detail = client.get(f"/ideas/{idea_id}", headers=admin_headers).json()
    assert "Deepak Sharma" in admin_detail["author"]["display_name"]
    assert admin_detail["author"]["real_name"] == "Deepak Sharma"
    assert admin_detail["author"]["real_email"] == "author_anon@example.com"

    # 4. Author views idea detail
    author_detail = client.get(f"/ideas/{idea_id}", headers=author_headers).json()
    assert author_detail["author"]["real_name"] == "Deepak Sharma"
    assert author_detail["author"]["is_author"] is True

    # 5. Author updates reveal_name = True
    patch_res = client.patch(
        f"/ideas/{idea_id}",
        json={"reveal_name": True},
        headers=author_headers,
    )
    assert patch_res.status_code == 200

    # Peer student views again: real name is now revealed, but email stays None
    peer_detail_revealed = client.get(f"/ideas/{idea_id}", headers=peer_headers).json()
    assert peer_detail_revealed["author"]["display_name"] == "Deepak Sharma"
    assert peer_detail_revealed["author"]["real_name"] == "Deepak Sharma"
    assert peer_detail_revealed["author"]["real_email"] is None
    assert peer_detail_revealed["author"]["is_name_revealed"] is True


def test_team_space_access(client, db_session):
    author_headers = get_auth_headers(
        client,
        email="team_author@example.com",
        college_code="CAMPUS-2026",
        full_name="Team Lead",
    )
    peer_headers = get_auth_headers(
        client,
        email="team_outsider@example.com",
        college_code="CAMPUS-2026",
        full_name="Outsider Student",
    )

    admin_headers = get_auth_headers(
        client,
        email="admin_team_eval@example.com",
        college_code="CAMPUS-2026",
        full_name="Admin Evaluator",
    )
    u_admin = db_session.query(User).filter_by(email="admin_team_eval@example.com").first()
    u_admin.role = "college_admin"
    db_session.commit()

    # 1. Author posts idea
    res = client.post(
        "/ideas",
        json={
            "title": "Campus Peer Tutoring Marketplace",
            "problem": "Junior students struggle in introductory algorithms and cannot easily book senior peer mentors.",
            "help_needed": {"skills": ["Next.js", "FastAPI"], "roles": ["Full Stack Dev"]},
            "stage": "concept",
            "tags": ["education", "web"],
            "display_nickname": "CampusMentor",
            "reveal_name": True,
            "consent_featured": True,
            "accept_code_of_conduct": True,
        },
        headers=author_headers,
    )
    idea_id = res.json()["id"]

    # 2. Non-team peer tries to access team space -> 403 Forbidden
    outsider_space = client.get(f"/ideas/{idea_id}/team-space", headers=peer_headers)
    assert outsider_space.status_code == 403

    outsider_update = client.put(
        f"/ideas/{idea_id}/team-space",
        json={"notes": "Hacked notes", "links": []},
        headers=peer_headers,
    )
    assert outsider_update.status_code == 403

    # 3. Owner accesses team space -> 200 OK
    owner_space = client.get(f"/ideas/{idea_id}/team-space", headers=author_headers)
    assert owner_space.status_code == 200

    # 4. Owner updates team space notes and links
    update_res = client.put(
        f"/ideas/{idea_id}/team-space",
        json={
            "notes": "Sprint 1: Architecture setup, database schemas, and mock APIs.",
            "links": [{"title": "API Specification", "url": "https://opportunity.ai/docs/api"}],
        },
        headers=author_headers,
    )
    assert update_res.status_code == 200
    space_data = update_res.json()
    assert "Sprint 1" in space_data["notes"]
    assert len(space_data["links"]) == 1

    # 5. College Admin can also view team space
    admin_space = client.get(f"/ideas/{idea_id}/team-space", headers=admin_headers)
    assert admin_space.status_code == 200
    assert "Sprint 1" in admin_space.json()["notes"]


def test_contact_info_blocking(client):
    headers = get_auth_headers(
        client,
        email="contact_tester@example.com",
        college_code="CAMPUS-2026",
        full_name="Safety Tester",
    )

    # 1. Idea title with email
    res1 = client.post(
        "/ideas",
        json={
            "title": "Email me at student@gmail.com for collaboration",
            "problem": "Valid problem description here with sufficient length.",
            "help_needed": {"skills": ["React"], "roles": ["Dev"]},
            "stage": "concept",
            "tags": ["safety"],
            "display_nickname": "SafetyPenguin",
            "reveal_name": False,
            "consent_featured": False,
            "accept_code_of_conduct": True,
        },
        headers=headers,
    )
    assert res1.status_code in [400, 422]
    assert "Personal contact details" in res1.text

    # 2. Idea problem with phone number
    res2 = client.post(
        "/ideas",
        json={
            "title": "Legitimate Project Idea Title",
            "problem": "Contact me on WhatsApp at +91 9876543210 for details.",
            "help_needed": {"skills": ["React"], "roles": ["Dev"]},
            "stage": "concept",
            "tags": ["safety"],
            "display_nickname": "SafetyPenguin",
            "reveal_name": False,
            "consent_featured": False,
            "accept_code_of_conduct": True,
        },
        headers=headers,
    )
    assert res2.status_code in [400, 422]
    assert "Personal contact details" in res2.text

    # Post a clean idea to test comments and join requests
    clean_idea = client.post(
        "/ideas",
        json={
            "title": "Clean Project Title Here",
            "problem": "Detailed clean problem description with zero contact information.",
            "help_needed": {"skills": ["React"], "roles": ["Dev"]},
            "stage": "concept",
            "tags": ["safety"],
            "display_nickname": "CleanFalcon",
            "reveal_name": False,
            "consent_featured": False,
            "accept_code_of_conduct": True,
        },
        headers=headers,
    ).json()
    clean_id = clean_idea["id"]

    # 3. Comment with email
    c_res = client.post(
        f"/ideas/{clean_id}/comments",
        json={"content": "Reach me at test.user@yahoo.co.in if you need help."},
        headers=headers,
    )
    assert c_res.status_code in [400, 422]

    # 4. Join request with phone number
    peer_headers = get_auth_headers(
        client,
        email="peer_contact_tester@example.com",
        college_code="CAMPUS-2026",
        full_name="Peer Requester",
    )
    j_res = client.post(
        f"/ideas/{clean_id}/join-requests",
        json={
            "skill_offered": "Call me at 9123456789",
            "message": "I know FastAPI and Docker.",
        },
        headers=peer_headers,
    )
    assert j_res.status_code in [400, 422]


def test_rate_limits(client):
    headers = get_auth_headers(
        client,
        email="rate_tester@example.com",
        college_code="CAMPUS-2026",
        full_name="Rate Limit Tester",
    )

    # Post 5 ideas (max allowed)
    for i in range(5):
        res = client.post(
            "/ideas",
            json={
                "title": f"Rate Limit Test Idea Title #{i+1}",
                "problem": f"Description of problem number {i+1} with sufficient length.",
                "help_needed": {"skills": ["Python"], "roles": ["Dev"]},
                "stage": "concept",
                "tags": ["test"],
                "display_nickname": f"RateUser{i}",
                "reveal_name": False,
                "consent_featured": False,
                "accept_code_of_conduct": True,
            },
            headers=headers,
        )
        assert res.status_code == 201

    # 6th idea should trigger 429
    res_6th = client.post(
        "/ideas",
        json={
            "title": "Rate Limit Exceeded Idea #6",
            "problem": "This should be blocked by the daily rate limit quota.",
            "help_needed": {"skills": ["Python"], "roles": ["Dev"]},
            "stage": "concept",
            "tags": ["test"],
            "display_nickname": "RateUser6",
            "reveal_name": False,
            "consent_featured": False,
            "accept_code_of_conduct": True,
        },
        headers=headers,
    )
    assert res_6th.status_code == 429
    assert "Daily limit reached" in res_6th.text


def test_reactions_no_downvotes(client):
    headers = get_auth_headers(
        client,
        email="reaction_tester@example.com",
        college_code="CAMPUS-2026",
        full_name="Reaction Tester",
    )

    # Create idea
    idea = client.post(
        "/ideas",
        json={
            "title": "Reaction System Positive Collaboration Only",
            "problem": "We want encouraging feedback without discouraging downvoting dynamics.",
            "help_needed": {"skills": ["UI/UX"], "roles": ["Designer"]},
            "stage": "concept",
            "tags": ["design"],
            "display_nickname": "DesignLead",
            "reveal_name": False,
            "consent_featured": True,
            "accept_code_of_conduct": True,
        },
        headers=headers,
    ).json()
    idea_id = idea["id"]

    # 1. Toggle great_idea ON
    r1 = client.post(f"/ideas/{idea_id}/react", json={"type": "great_idea"}, headers=headers)
    assert r1.status_code == 200
    summary = r1.json()
    assert summary["great_idea_count"] == 1
    assert "great_idea" in summary["user_reactions"]

    # 2. Toggle great_idea OFF
    r2 = client.post(f"/ideas/{idea_id}/react", json={"type": "great_idea"}, headers=headers)
    assert r2.status_code == 200
    summary2 = r2.json()
    assert summary2["great_idea_count"] == 0
    assert "great_idea" not in summary2["user_reactions"]

    # 3. Toggle i_can_help and needs_a_closer_look
    client.post(f"/ideas/{idea_id}/react", json={"type": "i_can_help"}, headers=headers)
    r3 = client.post(f"/ideas/{idea_id}/react", json={"type": "needs_a_closer_look"}, headers=headers)
    assert r3.status_code == 200
    summary3 = r3.json()
    assert summary3["i_can_help_count"] == 1
    assert summary3["needs_a_closer_look_count"] == 1


def test_join_request_lifecycle_and_team_formation(client):
    author_headers = get_auth_headers(
        client,
        email="owner_collab@example.com",
        college_code="CAMPUS-2026",
        full_name="Project Owner",
    )
    peer_headers = get_auth_headers(
        client,
        email="requester_collab@example.com",
        college_code="CAMPUS-2026",
        full_name="Talented Contributor",
    )

    # Owner creates idea
    idea = client.post(
        "/ideas",
        json={
            "title": "Low Cost Automated Water Quality Monitor",
            "problem": "Hostel water filters periodically fail without immediate alerting to campus maintenance.",
            "help_needed": {"skills": ["Arduino", "Sensors"], "roles": ["Hardware Engineer"]},
            "stage": "concept",
            "tags": ["hardware", "iot"],
            "display_nickname": "HydroMaker",
            "reveal_name": True,
            "consent_featured": True,
            "accept_code_of_conduct": True,
        },
        headers=author_headers,
    ).json()
    idea_id = idea["id"]

    # Peer sends join request
    req_res = client.post(
        f"/ideas/{idea_id}/join-requests",
        json={
            "skill_offered": "Embedded C and Turbidity Sensors",
            "message": "I worked on similar sensor rigs in my last semester mini project.",
        },
        headers=peer_headers,
    )
    assert req_res.status_code == 201
    req_id = req_res.json()["id"]

    # Owner views idea detail and sees the pending join request
    owner_detail = client.get(f"/ideas/{idea_id}", headers=author_headers).json()
    assert len(owner_detail["join_requests"]) == 1
    assert owner_detail["join_requests"][0]["requester_name"] == "Talented Contributor"

    # Peer tries to access team space before acceptance -> 403
    assert client.get(f"/ideas/{idea_id}/team-space", headers=peer_headers).status_code == 403

    # Owner accepts join request
    review_res = client.post(
        f"/ideas/{idea_id}/join-requests/{req_id}/review",
        json={"status": "accepted"},
        headers=author_headers,
    )
    assert review_res.status_code == 200
    assert review_res.json()["status"] == "accepted"

    # Now peer is an accepted team member: can access team space!
    peer_space = client.get(f"/ideas/{idea_id}/team-space", headers=peer_headers)
    assert peer_space.status_code == 200

    # Peer can update team space
    peer_update = client.put(
        f"/ideas/{idea_id}/team-space",
        json={
            "notes": "Added schematic files and calibration formula for turbidity sensor.",
            "links": [{"title": "Sensor Calibration Docs", "url": "https://opportunity.ai/sensor-docs"}],
        },
        headers=peer_headers,
    )
    assert peer_update.status_code == 200
    assert "schematic files" in peer_update.json()["notes"]

    # Peer can also post a progress update
    update_res = client.post(
        f"/ideas/{idea_id}/updates",
        json={
            "title": "Sensor Calibration Complete",
            "content": "Bench tests completed with 98% accuracy on simulated campus water samples.",
        },
        headers=peer_headers,
    )
    assert update_res.status_code == 201


def test_moderation_queue_and_audit_logging(client, db_session):
    author_headers = get_auth_headers(
        client,
        email="moderation_target@example.com",
        college_code="CAMPUS-2026",
        full_name="Target Student",
    )
    reporter_headers = get_auth_headers(
        client,
        email="moderation_reporter@example.com",
        college_code="CAMPUS-2026",
        full_name="Concerned Classmate",
    )
    admin_headers = get_auth_headers(
        client,
        email="moderator_admin@example.com",
        college_code="CAMPUS-2026",
        full_name="Chief Proctor",
    )
    u_admin = db_session.query(User).filter_by(email="moderator_admin@example.com").first()
    u_admin.role = "college_admin"
    db_session.commit()

    # Author creates idea
    idea = client.post(
        "/ideas",
        json={
            "title": "Exam Paper Scraping Bot",
            "problem": "We should scrape upcoming exam question drafts before faculty finalizes them.",
            "help_needed": {"skills": ["Scraping"], "roles": ["Hacker"]},
            "stage": "concept",
            "tags": ["scandals"],
            "display_nickname": "GhostWriter",
            "reveal_name": False,
            "consent_featured": False,
            "accept_code_of_conduct": True,
        },
        headers=author_headers,
    ).json()
    idea_id = idea["id"]

    # Reporter submits report
    report_res = client.post(
        f"/ideas/{idea_id}/report",
        json={
            "target_type": "idea",
            "target_id": idea_id,
            "reason": "Violates academic integrity and code of conduct",
            "details": "Encourages unauthorized access to exam draft files.",
        },
        headers=reporter_headers,
    )
    assert report_res.status_code == 201
    report_id = report_res.json()["id"]

    # Admin lists reports
    reports_res = client.get("/college/ideas/reports", headers=admin_headers)
    assert reports_res.status_code == 200
    reports = reports_res.json()
    assert any(r["id"] == report_id for r in reports)

    # Admin reviews report with hide_target=True
    review_res = client.post(
        f"/college/ideas/reports/{report_id}/review",
        json={
            "status": "actioned",
            "action_taken": "Hidden from student view due to academic misconduct violation",
            "hide_target": True,
        },
        headers=admin_headers,
    )
    assert review_res.status_code == 200

    # Idea is now hidden: reporter student gets 404
    assert client.get(f"/ideas/{idea_id}", headers=reporter_headers).status_code == 404

    # Audit log check
    audit_entry = db_session.query(AuditLog).filter_by(action="idea_board_hide_idea").first()
    assert audit_entry is not None
    assert audit_entry.actor_email == "moderator_admin@example.com"


def test_feature_idea_requires_author_consent(client, db_session):
    author_headers = get_auth_headers(
        client,
        email="consent_author@example.com",
        college_code="CAMPUS-2026",
        full_name="Modest Inventor",
    )
    admin_headers = get_auth_headers(
        client,
        email="feature_admin@example.com",
        college_code="CAMPUS-2026",
        full_name="Campus Dean",
    )
    u_admin = db_session.query(User).filter_by(email="feature_admin@example.com").first()
    u_admin.role = "college_admin"
    db_session.commit()

    # 1. Author posts idea with consent_featured = False
    idea = client.post(
        "/ideas",
        json={
            "title": "Private Experimental Drone Navigation",
            "problem": "Still working through flight dynamics before sharing broadly.",
            "help_needed": {"skills": ["C++"], "roles": ["Firmware Dev"]},
            "stage": "prototyping",
            "tags": ["drones"],
            "display_nickname": "AeroKid",
            "reveal_name": False,
            "consent_featured": False,
            "accept_code_of_conduct": True,
        },
        headers=author_headers,
    ).json()
    idea_id = idea["id"]

    # 2. Admin tries to feature without consent -> 400 Bad Request
    fail_res = client.post(
        f"/college/ideas/{idea_id}/feature",
        json={"is_featured": True},
        headers=admin_headers,
    )
    assert fail_res.status_code == 400
    assert "author has not granted consent" in fail_res.text

    # 3. Author grants consent
    client.patch(f"/ideas/{idea_id}", json={"consent_featured": True}, headers=author_headers)

    # 4. Admin features it -> 200 OK
    pass_res = client.post(
        f"/college/ideas/{idea_id}/feature",
        json={"is_featured": True},
        headers=admin_headers,
    )
    assert pass_res.status_code == 200
    assert pass_res.json()["is_featured"] is True


def test_college_stats(client, db_session):
    admin_headers = get_auth_headers(
        client,
        email="stats_admin@example.com",
        college_code="CAMPUS-2026",
        full_name="Statistics Officer",
    )
    u_admin = db_session.query(User).filter_by(email="stats_admin@example.com").first()
    u_admin.role = "college_admin"
    db_session.commit()

    # Create a student and an idea
    s_headers = get_auth_headers(
        client,
        email="stats_student@example.com",
        college_code="CAMPUS-2026",
        full_name="Stat Student",
    )
    client.post(
        "/ideas",
        json={
            "title": "Solar Powered Quadcopter Project",
            "problem": "Quadcopter flight duration is limited by standard lithium polymer battery capacities.",
            "help_needed": {"skills": ["Solar", "Aero"], "roles": ["Engineer"]},
            "stage": "concept",
            "tags": ["solar", "hardware"],
            "display_nickname": "SolarHawk",
            "reveal_name": False,
            "consent_featured": True,
            "accept_code_of_conduct": True,
        },
        headers=s_headers,
    )

    stats_res = client.get("/college/ideas/stats", headers=admin_headers)
    assert stats_res.status_code == 200
    stats = stats_res.json()
    assert "total_ideas" in stats
    assert "teams_formed" in stats
    assert "active_teams" in stats
    assert "pending_reports_count" in stats
    assert stats["total_ideas"] >= 1


def test_code_of_conduct_enforcement(client):
    headers = get_auth_headers(
        client,
        email="conduct_tester@example.com",
        college_code="CAMPUS-2026",
        full_name="Conduct Tester",
    )
    res = client.post(
        "/ideas",
        json={
            "title": "Valid Idea Title For Conduct Test",
            "problem": "Problem statement with sufficient description and length.",
            "help_needed": {"skills": ["AI"], "roles": ["Dev"]},
            "stage": "concept",
            "tags": ["ai"],
            "display_nickname": "ConductFail",
            "reveal_name": False,
            "consent_featured": False,
            "accept_code_of_conduct": False,
        },
        headers=headers,
    )
    assert res.status_code in [400, 422]
