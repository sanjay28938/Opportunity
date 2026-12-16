def get_auth_headers(client, email: str = "student@example.com") -> dict[str, str]:
    """Helper to register, approve in test DB, and login a user, returning Authorization headers."""
    from tests.conftest import TestingSessionLocal
    from app.models.user import User

    signup_data = {
        "email": email,
        "password": "SecurePassword123!",
        "full_name": "Test Student",
        "university_registration_number": f"REG-{abs(hash(email)) % 1000000:06d}",
        "college_code": "CAMPUS-2026",
        "consent_given": True,
    }
    client.post("/auth/signup", json=signup_data)
    with TestingSessionLocal() as s:
        u = s.query(User).filter(User.email == email).one()
        u.admission_status = "APPROVED"
        u.college_id = 1
        s.commit()
    login_res = client.post(
        "/auth/login",
        json={"email": email, "password": "SecurePassword123!"},
    )
    token = login_res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def sample_profile_data() -> dict:
    return {
        "college_name": "IIT Bombay",
        "course": "B.Tech Computer Science",
        "year_of_study": 3,
        "skills": ["Python", "JavaScript", "SQL"],
        "interests": ["Full Stack", "Open Source"],
        "target_role": "Full Stack Web Developer",
        "hours_per_week": 20,
        "short_goal": "Crack a product company internship in 6 months",
    }


def test_profile_requires_auth(client):
    response = client.get("/profile")
    assert response.status_code == 401


def test_get_profile_not_found_initially(client):
    headers = get_auth_headers(client, email="noprofile@example.com")
    response = client.get("/profile", headers=headers)
    assert response.status_code == 404
    assert "profile not found" in response.json()["detail"].lower()


def test_create_and_get_profile(client):
    headers = get_auth_headers(client, email="createprofile@example.com")
    payload = sample_profile_data()

    # Create profile via PUT (backend enforces verified college assignment over client college_name)
    put_res = client.put("/profile", json=payload, headers=headers)
    assert put_res.status_code == 200
    created = put_res.json()
    assert created["college_name"] == "Demo Institute of Technology"
    assert created["target_role"] == "Full Stack Web Developer"
    assert created["skills"] == ["Python", "JavaScript", "SQL"]
    assert created["hours_per_week"] == 20
    assert "id" in created
    assert "user_id" in created

    # Fetch profile via GET
    get_res = client.get("/profile", headers=headers)
    assert get_res.status_code == 200
    fetched = get_res.json()
    assert fetched["id"] == created["id"]
    assert fetched["college_name"] == "Demo Institute of Technology"


def test_update_profile_upsert(client):
    headers = get_auth_headers(client, email="updateprofile@example.com")
    payload = sample_profile_data()
    client.put("/profile", json=payload, headers=headers)

    # Update profile
    payload["college_name"] = "IIT Delhi"
    payload["target_role"] = "Data Analyst"
    payload["hours_per_week"] = 25
    payload["skills"] = ["Python", "Pandas", "NumPy"]

    update_res = client.put("/profile", json=payload, headers=headers)
    assert update_res.status_code == 200
    updated = update_res.json()
    assert updated["college_name"] == "Demo Institute of Technology"
    assert updated["target_role"] == "Data Analyst"
    assert updated["hours_per_week"] == 25
    assert updated["skills"] == ["Python", "Pandas", "NumPy"]


def test_invalid_target_role_rejected(client):
    headers = get_auth_headers(client, email="invalidrole@example.com")
    payload = sample_profile_data()
    payload["target_role"] = "DevOps Engineer"  # Not a seeded domain in DB

    response = client.put("/profile", json=payload, headers=headers)
    assert response.status_code == 422


def test_hours_per_week_validation(client):
    headers = get_auth_headers(client, email="hoursval@example.com")
    payload = sample_profile_data()

    payload["hours_per_week"] = 0
    res_zero = client.put("/profile", json=payload, headers=headers)
    assert res_zero.status_code == 422

    payload["hours_per_week"] = 61
    res_high = client.put("/profile", json=payload, headers=headers)
    assert res_high.status_code == 422


def test_year_of_study_validation(client):
    headers = get_auth_headers(client, email="yearval@example.com")
    payload = sample_profile_data()

    payload["year_of_study"] = 0
    assert client.put("/profile", json=payload, headers=headers).status_code == 422

    payload["year_of_study"] = 7
    assert client.put("/profile", json=payload, headers=headers).status_code == 422


def test_skills_validation_limits(client):
    headers = get_auth_headers(client, email="skillsval@example.com")
    payload = sample_profile_data()

    # Empty skills list
    payload["skills"] = []
    assert client.put("/profile", json=payload, headers=headers).status_code == 422

    # Skill exceeding 50 characters
    payload["skills"] = ["A" * 51]
    assert client.put("/profile", json=payload, headers=headers).status_code == 422


def test_registry_competency_names_fit_profile_skill_limit():
    """Regression: every registry competency becomes a selectable onboarding skill,
    so each name must fit the 50-char skills limit or profile upsert returns 422."""
    from app.services.domain_registry import list_all_registry_domains

    for entry in list_all_registry_domains():
        for competency in entry.suggested_competencies:
            assert len(competency) <= 50, f"Domain {entry.id} competency exceeds 50 chars: {competency!r}"


def test_user_cannot_access_or_modify_another_users_profile(client):
    headers_a = get_auth_headers(client, email="student_a@example.com")
    headers_b = get_auth_headers(client, email="student_b@example.com")

    # Student A creates a profile
    payload_a = sample_profile_data()
    payload_a["college_name"] = "College A"
    payload_a["target_role"] = "Full Stack Web Developer"
    res_a = client.put("/profile", json=payload_a, headers=headers_a)
    assert res_a.status_code == 200
    profile_a = res_a.json()

    # Student B should NOT have a profile yet (must get 404, not Student A's data)
    res_b = client.get("/profile", headers=headers_b)
    assert res_b.status_code == 404

    # Student B creates their own profile
    payload_b = sample_profile_data()
    payload_b["college_name"] = "College B"
    payload_b["target_role"] = "Data Analyst"
    res_b_create = client.put("/profile", json=payload_b, headers=headers_b)
    assert res_b_create.status_code == 200
    profile_b = res_b_create.json()

    # Confirm isolation: IDs and user_ids are completely distinct
    assert profile_a["id"] != profile_b["id"]
    assert profile_a["user_id"] != profile_b["user_id"]

    # Student A still gets Student A's profile (assigned college preserved)
    get_a = client.get("/profile", headers=headers_a).json()
    assert get_a["college_name"] == "Demo Institute of Technology"
    assert get_a["target_role"] == "Full Stack Web Developer"

    # Student B still gets Student B's profile
    get_b = client.get("/profile", headers=headers_b).json()
    assert get_b["college_name"] == "Demo Institute of Technology"
    assert get_b["target_role"] == "Data Analyst"


def test_profile_bca_even_semesters_persistence_and_retrieval(client):
    """Verify explicit persistence and GET retrieval of BCA Semesters 2, 4, and 6."""
    headers = get_auth_headers(client, email="bca_even_sem@example.com")
    payload = sample_profile_data()
    payload["course"] = "BCA"
    payload["degree_duration_years"] = 3

    # Semester 2
    payload["year_of_study"] = 1
    payload["current_semester"] = 2
    res = client.put("/profile", json=payload, headers=headers)
    assert res.status_code == 200
    assert res.json()["current_semester"] == 2
    assert res.json()["degree_duration_years"] == 3
    get_res = client.get("/profile", headers=headers)
    assert get_res.json()["current_semester"] == 2

    # Semester 4
    payload["year_of_study"] = 2
    payload["current_semester"] = 4
    res = client.put("/profile", json=payload, headers=headers)
    assert res.status_code == 200
    assert res.json()["current_semester"] == 4
    assert client.get("/profile", headers=headers).json()["current_semester"] == 4

    # Semester 6
    payload["year_of_study"] = 3
    payload["current_semester"] = 6
    res = client.put("/profile", json=payload, headers=headers)
    assert res.status_code == 200
    assert res.json()["current_semester"] == 6
    assert client.get("/profile", headers=headers).json()["current_semester"] == 6


def test_profile_mca_semester_4_persistence_and_retrieval(client):
    """Verify explicit persistence and GET retrieval of MCA Semester 4."""
    headers = get_auth_headers(client, email="mca_sem4@example.com")
    payload = sample_profile_data()
    payload["course"] = "MCA"
    payload["degree_duration_years"] = 2
    payload["year_of_study"] = 2
    payload["current_semester"] = 4

    res = client.put("/profile", json=payload, headers=headers)
    assert res.status_code == 200
    assert res.json()["current_semester"] == 4
    assert res.json()["degree_duration_years"] == 2
    assert client.get("/profile", headers=headers).json()["current_semester"] == 4


def test_profile_update_preserves_confirmed_semester_when_omitted(client):
    """Verify existing Semester 4 remains Semester 4 when an update payload omits current_semester."""
    headers = get_auth_headers(client, email="preserve_sem@example.com")
    payload = sample_profile_data()
    payload["course"] = "MCA"
    payload["year_of_study"] = 2
    payload["current_semester"] = 4

    # Initial creation with confirmed Semester 4
    res = client.put("/profile", json=payload, headers=headers)
    assert res.status_code == 200
    assert res.json()["current_semester"] == 4

    # Update payload omits current_semester (e.g. updating skills & hours only)
    update_payload = sample_profile_data()
    update_payload["course"] = "MCA"
    update_payload["year_of_study"] = 2
    update_payload["hours_per_week"] = 25
    update_payload["skills"] = ["Java", "Spring Boot"]
    # Explicitly verify key is absent / None
    assert "current_semester" not in update_payload

    update_res = client.put("/profile", json=update_payload, headers=headers)
    assert update_res.status_code == 200
    # Must preserve Semester 4, NOT overwrite with year_of_study * 2 - 1 = 3
    assert update_res.json()["current_semester"] == 4

    # Verify GET retrieval also returns preserved Semester 4
    get_res = client.get("/profile", headers=headers)
    assert get_res.json()["current_semester"] == 4
    assert get_res.json()["hours_per_week"] == 25


def test_profile_new_profile_omits_semester_retains_none(client):
    """Verify new profile created without current_semester retains None (no formula fabrication)."""
    headers = get_auth_headers(client, email="none_sem@example.com")
    payload = sample_profile_data()
    payload["course"] = "BCA"
    payload["year_of_study"] = 2
    assert "current_semester" not in payload

    res = client.put("/profile", json=payload, headers=headers)
    assert res.status_code == 200
    assert res.json()["current_semester"] is None

    get_res = client.get("/profile", headers=headers)
    assert get_res.json()["current_semester"] is None


def test_profile_legacy_profile_none_remains_none_after_unrelated_update(client):
    """Verify legacy profile with None semester remains None after unrelated updates."""
    headers = get_auth_headers(client, email="legacy_none@example.com")
    payload = sample_profile_data()
    payload["course"] = "BCA"
    payload["year_of_study"] = 1

    res = client.put("/profile", json=payload, headers=headers)
    assert res.status_code == 200
    assert res.json()["current_semester"] is None

    # Unrelated update (college assignment stays backend-enforced)
    payload["college_name"] = "Updated College"
    payload["hours_per_week"] = 22
    update_res = client.put("/profile", json=payload, headers=headers)
    assert update_res.status_code == 200
    assert update_res.json()["current_semester"] is None
    assert update_res.json()["college_name"] == "Demo Institute of Technology"


def test_profile_bca_semester_boundary_validation_http_422(client):
    """Verify BCA semester > 6 returns HTTP 422."""
    headers = get_auth_headers(client, email="bca_invalid_sem@example.com")
    payload = sample_profile_data()
    payload["course"] = "BCA"
    payload["year_of_study"] = 3
    payload["current_semester"] = 7

    res = client.put("/profile", json=payload, headers=headers)
    assert res.status_code == 422
    assert "between 1 and 6" in str(res.json()["detail"])


def test_profile_mca_semester_boundary_validation_http_422(client):
    """Verify MCA semester > 4 returns HTTP 422."""
    headers = get_auth_headers(client, email="mca_invalid_sem@example.com")
    payload = sample_profile_data()
    payload["course"] = "MCA"
    payload["year_of_study"] = 2
    payload["current_semester"] = 5

    res = client.put("/profile", json=payload, headers=headers)
    assert res.status_code == 422
    assert "between 1 and 4" in str(res.json()["detail"])


def test_profile_invalid_degree_duration_rejected_http_422(client):
    """Verify mismatched degree duration for BCA and MCA returns HTTP 422."""
    headers = get_auth_headers(client, email="invalid_duration@example.com")
    payload = sample_profile_data()
    payload["course"] = "MCA"
    payload["degree_duration_years"] = 3  # MCA must be 2

    res = client.put("/profile", json=payload, headers=headers)
    assert res.status_code == 422
    assert "MCA must be 2 years" in str(res.json()["detail"])

    payload["course"] = "BCA"
    payload["degree_duration_years"] = 2  # BCA must be 3
    res_bca = client.put("/profile", json=payload, headers=headers)
    assert res_bca.status_code == 422
    assert "BCA must be 3 years" in str(res_bca.json()["detail"])


def test_profile_unrelated_degree_boundary_unrestricted(client):
    """Verify non-BCA/MCA degrees (e.g. B.Tech) are not restricted by BCA/MCA limits."""
    headers = get_auth_headers(client, email="btech_sem@example.com")
    payload = sample_profile_data()
    payload["course"] = "B.Tech CSE"
    payload["year_of_study"] = 4
    payload["degree_duration_years"] = 4
    payload["current_semester"] = 8

    res = client.put("/profile", json=payload, headers=headers)
    assert res.status_code == 200
    assert res.json()["current_semester"] == 8
    assert res.json()["degree_duration_years"] == 4

