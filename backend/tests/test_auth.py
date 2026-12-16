def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_signup_success(client):
    payload = {
        "email": "student@example.com",
        "password": "Password123!",
        "full_name": "Aarav Sharma",
        "university_registration_number": "2026REG001",
        "college_code": "CAMPUS-2026",
        "consent_given": True,
    }
    response = client.post("/auth/signup", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "student@example.com"
    assert data["full_name"] == "Aarav Sharma"
    assert data["university_registration_number"] == "2026REG001"
    assert data["admission_status"] == "PENDING_APPROVAL"
    assert data["college_id"] is None
    assert "id" in data
    assert "hashed_password" not in data


def test_signup_duplicate_email_fails(client):
    payload = {
        "email": "duplicate@example.com",
        "password": "Password123!",
        "full_name": "Rohan Verma",
        "university_registration_number": "2026REG002",
        "college_code": "CAMPUS-2026",
        "consent_given": True,
    }
    first_res = client.post("/auth/signup", json=payload)
    assert first_res.status_code == 201

    second_res = client.post("/auth/signup", json=payload)
    assert second_res.status_code == 400
    # M-SEC-05: duplicate signup is indistinguishable (no enumeration oracle).
    assert "already exists" not in second_res.json()["detail"].lower()
    assert "registration could not be completed" in second_res.json()["detail"].lower()


def test_signup_validation_short_password(client):
    payload = {
        "email": "short@example.com",
        "password": "short",
        "full_name": "Pooja Patel",
        "university_registration_number": "2026REG003",
        "college_code": "CAMPUS-2026",
        "consent_given": True,
    }
    response = client.post("/auth/signup", json=payload)
    assert response.status_code == 422


def test_signup_validation_invalid_email(client):
    payload = {
        "email": "not-an-email",
        "password": "ValidPassword123!",
        "full_name": "Pooja Patel",
        "university_registration_number": "2026REG004",
        "college_code": "CAMPUS-2026",
        "consent_given": True,
    }
    response = client.post("/auth/signup", json=payload)
    assert response.status_code == 422


def test_login_success(client):
    signup_payload = {
        "email": "loginuser@example.com",
        "password": "SecurePassword123",
        "full_name": "Priya Nair",
        "university_registration_number": "2026REG005",
        "college_code": "CAMPUS-2026",
        "consent_given": True,
    }
    signup_res = client.post("/auth/signup", json=signup_payload)
    assert signup_res.status_code == 201

    login_payload = {
        "email": "loginuser@example.com",
        "password": "SecurePassword123",
    }
    login_res = client.post("/auth/login", json=login_payload)
    assert login_res.status_code == 200
    token_data = login_res.json()
    assert "access_token" in token_data
    assert token_data["token_type"] == "bearer"
    assert len(token_data["access_token"]) > 20


def test_login_wrong_password_fails(client):
    signup_payload = {
        "email": "wrongpwd@example.com",
        "password": "CorrectPassword123",
        "full_name": "Karan Mehra",
        "university_registration_number": "2026REG006",
        "college_code": "CAMPUS-2026",
        "consent_given": True,
    }
    client.post("/auth/signup", json=signup_payload)

    login_res = client.post(
        "/auth/login",
        json={"email": "wrongpwd@example.com", "password": "WrongPassword123"},
    )
    assert login_res.status_code == 401
    assert "invalid email or password" in login_res.json()["detail"].lower()


def test_login_nonexistent_user_fails(client):
    login_res = client.post(
        "/auth/login",
        json={"email": "nonexistent@example.com", "password": "AnyPassword123"},
    )
    assert login_res.status_code == 401


def test_auth_me_needs_token(client):
    response = client.get("/auth/me")
    assert response.status_code == 401
    assert "authentication required" in response.json()["detail"].lower()


def test_auth_me_invalid_token(client):
    headers = {"Authorization": "Bearer invalid.token.payload"}
    response = client.get("/auth/me", headers=headers)
    assert response.status_code == 401


def test_auth_me_success_with_valid_token(client):
    signup_payload = {
        "email": "me_user@example.com",
        "password": "SuperPassword123",
        "full_name": "Ananya Joshi",
        "university_registration_number": "2026REG007",
        "college_code": "CAMPUS-2026",
        "consent_given": True,
    }
    client.post("/auth/signup", json=signup_payload)

    login_res = client.post(
        "/auth/login",
        json={"email": "me_user@example.com", "password": "SuperPassword123"},
    )
    token = login_res.json()["access_token"]

    headers = {"Authorization": f"Bearer {token}"}
    me_res = client.get("/auth/me", headers=headers)
    assert me_res.status_code == 200
    data = me_res.json()
    assert data["email"] == "me_user@example.com"
    assert data["full_name"] == "Ananya Joshi"
    assert "id" in data


def test_failed_login_rate_limiting(client):
    email = "brute_force_target@example.com"
    signup_payload = {
        "email": email,
        "password": "CorrectPassword123!",
        "full_name": "Target User",
        "university_registration_number": "2026REG008",
        "college_code": "CAMPUS-2026",
        "consent_given": True,
    }
    client.post("/auth/signup", json=signup_payload)

    # 5 failed attempts
    for _ in range(5):
        res = client.post("/auth/login", json={"email": email, "password": "WrongPassword"})
        assert res.status_code == 401

    # 6th attempt should be blocked with 429
    blocked_res = client.post("/auth/login", json={"email": email, "password": "WrongPassword"})
    assert blocked_res.status_code == 429
    assert "too many failed login attempts" in blocked_res.json()["detail"].lower()


def test_delete_account_cascades_and_preserves_other_users(client, db_session):
    from app.models.user import User

    # User A
    client.post("/auth/signup", json={
        "email": "user_a_del@example.com",
        "password": "Password123!",
        "full_name": "User To Delete",
        "university_registration_number": "2026REG009",
        "college_code": "CAMPUS-2026",
        "consent_given": True,
    })
    user_a = db_session.query(User).filter(User.email == "user_a_del@example.com").one()
    user_a.admission_status = "APPROVED"
    user_a.college_id = 1
    db_session.commit()

    token_a = client.post("/auth/login", json={
        "email": "user_a_del@example.com",
        "password": "Password123!",
    }).json()["access_token"]
    headers_a = {"Authorization": f"Bearer {token_a}"}

    # Set up profile for User A
    put_res = client.put("/profile", json={
        "college_name": "IIT Bombay",
        "course": "B.Tech CSE",
        "year_of_study": 3,
        "skills": ["Python", "Django"],
        "interests": ["Backend"],
        "target_role": "Full Stack Web Developer",
        "hours_per_week": 15,
        "short_goal": "Get an internship",
    }, headers=headers_a)
    assert put_res.status_code == 200

    # User B
    client.post("/auth/signup", json={
        "email": "user_b_keep@example.com",
        "password": "Password123!",
        "full_name": "User To Keep",
        "university_registration_number": "2026REG010",
        "college_code": "CAMPUS-2026",
        "consent_given": True,
    })
    token_b = client.post("/auth/login", json={
        "email": "user_b_keep@example.com",
        "password": "Password123!",
    }).json()["access_token"]
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # User A deletes account
    del_res = client.delete("/auth/me", headers=headers_a)
    assert del_res.status_code == 204

    # User A cannot authenticate or access endpoints
    me_a = client.get("/auth/me", headers=headers_a)
    assert me_a.status_code == 401

    # User B is completely intact
    me_b = client.get("/auth/me", headers=headers_b)
    assert me_b.status_code == 200
    assert me_b.json()["email"] == "user_b_keep@example.com"


def test_security_headers_present(client):
    res = client.get("/health")
    assert res.headers["x-content-type-options"] == "nosniff"
    assert res.headers["x-frame-options"] == "DENY"
    assert res.headers["referrer-policy"] == "strict-origin-when-cross-origin"

