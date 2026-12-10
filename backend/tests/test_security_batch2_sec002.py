"""Isolated Security & Integrity Regression Suite for OpportunityAI Main — Batch 2: SEC-002 (CUI & Mastery Integrity)."""

from datetime import datetime, timezone
from unittest.mock import patch
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.config import settings
from app.database import Base, get_db
import app.models  # noqa: F401
from app.main import app
from app.models.college import College
from app.models.curriculum import (
    Concept,
    CurriculumDay,
    CurriculumWeek,
    DayTask,
    QuickCheckQuestion,
    StudentTaskAttempt,
)
from app.models.domain import Domain
from app.models.project import (
    ProjectCUIEvidenceLedger,
    ProjectMilestoneAttempt,
    ProjectTemplate,
    StudentProject,
)
from app.models.understanding import (
    ConceptUnderstandingRecord,
    SpacedReviewItem,
    UnderstandingAttemptHistory,
)
from app.models.user import User
from app.services.auth_service import create_access_token, hash_password
from app.services.project_service import emit_project_cui_evidence_server_derived
from app.services.understanding_service import (
    compute_composite_understanding_index,
    get_topic_mastery_evidence,
    record_understanding_evidence,
)


def _auth(user: User) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token(subject=str(user.id))}"}


@pytest.fixture()
def sec002_env():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()

    col = College(id=1, name="Alpha Institute", city="Pune", college_code="ALPHA-SEC2", status="active")
    dom = Domain(id=1, name="Python Mastery", description="Python understanding track")
    db.add_all([col, dom])
    db.flush()

    wk = CurriculumWeek(id=1, domain_id=1, week_number=1, title="Week 1", goal="Core concepts", status="published")
    db.add(wk)
    db.flush()
    dy = CurriculumDay(id=1, week_id=1, day_number=1, title="Day 1", goal="Functions", status="published")
    db.add(dy)
    db.flush()

    c1 = Concept(id="sec2_c1", day_id=1, order_index=1, title="Pure Functions", estimated_minutes=20, status="published")
    c2 = Concept(id="sec2_c2", day_id=1, order_index=2, title="Recursion", estimated_minutes=20, status="published")
    db.add_all([c1, c2])
    db.flush()

    t_write = DayTask(
        id=1, day_id=1, task_key="sec2_write", task_type="write_code",
        title="Write Adder", statement="Print 15", requires_concepts=["sec2_c1"],
        verification_criteria="Prints 15", reference_solution="print(15)",
        starter_code="# code here", expected_output="15", order_index=1,
    )
    t_debug = DayTask(
        id=2, day_id=1, task_key="sec2_debug", task_type="debug",
        title="Debug Print", statement="Fix print", requires_concepts=["sec2_c1"],
        verification_criteria="Prints OK", reference_solution="print('OK')",
        starter_code="prin('OK')", expected_output="OK", order_index=2,
    )
    t_predict = DayTask(
        id=3, day_id=1, task_key="sec2_predict", task_type="predict_output",
        title="Predict Value", statement="What prints?", requires_concepts=["sec2_c1"],
        verification_criteria="Exact output", reference_solution="42",
        starter_code="print(42)", expected_output="42", order_index=3,
    )
    t_predict_c2 = DayTask(
        id=4, day_id=1, task_key="sec2_predict_c2", task_type="predict_output",
        title="Predict Recursion", statement="What prints?", requires_concepts=["sec2_c2"],
        verification_criteria="Exact output", reference_solution="6",
        starter_code="print(6)", expected_output="6", order_index=4,
    )
    t_write_c2 = DayTask(
        id=5, day_id=1, task_key="sec2_write_c2", task_type="write_code",
        title="Write Recursion", statement="Print 6", requires_concepts=["sec2_c2"],
        verification_criteria="Prints 6", reference_solution="print(6)",
        starter_code="# code", expected_output="6", order_index=5,
    )
    t_debug_c2 = DayTask(
        id=6, day_id=1, task_key="sec2_debug_c2", task_type="debug",
        title="Debug Recursion", statement="Fix base case", requires_concepts=["sec2_c2"],
        verification_criteria="Prints 6", reference_solution="print(6)",
        starter_code="prin(6)", expected_output="6", order_index=6,
    )
    db.add_all([t_write, t_debug, t_predict, t_predict_c2, t_write_c2, t_debug_c2])

    qc1 = QuickCheckQuestion(
        id=1, concept_id="sec2_c1", question="What is pure?",
        options=["No side effects", "Random"], correct_option_index=0, explanation="No side effects", order_index=1,
    )
    qc2 = QuickCheckQuestion(
        id=2, concept_id="sec2_c1", question="Referential transparency?",
        options=["Mutates globals", "Same input same output"], correct_option_index=1, explanation="Deterministic", order_index=2,
    )
    qc3 = QuickCheckQuestion(
        id=3, concept_id="sec2_c2", question="What terminates recursion?",
        options=["Infinite loop", "Base case"], correct_option_index=1, explanation="Base case", order_index=1,
    )
    db.add_all([qc1, qc2, qc3])

    tpl = ProjectTemplate(
        id=1,
        domain_id=1,
        slug="sec2-proj",
        title="Sec2 Capstone",
        difficulty_level=2,
        tier="intermediate",
        summary="Build CLI",
        problem_statement="Build CLI",
        rubrics={"correctness": 1.0},
        milestones=[{"title": "M1", "task_key": "sec2_m1", "concept_ids": ["sec2_c2"]}],
        version=1,
        test_suite_version="v1.0.0",
        is_active=True,
    )
    db.add(tpl)

    pw = hash_password("StrongPass!123")
    s1 = User(id=1, email="s1@alpha.edu", hashed_password=pw, full_name="Alice Student", role="student", college_id=1, consent_given=True, is_active=True)
    s2 = User(id=2, email="s2@alpha.edu", hashed_password=pw, full_name="Bob Student", role="student", college_id=1, consent_given=True, is_active=True)
    db.add_all([s1, s2])
    db.flush()

    proj_s1 = StudentProject(id=1, user_id=1, template_id=1, status="in_progress")
    proj_s2 = StudentProject(id=2, user_id=2, template_id=1, status="in_progress")
    db.add_all([proj_s1, proj_s2])
    db.flush()

    att_s1 = ProjectMilestoneAttempt(
        id=1, student_project_id=1, milestone_index=0, milestone_version=1,
        test_suite_version="v1.0.0", milestone_type="feature_implementation",
        passed=True, functional_score=0.95, rubric_score=0.90,
    )
    db.add(att_s1)
    db.commit()

    def override_get_db():
        try:
            yield db
        finally:
            pass

    old_override = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = override_get_db
    prev_mock = settings.AI_MOCK_MODE
    settings.AI_MOCK_MODE = True

    with TestClient(app) as client:
        yield {
            "client": client,
            "db": db,
            "s1": s1,
            "s2": s2,
            "t_write": t_write,
            "t_debug": t_debug,
            "t_predict": t_predict,
            "t_predict_c2": t_predict_c2,
            "t_write_c2": t_write_c2,
            "t_debug_c2": t_debug_c2,
            "qc1": qc1,
            "qc2": qc2,
            "qc3": qc3,
            "proj_s1": proj_s1,
            "proj_s2": proj_s2,
            "att_s1": att_s1,
        }

    settings.AI_MOCK_MODE = prev_mock
    if old_override is not None:
        app.dependency_overrides[get_db] = old_override
    else:
        app.dependency_overrides.pop(get_db, None)
    db.close()
    engine.dispose()


def test_sec002_forged_score_passed_and_direct_mastery_rejected(sec002_env):
    """Forged score=1.0, passed=true, and direct API mastery/spaced-review manipulation must all be rejected."""
    c = sec002_env["client"]
    db = sec002_env["db"]
    s1 = sec002_env["s1"]

    # Attempt forged score=1.0 and passed=true across all 4 CUI vectors directly
    for attempt_type in ("transfer", "debug", "prediction", "retention"):
        res = c.post(
            "/curriculum/understanding/evidence",
            headers=_auth(s1),
            json={
                "concept_id": "sec2_c1",
                "attempt_type": attempt_type,
                "score": 1.0,
                "passed": True,
                "submission_payload": {"forged": True},
                "feedback_details": {"evaluation_mode": "objective_server_graded"},
            },
        )
        assert res.status_code == 403

    # Verify zero CUI records, attempt histories, spaced reviews, or mastery evidence were created
    assert db.execute(select(func.count(ConceptUnderstandingRecord.id))).scalar_one() == 0
    assert db.execute(select(func.count(UnderstandingAttemptHistory.id))).scalar_one() == 0
    assert db.execute(select(func.count(SpacedReviewItem.id))).scalar_one() == 0
    assert get_topic_mastery_evidence(db, s1.id, "sec2_c1") is None

    rec = c.get("/curriculum/understanding/record/sec2_c1", headers=_auth(s1))
    assert rec.status_code == 200
    assert rec.json()["mastery_status"] == "NOT_STARTED"
    assert rec.json()["cui"] is None

    # Student also cannot manually trigger or score spaced reviews via /api/adaptive/spaced-reviews/*
    sched = c.post(
        "/api/adaptive/spaced-reviews/schedule",
        headers=_auth(s1),
        json={"user_id": s1.id, "concept_id": "sec2_c1", "recall_score": 1.0},
    )
    assert sched.status_code == 403
    assert db.execute(select(func.count(SpacedReviewItem.id))).scalar_one() == 0

    # Student cannot call legacy adaptive spaced-review submit with recall_score=1.0
    sub_adapt = c.post(
        "/api/adaptive/spaced-reviews/1/submit",
        headers=_auth(s1),
        json={"recall_score": 1.0},
    )
    assert sub_adapt.status_code == 403


def test_sec002_other_student_evidence_and_invalid_or_duplicate_submissions(sec002_env):
    """Cross-student review/project evidence, tampered tokens, raw scores, and duplicate submissions must fail."""
    c = sec002_env["client"]
    db = sec002_env["db"]
    s1, s2 = sec002_env["s1"], sec002_env["s2"]
    proj_s1, proj_s2, att_s1 = sec002_env["proj_s1"], sec002_env["proj_s2"], sec002_env["att_s1"]
    qc1, qc2 = sec002_env["qc1"], sec002_env["qc2"]

    # Seed a due spaced review belonging to s1
    rev_s1 = SpacedReviewItem(
        id=101,
        user_id=s1.id,
        concept_id="sec2_c1",
        due_date=datetime.now(timezone.utc),
        interval_days=3,
        repetition_number=1,
        status="PENDING",
    )
    db.add(rev_s1)
    db.commit()

    # 1. Another student (s2) cannot fetch challenge or submit s1's review even with s1's token
    assert c.get("/curriculum/understanding/review/101/challenge", headers=_auth(s2)).status_code == 403
    ch_s1 = c.get("/curriculum/understanding/review/101/challenge", headers=_auth(s1))
    assert ch_s1.status_code == 200
    token_s1 = ch_s1.json()["challenge_token"]

    res_cross_rev = c.post(
        "/curriculum/understanding/review/101/submit",
        headers=_auth(s2),
        json={
            "challenge_token": token_s1,
            "answers": [
                {"question_id": qc1.id, "selected_option_index": 0},
                {"question_id": qc2.id, "selected_option_index": 1},
            ],
        },
    )
    assert res_cross_rev.status_code == 403

    # 2. Another student cannot submit s1's project milestone or use s1's attempt_id
    assert c.post(f"/projects/{proj_s1.id}/milestones/0/submit?attempt_id={att_s1.id}", headers=_auth(s2)).status_code == 403
    assert c.post(f"/projects/{proj_s2.id}/milestones/0/submit?attempt_id={att_s1.id}", headers=_auth(s1)).status_code == 404

    # 3. Invalid submissions: raw score without challenge_token, tampered token, missing/duplicate question IDs
    assert c.post(
        "/curriculum/understanding/review/101/submit",
        headers=_auth(s1),
        json={"score": 1.0},
    ).status_code == 400
    assert c.post(
        "/curriculum/understanding/review/101/submit",
        headers=_auth(s1),
        json={"challenge_token": "tampered.sig", "answers": [{"question_id": qc1.id, "selected_option_index": 0}]},
    ).status_code == 400
    assert c.post(
        "/curriculum/understanding/review/101/submit",
        headers=_auth(s1),
        json={
            "challenge_token": token_s1,
            "answers": [
                {"question_id": qc1.id, "selected_option_index": 0},
                {"question_id": qc1.id, "selected_option_index": 0},
            ],
        },
    ).status_code == 400
    assert c.post(
        "/curriculum/understanding/evidence",
        headers=_auth(s1),
        json={"concept_id": "sec2_c1", "attempt_type": "transfer", "score": 1.5, "passed": True},
    ).status_code == 422

    # Retention evidence cannot be inserted directly via service without objective_server_graded mode
    with pytest.raises(ValueError):
        record_understanding_evidence(
            db=db,
            user_id=s1.id,
            concept_id="sec2_c1",
            attempt_type="retention",
            score=1.0,
            passed=True,
            feedback_details={"evaluation_mode": "legacy_progression_only"},
        )

    # 4. Complete review legitimately once, then reject duplicate submission (400)
    ok_rev = c.post(
        "/curriculum/understanding/review/101/submit",
        headers=_auth(s1),
        json={
            "challenge_token": token_s1,
            "answers": [
                {"question_id": qc1.id, "selected_option_index": 0},
                {"question_id": qc2.id, "selected_option_index": 1},
            ],
        },
    )
    assert ok_rev.status_code == 200
    dup_rev = c.post(
        "/curriculum/understanding/review/101/submit",
        headers=_auth(s1),
        json={
            "challenge_token": token_s1,
            "answers": [
                {"question_id": qc1.id, "selected_option_index": 0},
                {"question_id": qc2.id, "selected_option_index": 1},
            ],
        },
    )
    assert dup_rev.status_code == 400

    # 5. Project CUI ledger prevents duplicate emission on same milestone attempt
    db.commit()
    first_emit = emit_project_cui_evidence_server_derived(db, att_s1.id, s1.id)
    second_emit = emit_project_cui_evidence_server_derived(db, att_s1.id, s1.id)
    assert first_emit is True
    assert second_emit is False
    assert db.execute(select(func.count(ProjectCUIEvidenceLedger.id))).scalar_one() == 1


def test_sec002_genuine_server_graded_mastery_cui_calculation_and_incomplete_gates(sec002_env):
    """Genuine server assessments compute exact weighted CUI, block incomplete mastery, and trigger spaced revision only on competence."""
    c = sec002_env["client"]
    db = sec002_env["db"]
    s1 = sec002_env["s1"]
    t_write, t_debug, t_predict = sec002_env["t_write"], sec002_env["t_debug"], sec002_env["t_predict"]
    qc1, qc2 = sec002_env["qc1"], sec002_env["qc2"]

    with patch("app.services.auto_grader_service.run_sandboxed_code") as mock_run:
        # Step 1: Pass transfer task ONLY -> incomplete evidence -> NOT_STARTED, CUI=None, NO SpacedReviewItem
        mock_run.return_value = {"status": "passed", "stdout": "15\n", "stderr": "", "exit_code": 0, "execution_time_ms": 4.0}
        res_t = c.post(
            f"/curriculum/tasks/{t_write.id}/grade",
            headers=_auth(s1),
            json={"code": "print(10 + 5)", "language": "python"},
        )
        assert res_t.status_code == 200
        assert res_t.json()["passed"] is True

        rec_partial = db.execute(
            select(ConceptUnderstandingRecord).where(
                ConceptUnderstandingRecord.user_id == s1.id,
                ConceptUnderstandingRecord.concept_id == "sec2_c1",
            )
        ).scalar_one()
        assert rec_partial.transfer_score == 1.0
        assert rec_partial.debug_score is None
        assert rec_partial.cui is None
        assert rec_partial.mastery_status == "NOT_STARTED"
        assert db.execute(select(func.count(SpacedReviewItem.id))).scalar_one() == 0

        # Step 2: Unlock 2 hints on debug task (10% damping -> 0.90) and pass debug task -> PROVISIONAL_COMPETENT + SpacedReviewItem triggered
        db.add(StudentTaskAttempt(user_id=s1.id, task_id=t_debug.id, attempt_text="print('OK')", unlocked_hint_level=2))
        db.commit()

        mock_run.return_value = {"status": "passed", "stdout": "OK\n", "stderr": "", "exit_code": 0, "execution_time_ms": 4.0}
        res_d = c.post(
            f"/curriculum/tasks/{t_debug.id}/grade",
            headers=_auth(s1),
            json={"code": "print('OK')", "language": "python"},
        )
        assert res_d.status_code == 200
        assert res_d.json()["passed"] is True

    rec_prov = db.execute(
        select(ConceptUnderstandingRecord).where(
            ConceptUnderstandingRecord.user_id == s1.id,
            ConceptUnderstandingRecord.concept_id == "sec2_c1",
        )
    ).scalar_one()
    assert rec_prov.transfer_score == 1.0
    assert rec_prov.debug_score == 0.90
    assert rec_prov.retention_score is None
    assert rec_prov.mastery_status == "PROVISIONAL_COMPETENT"
    # Provisional CUI = (0.35*1.0 + 0.25*0.90) / (0.35 + 0.25) = 0.575 / 0.60 = 0.9583
    assert rec_prov.cui == 0.9583
    assert get_topic_mastery_evidence(db, s1.id, "sec2_c1") is None

    # Legitimate competence now triggered exactly 1 SpacedReviewItem
    reviews = db.execute(
        select(SpacedReviewItem).where(
            SpacedReviewItem.user_id == s1.id,
            SpacedReviewItem.concept_id == "sec2_c1",
        )
    ).scalars().all()
    assert len(reviews) == 1
    rev = reviews[0]
    assert rev.repetition_number == 1
    assert rev.interval_days == 3

    # Step 3: Pass prediction task server-side (without retention, still PROVISIONAL_COMPETENT)
    res_p = c.post(
        f"/curriculum/tasks/{t_predict.id}/grade",
        headers=_auth(s1),
        json={"code": "42", "language": "python"},
    )
    assert res_p.status_code == 200
    assert res_p.json()["passed"] is True
    db.refresh(rec_prov)
    assert rec_prov.prediction_score == 1.0
    assert rec_prov.mastery_status == "PROVISIONAL_COMPETENT"
    assert get_topic_mastery_evidence(db, s1.id, "sec2_c1") is None

    # Step 4: Complete spaced review via signed challenge -> VERIFIED_MASTERED with exact CUI
    ch = c.get(f"/curriculum/understanding/review/{rev.id}/challenge", headers=_auth(s1)).json()
    res_r = c.post(
        f"/curriculum/understanding/review/{rev.id}/submit",
        headers=_auth(s1),
        json={
            "challenge_token": ch["challenge_token"],
            "answers": [
                {"question_id": qc1.id, "selected_option_index": 0},
                {"question_id": qc2.id, "selected_option_index": 1},
            ],
        },
    )
    assert res_r.status_code == 200
    assert res_r.json()["passed"] is True

    db.refresh(rec_prov)
    # Full weighted CUI: 0.35*1.0 + 0.25*0.90 + 0.20*1.0 + 0.20*1.0 = 0.975
    assert rec_prov.retention_score == 1.0
    assert rec_prov.cui == 0.975
    assert rec_prov.mastery_status == "VERIFIED_MASTERED"
    evidence = get_topic_mastery_evidence(db, s1.id, "sec2_c1")
    assert evidence is not None
    assert evidence.is_mastered is True
    assert evidence.diagnostic_score == 97.5

    # Exact formula check directly via compute_composite_understanding_index (0.35 / 0.25 / 0.20 / 0.20)
    exact_cui, exact_status = compute_composite_understanding_index(0.80, 0.80, 0.75, 0.80)
    assert exact_cui == round(0.35 * 0.80 + 0.25 * 0.80 + 0.20 * 0.75 + 0.20 * 0.80, 4)
    assert exact_cui == 0.79
    assert exact_status == "PROVISIONAL_COMPETENT"


def test_sec002_unsuccessful_assessment_and_no_spaced_revision_on_failure(sec002_env):
    """Genuine unsuccessful server assessments downgrade to STRUGGLING and never trigger spaced revision prematurely."""
    c = sec002_env["client"]
    db = sec002_env["db"]
    s2 = sec002_env["s2"]
    t_write_c2, t_debug_c2, t_predict_c2 = sec002_env["t_write_c2"], sec002_env["t_debug_c2"], sec002_env["t_predict_c2"]
    qc3 = sec002_env["qc3"]

    # 1. Wrong prediction only -> prediction_score=0.0, incomplete (no transfer/debug), zero SpacedReviewItems
    bad_pred = c.post(
        f"/curriculum/tasks/{t_predict_c2.id}/grade",
        headers=_auth(s2),
        json={"code": "999", "language": "python"},
    )
    assert bad_pred.status_code == 200
    assert bad_pred.json()["passed"] is False

    rec = db.execute(
        select(ConceptUnderstandingRecord).where(
            ConceptUnderstandingRecord.user_id == s2.id,
            ConceptUnderstandingRecord.concept_id == "sec2_c2",
        )
    ).scalar_one()
    assert rec.prediction_score == 0.0
    assert rec.cui is None
    assert rec.mastery_status == "NOT_STARTED"
    assert db.execute(select(func.count(SpacedReviewItem.id)).where(SpacedReviewItem.user_id == s2.id)).scalar_one() == 0

    # 2. Complete transfer and debug, wait — since prediction_score=0.0 (< 0.60), status is STRUGGLING and NO spaced review is triggered!
    with patch("app.services.auto_grader_service.run_sandboxed_code") as mock_run:
        mock_run.return_value = {"status": "passed", "stdout": "6\n", "stderr": "", "exit_code": 0, "execution_time_ms": 4.0}
        assert c.post(f"/curriculum/tasks/{t_write_c2.id}/grade", headers=_auth(s2), json={"code": "print(6)", "language": "python"}).status_code == 200
        assert c.post(f"/curriculum/tasks/{t_debug_c2.id}/grade", headers=_auth(s2), json={"code": "print(6)", "language": "python"}).status_code == 200

    db.refresh(rec)
    assert rec.mastery_status == "STRUGGLING"
    assert rec.cui == round((0.35 * 1.0 + 0.25 * 1.0 + 0.20 * 0.0) / 0.80, 4)
    assert db.execute(select(func.count(SpacedReviewItem.id)).where(SpacedReviewItem.user_id == s2.id)).scalar_one() == 0

    # 3. Fix prediction -> reaches PROVISIONAL_COMPETENT and triggers spaced review, then fail recall -> STRUGGLING + 1-day reset
    assert c.post(f"/curriculum/tasks/{t_predict_c2.id}/grade", headers=_auth(s2), json={"code": "6", "language": "python"}).status_code == 200
    rev = db.execute(select(SpacedReviewItem).where(SpacedReviewItem.user_id == s2.id, SpacedReviewItem.concept_id == "sec2_c2")).scalar_one()
    ch = c.get(f"/curriculum/understanding/review/{rev.id}/challenge", headers=_auth(s2)).json()
    fail_rev = c.post(
        f"/curriculum/understanding/review/{rev.id}/submit",
        headers=_auth(s2),
        json={
            "challenge_token": ch["challenge_token"],
            "answers": [{"question_id": qc3.id, "selected_option_index": 0}],
        },
    )
    assert fail_rev.status_code == 200
    assert fail_rev.json()["passed"] is False
    assert fail_rev.json()["score"] == 0.0
    assert fail_rev.json()["next_interval_days"] == 1

    db.refresh(rec)
    assert rec.retention_score == 0.0
    assert rec.mastery_status == "STRUGGLING"
    assert get_topic_mastery_evidence(db, s2.id, "sec2_c2") is None
