import pytest
from unittest.mock import patch

from app.schemas.plan import PlanResult
from tests.test_plans import (
    SAMPLE_PLAN_RESULT,
    get_auth_headers,
    mock_generate_structured_success,
)


def sample_onboarding_payload(duration_months: int = 3, domain_id: int = 1) -> dict:
    return {
        "college_name": "Demo Institute of Technology",
        "course": "B.Tech CSE/IT",
        "year_of_study": 4,
        "domain_id": domain_id,
        "target_role": "Java Developer",
        "duration_months": duration_months,
        "onboarding_completed": True,
        "self_rated_skills": [
            {"skill": "Java", "level": "Intermediate"},
            {"skill": "Spring Boot", "level": "Basic"},
            {"skill": "SQL", "level": "Advanced"},
        ],
        "interests": ["Backend Systems", "Microservices"],
        "short_goal": "Crack technical product campus interviews.",
    }


def test_onboarding_profile_with_3_and_6_months(client):
    headers_3m = get_auth_headers(client, email="student_3m@example.com")
    payload_3m = sample_onboarding_payload(duration_months=3)

    res_3m = client.put("/profile", json=payload_3m, headers=headers_3m)
    assert res_3m.status_code == 200
    data_3m = res_3m.json()
    assert data_3m["duration_months"] == 3
    assert data_3m["onboarding_completed"] is True
    assert len(data_3m["self_rated_skills"]) == 3
    assert data_3m["self_rated_skills"][0]["skill"] == "Java"
    assert data_3m["self_rated_skills"][0]["level"] == "Intermediate"
    assert "Java" in data_3m["skills"]

    headers_6m = get_auth_headers(client, email="student_6m@example.com")
    payload_6m = sample_onboarding_payload(duration_months=6)

    res_6m = client.put("/profile", json=payload_6m, headers=headers_6m)
    assert res_6m.status_code == 200
    data_6m = res_6m.json()
    assert data_6m["duration_months"] == 6
    assert data_6m["onboarding_completed"] is True


def test_invalid_duration_months_rejected(client):
    headers = get_auth_headers(client, email="invalid_dur@example.com")
    payload = sample_onboarding_payload()
    payload["duration_months"] = 15  # Must be between 3 and 12

    res = client.put("/profile", json=payload, headers=headers)
    assert res.status_code == 422


def test_onboarding_status_endpoint(client):
    headers = get_auth_headers(client, email="onboarding_status_check@example.com")

    # Before onboarding
    res_before = client.get("/profile/onboarding-status", headers=headers)
    assert res_before.status_code == 200
    assert res_before.json()["onboarding_completed"] is False
    assert res_before.json()["domain_id"] is None

    # After onboarding
    payload = sample_onboarding_payload(duration_months=3, domain_id=1)
    client.put("/profile", json=payload, headers=headers)

    res_after = client.get("/profile/onboarding-status", headers=headers)
    assert res_after.status_code == 200
    assert res_after.json()["onboarding_completed"] is True
    assert res_after.json()["domain_id"] == 1
    assert res_after.json()["duration_months"] == 3


def test_plan_generation_blocked_when_onboarding_incomplete(client):
    headers = get_auth_headers(client, email="incomplete_onboarding@example.com")
    payload = sample_onboarding_payload()
    payload["onboarding_completed"] = False

    client.put("/profile", json=payload, headers=headers)

    res = client.post("/plans/generate", headers=headers)
    assert res.status_code == 400
    assert "onboarding" in res.json()["detail"].lower()


@patch("app.ai.gemini_client.GeminiClient.generate_structured", side_effect=mock_generate_structured_success)
def test_change_domain_flow_and_preserves_plans(mock_ai, client):
    headers = get_auth_headers(client, email="domain_switcher@example.com")

    # 1. Complete onboarding in Java Developer (domain 1)
    payload = sample_onboarding_payload(domain_id=1)
    put_res = client.put("/profile", json=payload, headers=headers)
    assert put_res.status_code == 200
    assert put_res.json()["domain_id"] == 1

    # 2. Generate a plan
    gen_res = client.post("/plans/generate", headers=headers)
    assert gen_res.status_code == 201
    plan_id = gen_res.json()["id"]

    # 3. Change domain to Python Developer (domain 2)
    change_res = client.post("/profile/change-domain", json={"domain_id": 2}, headers=headers)
    assert change_res.status_code == 200
    updated_profile = change_res.json()
    assert updated_profile["domain_id"] == 2
    assert updated_profile["target_role"] == "Python Developer"
    assert updated_profile["onboarding_completed"] is False
    assert updated_profile["self_rated_skills"] == []

    # 4. Verify historical plan is preserved
    plans_list = client.get("/plans", headers=headers).json()
    assert len(plans_list) == 1
    assert plans_list[0]["id"] == plan_id


def test_change_domain_invalid_domain_fails(client):
    headers = get_auth_headers(client, email="invalid_domain_switch@example.com")
    payload = sample_onboarding_payload(domain_id=1)
    client.put("/profile", json=payload, headers=headers)

    res = client.post("/profile/change-domain", json={"domain_id": 9999}, headers=headers)
    assert res.status_code == 404
