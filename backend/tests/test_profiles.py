def get_auth_headers(client, email: str = "student@example.com") -> dict[str, str]:
    """Helper to register and login a user, returning Authorization headers."""
    signup_data = {
        "email": email,
        "password": "SecurePassword123!",
        "full_name": "Test Student",
        "college_code": "CAMPUS-2026",
        "consent_given": True,
    }
    client.post("/auth/signup", json=signup_data)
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

    # Create profile via PUT
    put_res = client.put("/profile", json=payload, headers=headers)
    assert put_res.status_code == 200
    created = put_res.json()
    assert created["college_name"] == "IIT Bombay"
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
    assert fetched["college_name"] == "IIT Bombay"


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
    assert updated["college_name"] == "IIT Delhi"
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

    # Student A still gets Student A's profile
    get_a = client.get("/profile", headers=headers_a).json()
    assert get_a["college_name"] == "College A"
    assert get_a["target_role"] == "Full Stack Web Developer"

    # Student B still gets Student B's profile
    get_b = client.get("/profile", headers=headers_b).json()
    assert get_b["college_name"] == "College B"
    assert get_b["target_role"] == "Data Analyst"
