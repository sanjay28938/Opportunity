import pytest
from app.config import settings
from app.models.college import College
from app.models.user import User


def get_auth_headers(
    client,
    email: str = "comm_tester@example.com",
    role: str = "student",
    college_code: str = "CAMPUS-2026",
) -> dict[str, str]:
    from tests.conftest import TestingSessionLocal

    signup_data = {
        "email": email,
        "password": "SecurePassword123!",
        "full_name": "Community Tester",
        "university_registration_number": f"REG-{abs(hash(email)) % 1000000:06d}",
        "college_code": college_code,
        "consent_given": True,
    }
    client.post("/auth/signup", json=signup_data)
    with TestingSessionLocal() as s:
        c = s.query(College).filter(College.college_code == college_code.upper()).one()
        u = s.query(User).filter(User.email == email).one()
        u.admission_status = "APPROVED"
        u.college_id = c.id
        s.commit()
    login_res = client.post(
        "/auth/login",
        json={"email": email, "password": "SecurePassword123!"},
    )
    token = login_res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_campus_problem_posting_and_retrieval(client):
    headers = get_auth_headers(client, email="student_q1@example.com", college_code="CAMPUS-2026")

    # 1. Post a new problem
    problem_payload = {
        "title": "React useEffect infinite re-render loop with array dependency",
        "description": "I am fetching student data inside useEffect and setting state, but the component keeps re-rendering infinitely.",
        "code_snippet": "useEffect(() => { fetchData().then(data => setData(data)); }, [data]);",
        "domain": "Full Stack Web",
    }
    post_res = client.post("/community/problems", json=problem_payload, headers=headers)
    assert post_res.status_code == 201
    prob = post_res.json()
    assert prob["title"] == problem_payload["title"]
    assert prob["status"] == "open"
    assert prob["solution_count"] == 0
    prob_id = prob["id"]

    # 2. List problems for caller's college
    list_res = client.get("/community/problems", headers=headers)
    assert list_res.status_code == 200
    problems = list_res.json()
    assert any(p["id"] == prob_id for p in problems)

    # 3. Get problem details
    detail_res = client.get(f"/community/problems/{prob_id}", headers=headers)
    assert detail_res.status_code == 200
    detail = detail_res.json()
    assert detail["id"] == prob_id
    assert len(detail["solutions"]) == 0


def test_campus_problem_solution_and_acceptance(client):
    author_headers = get_auth_headers(client, email="author_q2@example.com", college_code="CAMPUS-2026")
    peer_headers = get_auth_headers(client, email="peer_q2@example.com", college_code="CAMPUS-2026")

    # Author posts problem
    post_res = client.post(
        "/community/problems",
        json={
            "title": "FastAPI async database session error with SQLAlchemy",
            "description": "Receiving greenlet_spawn error when using async session with synchronous query.",
            "code_snippet": "result = db.query(User).all()",
            "domain": "Python",
        },
        headers=author_headers,
    )
    assert post_res.status_code == 201
    prob_id = post_res.json()["id"]

    # Peer posts a solution
    sol_payload = {
        "solution_text": "You are calling the synchronous db.query() method instead of db.execute(select(User)). Use the 2.0 select syntax with await.",
        "code_snippet": "result = await db.scalars(select(User))",
    }
    sol_res = client.post(
        f"/community/problems/{prob_id}/solutions",
        json=sol_payload,
        headers=peer_headers,
    )
    assert sol_res.status_code == 201
    sol = sol_res.json()
    assert sol["is_accepted"] is False
    sol_id = sol["id"]

    # Problem details now has 1 solution
    detail_res = client.get(f"/community/problems/{prob_id}", headers=author_headers)
    assert detail_res.status_code == 200
    assert len(detail_res.json()["solutions"]) == 1

    # Author accepts the solution
    accept_res = client.post(f"/community/solutions/{sol_id}/accept", headers=author_headers)
    assert accept_res.status_code == 200
    accepted_sol = accept_res.json()
    assert accepted_sol["is_accepted"] is True

    # Problem status is now resolved
    updated_prob = client.get(f"/community/problems/{prob_id}", headers=author_headers).json()
    assert updated_prob["status"] == "resolved"
    assert updated_prob["has_accepted_solution"] is True


def test_college_isolation_security(client, db_session):
    # Setup College 2
    col2 = College(name="Second College", city="Bangalore", college_code="COLLEGE-2", status="active")
    db_session.add(col2)
    db_session.commit()

    # Setup students from two different colleges
    headers_college_a = get_auth_headers(client, email="student_a@collegea.com", college_code="CAMPUS-2026")
    headers_college_b = get_auth_headers(client, email="student_b@collegeb.com", college_code="COLLEGE-2")

    # College A posts problem
    post_res = client.post(
        "/community/problems",
        json={
            "title": "College A Internal Project Issue",
            "description": "Issue with our campus deployment cluster.",
            "domain": "DevOps",
        },
        headers=headers_college_a,
    )
    assert post_res.status_code == 201
    prob_id_a = post_res.json()["id"]

    # College B lists problems: MUST NOT see College A's problem
    list_b = client.get("/community/problems", headers=headers_college_b).json()
    assert not any(p["id"] == prob_id_a for p in list_b)

    # College B tries to view College A's problem directly: MUST be 404/unauthorized
    view_b = client.get(f"/community/problems/{prob_id_a}", headers=headers_college_b)
    assert view_b.status_code in (403, 404)
