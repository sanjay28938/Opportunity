from unittest.mock import patch
import pytest
from app.config import settings
from app.models.plan import Plan, PlanStep
from app.models.user import User
from app.services.auth_service import create_access_token


def create_user_and_step(db_session, email="hint_student@example.com") -> tuple[User, PlanStep]:
    """Helper to create a user, plan, and plan_step in the test database."""
    user = User(
        email=email,
        hashed_password="hashed_pw_test",
        full_name="Hint Student",
    )
    db_session.add(user)
    db_session.flush()

    plan = Plan(
        user_id=user.id,
        target_role="Web Developer",
        result_json={
            "roadmap": {
                "phases": [
                    {
                        "name": "Phase 1: Foundations",
                        "steps": [
                            {
                                "title": "FastAPI Models",
                                "practice_tasks": [
                                    "Problem 1: Build a CRUD resource with Pydantic validation.",
                                    "Problem 2: Catch duplicate violations and return HTTP 409.",
                                ],
                            }
                        ],
                    }
                ]
            }
        },
        prompt_version="v1",
        source="template",
    )
    db_session.add(plan)
    db_session.flush()

    step = PlanStep(
        plan_id=plan.id,
        phase_name="Phase 1: Foundations",
        title="FastAPI Models",
        description="Design declarative database models",
        estimated_hours=5,
        step_type="practice",
        order_index=1,
        is_done=False,
    )
    db_session.add(step)
    db_session.commit()
    db_session.refresh(step)
    return user, step


def test_hint_attempt_too_short_fails(client, db_session):
    user, step = create_user_and_step(db_session, "short_attempt@example.com")
    token = create_access_token(str(user.id))
    headers = {"Authorization": f"Bearer {token}"}

    # Attempt with only 18 characters (< 30)
    payload = {
        "problem_index": 0,
        "attempt_text": "I tried a for loop",
        "level": 1,
    }
    response = client.post(f"/plan-steps/{step.id}/hint", json=payload, headers=headers)
    assert response.status_code == 422
    assert "at least 30 characters" in str(response.json()["detail"]).lower()


def test_hint_skipping_levels_fails(client, db_session):
    user, step = create_user_and_step(db_session, "skip_level@example.com")
    token = create_access_token(str(user.id))
    headers = {"Authorization": f"Bearer {token}"}

    # Requesting level 2 directly when level 1 has not been unlocked
    payload = {
        "problem_index": 0,
        "attempt_text": "I have created a dictionary and iterated through all elements to find duplicates.",
        "level": 2,
    }
    response = client.post(f"/plan-steps/{step.id}/hint", json=payload, headers=headers)
    assert response.status_code == 400
    assert "sequentially" in response.json()["detail"].lower()
    assert "next expected level is 1" in response.json()["detail"].lower()


def test_hint_above_max_level_fails(client, db_session):
    user, step = create_user_and_step(db_session, "max_level@example.com")
    token = create_access_token(str(user.id))
    headers = {"Authorization": f"Bearer {token}"}

    payload = {
        "problem_index": 0,
        "attempt_text": "I have defined the Pydantic schema and attempted validating input payloads.",
        "level": 5,
    }
    response = client.post(f"/plan-steps/{step.id}/hint", json=payload, headers=headers)
    assert response.status_code in (400, 422)


def test_hint_permission_isolation(client, db_session):
    user_a, step_a = create_user_and_step(db_session, "owner@example.com")
    user_b, _ = create_user_and_step(db_session, "attacker@example.com")

    token_b = create_access_token(str(user_b.id))
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # User B attempts to access User A's step
    payload = {
        "problem_index": 0,
        "attempt_text": "I have set up the database session and tried querying the user table directly.",
        "level": 1,
    }
    response = client.post(f"/plan-steps/{step_a.id}/hint", json=payload, headers=headers_b)
    assert response.status_code == 404

    # User B attempts to get hints for User A's step
    get_res = client.get(f"/plan-steps/{step_a.id}/hints", headers=headers_b)
    assert get_res.status_code == 404


def test_hint_success_unlocks_sequentially_and_lists(client, db_session):
    user, step = create_user_and_step(db_session, "sequential@example.com")
    token = create_access_token(str(user.id))
    headers = {"Authorization": f"Bearer {token}"}

    # Enable mock mode for reliable, fast test execution
    with patch("app.services.hint_service.is_mock_mode_active", return_value=True):
        # 1. Unlock Level 1
        res1 = client.post(
            f"/plan-steps/{step.id}/hint",
            json={
                "problem_index": 0,
                "attempt_text": "I defined the BaseModel schema but it fails when receiving null values.",
                "level": 1,
            },
            headers=headers,
        )
        assert res1.status_code == 200
        data1 = res1.json()
        assert data1["hint_level_used"] == 1
        assert "guiding question" in data1["hint_text"].lower()

        # 2. Unlock Level 2
        res2 = client.post(
            f"/plan-steps/{step.id}/hint",
            json={
                "problem_index": 0,
                "attempt_text": "I tried checking if value is None, but Pydantic raises validation error before.",
                "level": 2,
            },
            headers=headers,
        )
        assert res2.status_code == 200
        data2 = res2.json()
        assert data2["hint_level_used"] == 2
        assert "concept nudge" in data2["hint_text"].lower()

        # 3. Unlock Level 3
        res3 = client.post(
            f"/plan-steps/{step.id}/hint",
            json={
                "problem_index": 0,
                "attempt_text": "I looked into Optional[str] but it still triggers errors on empty string.",
                "level": 3,
            },
            headers=headers,
        )
        assert res3.status_code == 200
        assert res3.json()["hint_level_used"] == 3

        # 4. Unlock Level 4
        res4 = client.post(
            f"/plan-steps/{step.id}/hint",
            json={
                "problem_index": 0,
                "attempt_text": "I tried adding a validator decorator but am not sure how to structure it.",
                "level": 4,
            },
            headers=headers,
        )
        assert res4.status_code == 200
        assert res4.json()["hint_level_used"] == 4

        # 5. Attempting Level 5 fails
        res5 = client.post(
            f"/plan-steps/{step.id}/hint",
            json={
                "problem_index": 0,
                "attempt_text": "I tried everything and need further advice on finalizing the schema.",
                "level": 5,
            },
            headers=headers,
        )
        assert res5.status_code in (400, 422)

        # 6. Verify GET /plan-steps/{id}/hints lists all 4 hints
        list_res = client.get(f"/plan-steps/{step.id}/hints", headers=headers)
        assert list_res.status_code == 200
        unlocked = list_res.json()
        assert len(unlocked) == 4
        assert [h["hint_level_used"] for h in unlocked] == [1, 2, 3, 4]


def test_hint_rate_limiting(client, db_session, monkeypatch):
    user, step = create_user_and_step(db_session, "ratelimit_hints@example.com")
    token = create_access_token(str(user.id))
    headers = {"Authorization": f"Bearer {token}"}

    # Set daily limit to 2 hints
    monkeypatch.setattr(settings, "MAX_HINTS_PER_USER_PER_DAY", 2)

    with patch("app.services.hint_service.is_mock_mode_active", return_value=True):
        # 1st hint: OK
        r1 = client.post(
            f"/plan-steps/{step.id}/hint",
            json={
                "problem_index": 0,
                "attempt_text": "I attempted to load the CSV file with pandas read_csv but encountered unicode errors.",
                "level": 1,
            },
            headers=headers,
        )
        assert r1.status_code == 200

        # 2nd hint: OK
        r2 = client.post(
            f"/plan-steps/{step.id}/hint",
            json={
                "problem_index": 0,
                "attempt_text": "I passed encoding='utf-8' but it still threw a parser error on malformed rows.",
                "level": 2,
            },
            headers=headers,
        )
        assert r2.status_code == 200

        # 3rd hint: Hits Rate Limit (429)
        r3 = client.post(
            f"/plan-steps/{step.id}/hint",
            json={
                "problem_index": 0,
                "attempt_text": "I tried on_bad_lines='skip' but wanted to know if there is a cleaner way.",
                "level": 3,
            },
            headers=headers,
        )
        assert r3.status_code == 429
        assert "daily limit" in r3.json()["detail"].lower()


def test_hint_ai_failure_returns_friendly_503(client, db_session):
    user, step = create_user_and_step(db_session, "ai_fail@example.com")
    token = create_access_token(str(user.id))
    headers = {"Authorization": f"Bearer {token}"}

    from app.ai.base import AIServiceError

    with patch("app.services.hint_service.is_mock_mode_active", return_value=False):
        with patch("app.ai.gemini_client.GeminiClient.generate_structured", side_effect=AIServiceError("Gemini 503")):
            response = client.post(
                f"/plan-steps/{step.id}/hint",
                json={
                    "problem_index": 0,
                    "attempt_text": "I set up the route handler with Pydantic validation but receive an unexpected error.",
                    "level": 1,
                },
                headers=headers,
            )
            assert response.status_code == 503
            assert "try again in a minute" in response.json()["detail"].lower()
