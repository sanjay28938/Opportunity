"""Zero-Paid-AI Compliance & UnderstandingPulse Feedback Schema Tests (R-04, R-05).

Verifies that:
1. Main backend .env enforces AI_MOCK_MODE=True, empty GEMINI_API_KEY, and ALLOW_UNSAFE_HOST_EXECUTION=False.
2. No GeminiClient method or SDK call is attempted across plan generation, step hints,
   curriculum intro synthesis, or recruitment ATS resume generation when offline mode is active.
3. All 5 StudentFeedbackRequest.feedback_choice values sent by UnderstandingPulse.tsx are accepted
   and persist cleanly in StudentUnderstandingFeedback.
"""

from pathlib import Path
from unittest.mock import patch
import pytest

from app.config import Settings, settings
from app.models.company import Company, RecruitmentRequest, RecruitmentShortlist, ShortlistCandidate
from app.models.curriculum import CurriculumDay, CurriculumWeek, Concept
from app.models.domain import Domain
from app.models.plan import Plan, PlanStep
from app.models.profile import Profile
from app.models.understanding import ConceptUnderstandingRecord, StudentUnderstandingFeedback
from app.models.user import User
from app.services import auth_service, curriculum_assembly_service, recruitment_service


def _forbid_gemini(*args, **kwargs):
    raise AssertionError("Paid Gemini API must never be called in offline / mock mode")


def test_env_enforces_zero_paid_ai_and_safe_execution():
    """Verify runtime Settings loaded from backend/.env stay offline and fail-closed."""
    env_path = Path(__file__).resolve().parent.parent / ".env"
    env_settings = Settings(_env_file=env_path)
    assert env_settings.AI_MOCK_MODE is True
    assert env_settings.GEMINI_API_KEY == ""
    assert env_settings.ALLOW_UNSAFE_HOST_EXECUTION is False


def test_all_ai_service_paths_execute_offline_without_gemini(client, db_session, monkeypatch):
    """Verify plans, hints, curriculum intro, and ATS resume generation make zero Gemini calls."""
    monkeypatch.setattr(settings, "AI_MOCK_MODE", True)
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "")

    with (
        patch("app.ai.gemini_client.GeminiClient.__init__", side_effect=_forbid_gemini),
        patch("app.ai.gemini_client.GeminiClient.generate_structured", side_effect=_forbid_gemini),
        patch("app.ai.gemini_client.GeminiClient._execute_single_call", side_effect=_forbid_gemini),
        patch("app.ai.gemini_client.GeminiClient._get_sdk_client", side_effect=_forbid_gemini),
    ):
        # 1. Curriculum assembly deterministic intro text
        intro = curriculum_assembly_service.generate_intro_text(
            {"target_role": "Python Developer"},
            starting_level="beginner",
            duration_months=6,
        )
        assert "Python Developer" in intro
        assert "6-month" in intro

        # 2. Plan generation offline via API
        student = User(
            email="offline_student@example.com",
            hashed_password=auth_service.hash_password("SecurePassword123!"),
            full_name="Offline Student",
            role="student",
            college_id=1,
            is_active=True,
            consent_given=True,
        )
        db_session.add(student)
        db_session.flush()

        profile = Profile(
            user_id=student.id,
            college_name="Demo Institute of Technology",
            course="BCA",
            year_of_study=1,
            skills=["Python"],
            interests=["Backend"],
            target_role="Python Developer",
            domain_id=2,
            duration_months=6,
            hours_per_week=15,
            onboarding_completed=True,
        )
        db_session.add(profile)
        db_session.commit()
        db_session.refresh(student)

        headers = {"Authorization": f"Bearer {auth_service.create_access_token(student.id)}"}
        plan_res = client.post("/plans/generate", headers=headers)
        assert plan_res.status_code == 201
        plan_id = plan_res.json()["id"]

        # 3. Progressive step hint offline via API
        step = db_session.query(PlanStep).filter(PlanStep.plan_id == plan_id).first()
        assert step is not None
        hint_res = client.post(
            f"/plan-steps/{step.id}/hint",
            json={
                "problem_index": 0,
                "attempt_text": "I attempted writing a Python loop to process items cleanly.",
                "level": 1,
            },
            headers=headers,
        )
        assert hint_res.status_code == 200
        assert len(hint_res.json()["hint_text"]) > 10

        # 4. Recruitment ATS tailored resume deterministic fallback
        comp = Company(
            name="Offline Tech",
            slug="offline-tech",
            website="https://offlinetech.example.com",
            industry="Software",
            description="Offline enterprise software test company",
        )
        db_session.add(comp)
        db_session.flush()
        hr_user = User(
            email="offline_hr@techcorp.com",
            hashed_password=auth_service.hash_password("SecurePassword123!"),
            full_name="Offline HR",
            role="hr",
            is_active=True,
        )
        db_session.add(hr_user)
        db_session.flush()
        rec_req = RecruitmentRequest(
            company_id=comp.id,
            hr_user_id=hr_user.id,
            title="Junior Python Engineer",
            description="Build reliable backend services with Python and SQL.",
            required_skills=["Python", "SQL"],
            optional_skills=["FastAPI"],
            responsibilities=["Build REST endpoints"],
        )
        db_session.add(rec_req)
        db_session.flush()
        shortlist = RecruitmentShortlist(
            recruitment_request_id=rec_req.id,
            company_id=comp.id,
            submitted_by_hr_id=hr_user.id,
            status="approved",
        )
        db_session.add(shortlist)
        db_session.flush()
        db_session.add(
            ShortlistCandidate(
                shortlist_id=shortlist.id,
                recruitment_request_id=rec_req.id,
                student_id=student.id,
                match_score=90.0,
                status="approved",
            )
        )
        db_session.commit()
        db_session.refresh(rec_req)

        resume = recruitment_service.generate_jd_tailored_resume(db_session, student, rec_req.id)
        assert resume["student_name"] == "Offline Student"
        assert len(resume["professional_summary"]) > 20


def test_all_five_understanding_feedback_choices_accepted(client, db_session):
    """Verify all 5 feedback_choice literals emitted by UnderstandingPulse.tsx succeed (R-05)."""
    student = User(
        email="pulse_student@example.com",
        hashed_password=auth_service.hash_password("SecurePassword123!"),
        full_name="Pulse Tester",
        role="student",
        college_id=1,
        is_active=True,
        consent_given=True,
    )
    db_session.add(student)
    db_session.flush()

    dom = db_session.query(Domain).first() or Domain(id=99, name="Java Developer", description="Java")
    if dom.id == 99:
        db_session.add(dom)
        db_session.flush()
    wk = CurriculumWeek(domain_id=dom.id, week_number=99, title="W99", goal="Test", status="published")
    db_session.add(wk)
    db_session.flush()
    dy = CurriculumDay(
        week_id=wk.id, day_number=1, title="D1", goal="Test",
        estimated_minutes=60, prepare_items=[], recap_questions=[], status="published",
    )
    db_session.add(dy)
    db_session.flush()
    concept = Concept(
        id="pulse_test_concept", day_id=dy.id, order_index=1, title="JVM Test",
        estimated_minutes=10, is_core=True, difficulty="basic", tier="essential",
        content_blocks=[], status="published",
    )
    db_session.add(concept)
    db_session.flush()
    record = ConceptUnderstandingRecord(
        user_id=student.id,
        concept_id=concept.id,
        active_pedagogy_tier="intermediate",
    )
    db_session.add(record)
    db_session.commit()

    headers = {"Authorization": f"Bearer {auth_service.create_access_token(student.id)}"}
    cases = [
        (5, "helped_understand", "beginner", None),
        (4, "helped_understand", "intermediate", None),
        (2, "need_simpler_explanation", "beginner", "beginner"),
        (2, "need_visual_example", "beginner", None),
        (2, "need_practical_example", "intermediate", None),
        (2, "still_confused", "beginner", "beginner"),
    ]
    for rating, choice, preferred_tier, expected_switch in cases:
        res = client.post(
            "/curriculum/understanding/feedback",
            json={
                "concept_id": concept.id,
                "clarity_rating": rating,
                "feedback_choice": choice,
                "preferred_tier": preferred_tier,
            },
            headers=headers,
        )
        assert res.status_code == 200, f"Failed for {choice}: {res.text}"
        body = res.json()
        assert body["status"] == "recorded"
        assert body["suggested_tier_switch"] == expected_switch

    saved = db_session.query(StudentUnderstandingFeedback).filter(
        StudentUnderstandingFeedback.user_id == student.id
    ).all()
    assert len(saved) == len(cases)
