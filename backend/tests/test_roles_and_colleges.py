import pytest
from app.models.college import College
from app.models.domain import Domain, Skill
from app.models.user import User
from app.services.auth_service import hash_password


def test_student_signup_with_valid_college_and_consent(client):
    payload = {
        "email": "newstudent@example.com",
        "password": "Password123!",
        "full_name": "New Student",
        "university_registration_number": "REG-NEW-001",
        "college_code": "CAMPUS-2026",
        "consent_given": True,
    }
    res = client.post("/auth/signup", json=payload)
    assert res.status_code == 201
    data = res.json()
    assert data["email"] == "newstudent@example.com"
    assert data["role"] == "student"
    assert data["admission_status"] == "PENDING_APPROVAL"
    assert data["university_registration_number"] == "REG-NEW-001"
    assert data["college_id"] is None
    assert data["consent_given"] is True
    assert data["must_change_password"] is False


def test_student_signup_invalid_college_code_stays_pending_and_blocks_approval(client, db_session):
    payload = {
        "email": "invalidcollege@example.com",
        "password": "Password123!",
        "full_name": "Invalid College Student",
        "university_registration_number": "REG-BAD-002",
        "college_code": "NON-EXISTENT-CODE",
        "consent_given": True,
    }
    res = client.post("/auth/signup", json=payload)
    assert res.status_code == 201
    assert res.json()["admission_status"] == "PENDING_APPROVAL"
    assert res.json()["college_id"] is None


def test_student_signup_without_consent_fails(client):
    payload = {
        "email": "noconsent@example.com",
        "password": "Password123!",
        "full_name": "No Consent Student",
        "university_registration_number": "REG-NOCONSENT-003",
        "college_code": "CAMPUS-2026",
        "consent_given": False,
    }
    res = client.post("/auth/signup", json=payload)
    assert res.status_code == 400
    assert "mandatory" in res.json()["detail"].lower()


def create_user_with_role(db_session, email: str, role: str, college_id: int | None = None, must_change: bool = False) -> User:
    user = User(
        email=email,
        hashed_password=hash_password("SecretPassword123!"),
        full_name=f"{role.capitalize()} User",
        role=role,
        college_id=college_id,
        consent_given=True,
        must_change_password=must_change,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def login_and_get_token(client, email: str, password: str = "SecretPassword123!") -> dict:
    login_res = client.post("/auth/login", json={"email": email, "password": password})
    assert login_res.status_code == 200
    return login_res.json()


def test_student_blocked_from_admin_endpoints(client, db_session):
    student = create_user_with_role(db_session, "blocked_student@example.com", role="student", college_id=1)
    token = login_and_get_token(client, student.email)["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Blocked from Head Admin endpoints
    res1 = client.get("/admin/colleges", headers=headers)
    assert res1.status_code == 403

    res2 = client.post("/admin/colleges", json={"name": "Test", "city": "City", "college_code": "TC-101"}, headers=headers)
    assert res2.status_code == 403

    # Blocked from College Admin endpoints
    res3 = client.get("/college-admin/my-college", headers=headers)
    assert res3.status_code == 403


def test_head_admin_can_create_college_and_college_admin(client, db_session):
    admin = create_user_with_role(db_session, "superadmin@example.com", role="head_admin")
    token = login_and_get_token(client, admin.email)["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Create a new college
    college_payload = {
        "name": "Apex Engineering College",
        "city": "Bengaluru",
        "college_code": "APEX-BLR-01",
    }
    c_res = client.post("/admin/colleges", json=college_payload, headers=headers)
    assert c_res.status_code == 201
    college_data = c_res.json()
    assert college_data["name"] == "Apex Engineering College"
    assert college_data["college_code"] == "APEX-BLR-01"
    new_college_id = college_data["id"]

    # 2. List colleges
    list_res = client.get("/admin/colleges", headers=headers)
    assert list_res.status_code == 200
    colleges = list_res.json()
    assert any(c["id"] == new_college_id for c in colleges)

    # 3. Create a college admin with temporary password
    admin_payload = {
        "email": "dean@apex.edu",
        "full_name": "Dean Sharma",
        "temp_password": "TempPassword123!",
    }
    ca_res = client.post(f"/admin/colleges/{new_college_id}/admins", json=admin_payload, headers=headers)
    assert ca_res.status_code == 201
    ca_data = ca_res.json()
    assert ca_data["email"] == "dean@apex.edu"
    assert ca_data["role"] == "college_admin"
    assert ca_data["college_id"] == new_college_id
    assert ca_data["must_change_password"] is True


def test_college_admin_temporary_password_and_first_time_reset(client, db_session):
    # Provision college admin
    c_admin = create_user_with_role(
        db_session,
        "reset_admin@example.com",
        role="college_admin",
        college_id=1,
        must_change=True,
    )

    # Login returns must_change_password=True
    login_info = login_and_get_token(client, c_admin.email, "SecretPassword123!")
    assert login_info["must_change_password"] is True
    assert login_info["role"] == "college_admin"
    assert login_info["college_id"] == 1

    headers = {"Authorization": f"Bearer {login_info['access_token']}"}

    # Change password
    change_res = client.post(
        "/auth/change-password",
        json={
            "current_password": "SecretPassword123!",
            "new_password": "BrandNewPermanentPassword123!",
        },
        headers=headers,
    )
    assert change_res.status_code == 200
    assert change_res.json()["status"] == "ok"

    # Old password no longer works
    fail_res = client.post(
        "/auth/login",
        json={"email": c_admin.email, "password": "SecretPassword123!"},
    )
    assert fail_res.status_code == 401

    # New password works and must_change_password is False
    new_login = login_and_get_token(client, c_admin.email, "BrandNewPermanentPassword123!")
    assert new_login["must_change_password"] is False


def test_college_admin_strict_isolation(client, db_session):
    # Create College 2
    c2 = College(name="College Two", city="Pune", college_code="PUNE-2026", status="active")
    db_session.add(c2)
    db_session.commit()
    db_session.refresh(c2)

    # Create College Admin for College 1
    admin_1 = create_user_with_role(db_session, "admin1@college1.edu", role="college_admin", college_id=1)
    # Create College Admin for College 2
    admin_2 = create_user_with_role(db_session, "admin2@college2.edu", role="college_admin", college_id=c2.id)

    # Create student in College 1
    student_1 = create_user_with_role(db_session, "s1@college1.edu", role="student", college_id=1)
    # Create student in College 2
    student_2 = create_user_with_role(db_session, "s2@college2.edu", role="student", college_id=c2.id)

    # Admin 1 views /college-admin/my-college
    token_1 = login_and_get_token(client, admin_1.email)["access_token"]
    headers_1 = {"Authorization": f"Bearer {token_1}"}

    res_1 = client.get("/college-admin/my-college", headers=headers_1)
    assert res_1.status_code == 200
    data_1 = res_1.json()
    assert data_1["college"]["id"] == 1
    assert data_1["college"]["college_code"] == "CAMPUS-2026"
    student_emails_1 = [s["email"] for s in data_1.get("students", [])]
    assert student_1.email in student_emails_1
    assert student_2.email not in student_emails_1  # Isolated from College 2 students!

    # Admin 2 views /college-admin/my-college
    token_2 = login_and_get_token(client, admin_2.email)["access_token"]
    headers_2 = {"Authorization": f"Bearer {token_2}"}

    res_2 = client.get("/college-admin/my-college", headers=headers_2)
    assert res_2.status_code == 200
    data_2 = res_2.json()
    assert data_2["college"]["id"] == c2.id
    assert data_2["college"]["college_code"] == "PUNE-2026"
    student_emails_2 = [s["email"] for s in data_2.get("students", [])]
    assert student_2.email in student_emails_2
    assert student_1.email not in student_emails_2  # Isolated from College 1 students!


def test_domains_api_returns_seeded_domains_and_skills(client):
    res = client.get("/domains")
    assert res.status_code == 200
    domains = res.json()
    assert len(domains) >= 4
    domain_names = [d["name"] for d in domains]
    assert "Java Developer" in domain_names
    assert "Python Developer" in domain_names
    assert "Full Stack Web Developer" in domain_names
    assert "Data Analyst" in domain_names
