def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_signup_success(client):
    payload = {
        "email": "student@example.com",
        "password": "Password123!",
        "full_name": "Aarav Sharma",
    }
    response = client.post("/auth/signup", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "student@example.com"
    assert data["full_name"] == "Aarav Sharma"
    assert "id" in data
    assert "hashed_password" not in data


def test_signup_duplicate_email_fails(client):
    payload = {
        "email": "duplicate@example.com",
        "password": "Password123!",
        "full_name": "Rohan Verma",
    }
    first_res = client.post("/auth/signup", json=payload)
    assert first_res.status_code == 201

    second_res = client.post("/auth/signup", json=payload)
    assert second_res.status_code == 400
    assert "already exists" in second_res.json()["detail"].lower()


def test_signup_validation_short_password(client):
    payload = {
        "email": "short@example.com",
        "password": "short",
        "full_name": "Pooja Patel",
    }
    response = client.post("/auth/signup", json=payload)
    assert response.status_code == 422


def test_signup_validation_invalid_email(client):
    payload = {
        "email": "not-an-email",
        "password": "ValidPassword123!",
        "full_name": "Pooja Patel",
    }
    response = client.post("/auth/signup", json=payload)
    assert response.status_code == 422


def test_login_success(client):
    signup_payload = {
        "email": "loginuser@example.com",
        "password": "SecurePassword123",
        "full_name": "Priya Nair",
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
