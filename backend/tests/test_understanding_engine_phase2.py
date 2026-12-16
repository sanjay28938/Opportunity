"""Unit and Integration Test Suite for Phase 2: Understanding Engine & Adaptive Teaching."""

import pytest
from app.services.understanding_service import (
    compute_composite_understanding_index,
    record_understanding_evidence,
    get_topic_mastery_evidence,
)
from app.services.misconception_service import (
    detect_misconceptions,
    detect_python_misconceptions,
    detect_javascript_misconceptions,
    detect_sql_misconceptions,
)


# ============================================================================
# 1. COMPOSITE UNDERSTANDING INDEX (CUI) & EVIDENCE SAFEGUARDS
# ============================================================================

def test_cui_missing_all_evidence_returns_not_started():
    """Verify missing evidence returns (None, 'NOT_STARTED') without coercing to zero."""
    cui, status = compute_composite_understanding_index(None, None, None, None)
    assert cui is None
    assert status == "NOT_STARTED"


def test_cui_requires_both_transfer_and_debugging():
    """Verify that omitting either transfer or debug prevents premature CUI calculation."""
    # Transfer only
    cui, status = compute_composite_understanding_index(0.9, None, None, None)
    assert cui is None
    assert status == "NOT_STARTED"

    # Debug only
    cui, status = compute_composite_understanding_index(None, 0.9, None, None)
    assert cui is None
    assert status == "NOT_STARTED"


def test_cui_low_score_triggers_struggling_status():
    """Verify that any score < 0.60 or CUI < 0.70 triggers STRUGGLING status."""
    # Low transfer score
    cui, status = compute_composite_understanding_index(0.50, 0.85, None, None)
    assert cui is not None
    assert status == "STRUGGLING"

    # Low debug score
    cui, status = compute_composite_understanding_index(0.85, 0.55, 0.80, None)
    assert cui is not None
    assert status == "STRUGGLING"


def test_cui_provisional_competent_without_retention():
    """Verify that high scores without retention produce PROVISIONAL_COMPETENT, NOT verified mastery."""
    cui, status = compute_composite_understanding_index(
        transfer_score=0.90,
        debug_score=0.85,
        prediction_score=0.85,
        retention_score=None,  # Spaced retention not yet elapsed
    )
    assert cui is not None
    assert cui >= 0.85
    # Strict safeguard: Retention is mandatory for VERIFIED_MASTERED
    assert status == "PROVISIONAL_COMPETENT"


def test_cui_verified_mastery_achieved_with_all_four_vectors():
    """Verify verified mastery requires all 4 vectors, retention >= 0.80, and CUI >= 0.85."""
    cui, status = compute_composite_understanding_index(
        transfer_score=0.90,
        debug_score=0.85,
        prediction_score=0.80,
        retention_score=0.85,
    )
    # 0.35*0.90 + 0.25*0.85 + 0.20*0.80 + 0.20*0.85 = 0.315 + 0.2125 + 0.16 + 0.17 = 0.8575
    assert cui == 0.8575
    assert status == "VERIFIED_MASTERED"


def test_cui_high_scores_but_low_retention_fails_mastery():
    """Verify high initial scores with poor retention (decay) falls back to STRUGGLING."""
    cui, status = compute_composite_understanding_index(
        transfer_score=0.95,
        debug_score=0.95,
        prediction_score=0.90,
        retention_score=0.50,  # Forgot during retention check
    )
    assert status == "STRUGGLING"


# ============================================================================
# 2. MISCONCEPTION DETECTION & FALSE-POSITIVE PREVENTION
# ============================================================================

def test_detect_python_mutable_default_argument():
    """Verify detection of list, dict, or set as default parameter in Python."""
    code_with_trap = """
def collect_tags(item, tag_list=[]):
    tag_list.append(item)
    return tag_list
"""
    detections = detect_python_misconceptions(code_with_trap)
    assert len(detections) == 1
    assert detections[0].misconception_code == "PY_MUTABLE_DEFAULT_ARG"
    assert detections[0].certainty == "definitive"
    assert "evaluated ONCE" in detections[0].correct_mental_model


def test_python_clean_code_has_zero_false_positives():
    """Verify clean Python code produces 0 misconception detections."""
    clean_code = """
def collect_tags(item, tag_list=None):
    if tag_list is None:
        tag_list = []
    tag_list.append(item)
    return tag_list
"""
    detections = detect_python_misconceptions(clean_code)
    assert len(detections) == 0


def test_detect_python_identity_with_literal():
    """Verify 'is' with literal primitive triggers identity vs equality detection."""
    code = "if user_role is 'admin': grant_access()"
    detections = detect_python_misconceptions(code)
    assert len(detections) == 1
    assert detections[0].misconception_code == "PY_IS_IDENTITY_PRIMITIVE"


def test_detect_javascript_closure_var_loop():
    """Verify detection of 'var' loop capturing shared index in async callback."""
    code = """
for (var i = 0; i < 3; i++) {
    setTimeout(function() {
        console.log(i);
    }, 100);
}
"""
    detections = detect_javascript_misconceptions(code)
    assert len(detections) == 1
    assert detections[0].misconception_code == "JS_CLOSURE_VAR_ASYNC_LOOP"
    assert detections[0].certainty == "definitive"


def test_javascript_clean_let_loop_no_false_positive():
    """Verify block-scoped 'let' in async loop produces 0 detections."""
    code = """
for (let i = 0; i < 3; i++) {
    setTimeout(() => {
        console.log(i);
    }, 100);
}
"""
    detections = detect_javascript_misconceptions(code)
    assert len(detections) == 0


def test_detect_sql_null_equality_comparison():
    """Verify '= NULL' in SQL triggers NULL comparison misconception."""
    sql = "SELECT id, name FROM users WHERE manager_id = NULL;"
    detections = detect_sql_misconceptions(sql)
    assert len(detections) == 1
    assert detections[0].misconception_code == "SQL_NULL_EQUALITY_COMPARISON"
    assert "IS NULL" in detections[0].correct_mental_model


def test_sql_clean_is_null_no_false_positive():
    """Verify 'IS NULL' produces 0 detections."""
    sql = "SELECT id, name FROM users WHERE manager_id IS NULL;"
    detections = detect_sql_misconceptions(sql)
    assert len(detections) == 0


def get_auth_headers(client, email: str = "understanding_student@example.com") -> dict[str, str]:
    from tests.conftest import TestingSessionLocal
    from app.models.user import User

    signup_data = {
        "email": email,
        "password": "SecurePassword123!",
        "full_name": "Understanding Student",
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


# ============================================================================
# 3. DATABASE EVIDENCE & PHASE 1 ALLOCATION ENGINE BRIDGE
# ============================================================================

def test_evidence_persistence_and_attempt_history(client, db_session):
    """Verify SEC-002 blocks client-submitted scores and full lifecycle works via server graders."""
    from datetime import datetime, timezone
    from unittest.mock import patch
    from app.models.curriculum import (
        CurriculumWeek,
        CurriculumDay,
        Concept,
        DayTask,
        QuickCheckQuestion,
    )
    from app.models.domain import Domain
    from app.models.understanding import SpacedReviewItem
    from app.models.user import User

    auth_headers = get_auth_headers(client, "evidence_user@example.com")
    user = db_session.query(User).filter(User.email == "evidence_user@example.com").first()

    # Setup domain, week, day, and concept using active student-accessible Domain id=2
    week = CurriculumWeek(domain_id=2, week_number=1, title="Week 1", goal="Goal", status="published")
    db_session.add(week)
    db_session.flush()

    day = CurriculumDay(week_id=week.id, day_number=1, title="Day 1", goal="Goal", status="published")
    db_session.add(day)
    db_session.flush()

    concept = Concept(
        id="p2_test_closure_concept",
        day_id=day.id,
        title="JavaScript Lexical Closures",
        tier="essential",
        status="published",
    )
    db_session.add(concept)
    db_session.flush()

    task_write = DayTask(
        day_id=day.id,
        task_key="p2_write",
        task_type="write_code",
        title="Write Closure",
        statement="Print 42",
        requires_concepts=[concept.id],
        verification_criteria="Prints 42",
        reference_solution="print(42)",
        starter_code="# starter",
        expected_output="42",
        order_index=1,
    )
    task_debug = DayTask(
        day_id=day.id,
        task_key="p2_debug",
        task_type="debug",
        title="Debug Closure",
        statement="Fix print",
        requires_concepts=[concept.id],
        verification_criteria="Prints ok",
        reference_solution="print('ok')",
        starter_code="prin('ok')",
        expected_output="ok",
        order_index=2,
    )
    task_predict = DayTask(
        day_id=day.id,
        task_key="p2_predict",
        task_type="predict_output",
        title="Predict Output",
        statement="What prints?",
        requires_concepts=[concept.id],
        verification_criteria="Prints 99",
        reference_solution="99",
        starter_code="print(99)",
        expected_output="99",
        order_index=3,
    )
    qc1 = QuickCheckQuestion(
        concept_id=concept.id,
        question="Q1",
        options=["A", "B"],
        correct_option_index=1,
        explanation="B",
        order_index=1,
    )
    db_session.add_all([task_write, task_debug, task_predict, qc1])
    db_session.commit()

    # 1. Initial State: record endpoint returns NOT_STARTED
    res = client.get(f"/curriculum/understanding/record/{concept.id}", headers=auth_headers)
    assert res.status_code == 200
    assert res.json()["mastery_status"] == "NOT_STARTED"

    # 2. Direct client-submitted score/passed via /evidence is rejected (403)
    forged = client.post(
        "/curriculum/understanding/evidence",
        headers=auth_headers,
        json={"concept_id": concept.id, "attempt_type": "transfer", "score": 1.0, "passed": True},
    )
    assert forged.status_code == 403

    # 3. Genuine server-graded transfer and debug tasks reach PROVISIONAL_COMPETENT
    with patch("app.services.auto_grader_service.run_sandboxed_code") as mock_run:
        mock_run.return_value = {"status": "passed", "stdout": "42\n", "stderr": "", "exit_code": 0, "execution_time_ms": 5.0}
        res_t = client.post(
            f"/curriculum/tasks/{task_write.id}/grade",
            headers=auth_headers,
            json={"code": "print(40 + 2)", "language": "python"},
        )
        assert res_t.status_code == 200
        assert res_t.json()["passed"] is True

        mock_run.return_value = {"status": "passed", "stdout": "ok\n", "stderr": "", "exit_code": 0, "execution_time_ms": 5.0}
        res_d = client.post(
            f"/curriculum/tasks/{task_debug.id}/grade",
            headers=auth_headers,
            json={"code": "print('ok')", "language": "python"},
        )
        assert res_d.status_code == 200
        assert res_d.json()["passed"] is True

    rec_res = client.get(f"/curriculum/understanding/record/{concept.id}", headers=auth_headers)
    assert rec_res.status_code == 200
    assert rec_res.json()["mastery_status"] == "PROVISIONAL_COMPETENT"

    # Phase 1 bridge returns None because retention is not yet verified
    evidence = get_topic_mastery_evidence(db_session, user.id, concept.id)
    assert evidence is None

    # 4. Server-graded prediction task + signed spaced review challenge reach VERIFIED_MASTERED
    res_p = client.post(
        f"/curriculum/tasks/{task_predict.id}/grade",
        headers=auth_headers,
        json={"code": "99", "language": "python"},
    )
    assert res_p.status_code == 200
    assert res_p.json()["passed"] is True

    rev = db_session.query(SpacedReviewItem).filter_by(user_id=user.id, concept_id=concept.id).first()
    assert rev is not None
    ch = client.get(f"/curriculum/understanding/review/{rev.id}/challenge", headers=auth_headers).json()
    res_r = client.post(
        f"/curriculum/understanding/review/{rev.id}/submit",
        headers=auth_headers,
        json={
            "challenge_token": ch["challenge_token"],
            "answers": [{"question_id": qc1.id, "selected_option_index": 1}],
        },
    )
    assert res_r.status_code == 200
    assert res_r.json()["passed"] is True

    final_rec = client.get(f"/curriculum/understanding/record/{concept.id}", headers=auth_headers)
    assert final_rec.status_code == 200
    assert final_rec.json()["mastery_status"] == "VERIFIED_MASTERED"

    # Phase 1 bridge now emits valid TopicMasteryEvidence!
    evidence = get_topic_mastery_evidence(db_session, user.id, concept.id)
    assert evidence is not None
    assert evidence.is_mastered is True
    assert evidence.diagnostic_score >= 85.0
    assert evidence.topic_code == concept.id


def test_student_feedback_pulse_api(client, db_session):
    """Verify micro-pulse student feedback records and recommends tier switch."""
    from app.models.curriculum import CurriculumWeek, CurriculumDay, Concept

    auth_headers = get_auth_headers(client, "feedback_student@example.com")

    week = CurriculumWeek(domain_id=2, week_number=1, title="W", goal="G", status="published")
    db_session.add(week)
    db_session.flush()
    day = CurriculumDay(week_id=week.id, day_number=1, title="D", goal="G", status="published")
    db_session.add(day)
    db_session.flush()
    c = Concept(id="feedback_concept", day_id=day.id, title="Feedback Test", tier="essential", status="published")
    db_session.add(c)
    db_session.commit()

    res = client.post(
        "/curriculum/understanding/feedback",
        headers=auth_headers,
        json={
            "concept_id": c.id,
            "clarity_rating": 2,
            "feedback_choice": "need_simpler_explanation",
            "preferred_tier": "beginner",
            "open_comment": "The bank vault analogy was easier to follow than the closure bytecode.",
        },
    )
    assert res.status_code == 200
    assert res.json()["status"] == "recorded"
    assert res.json()["suggested_tier_switch"] == "beginner"


def test_pedagogy_registry_four_tiers(client, db_session):
    """Verify retrieval of Beginner, Intermediate, Advanced, and Master tiers for a concept."""
    auth_headers = get_auth_headers(client, "pedagogy_student@example.com")

    # 1. Beginner Tier (Analogy & Plain Language)
    res_beg = client.get("/curriculum/understanding/pedagogy/js_closures?tier=beginner", headers=auth_headers)
    assert res_beg.status_code == 200
    data_beg = res_beg.json()
    assert data_beg["tier"] == "beginner"
    assert "Backpack" in data_beg["title"]
    assert "secretItem" in data_beg["code_example"]

    # 2. Master Tier (V8 Ignition Bytecode & Engine Internals)
    res_mas = client.get("/curriculum/understanding/pedagogy/js_closures?tier=master", headers=auth_headers)
    assert res_mas.status_code == 200
    data_mas = res_mas.json()
    assert data_mas["tier"] == "master"
    assert "V8 Ignition" in data_mas["title"]
    assert "CreateFunctionContext" in str(data_mas["internals_deep_dive"])


def test_canonical_and_alias_routes(client, db_session):
    """Verify canonical routes and their backward-compatible aliases return identical results."""
    from app.models.curriculum import CurriculumWeek, CurriculumDay, Concept

    auth_headers = get_auth_headers(client, "alias_student@example.com")

    week = CurriculumWeek(domain_id=2, week_number=1, title="W", goal="G", status="published")
    db_session.add(week)
    db_session.flush()
    day = CurriculumDay(week_id=week.id, day_number=1, title="D", goal="G", status="published")
    db_session.add(day)
    db_session.flush()
    c = Concept(id="alias_concept", day_id=day.id, title="Alias Test", tier="essential", status="published")
    db_session.add(c)
    db_session.commit()

    # 1. /record/{concept_id} and /records/{concept_id}
    res_singular = client.get(f"/curriculum/understanding/record/{c.id}", headers=auth_headers)
    res_plural = client.get(f"/curriculum/understanding/records/{c.id}", headers=auth_headers)
    assert res_singular.status_code == 200
    assert res_plural.status_code == 200
    assert res_singular.json()["concept_id"] == c.id
    assert res_plural.json()["concept_id"] == c.id

    # 2. /review/due and /reviews/due
    res_review_sing = client.get("/curriculum/understanding/review/due", headers=auth_headers)
    res_review_plur = client.get("/curriculum/understanding/reviews/due", headers=auth_headers)
    assert res_review_sing.status_code == 200
    assert res_review_plur.status_code == 200
    assert isinstance(res_review_sing.json(), list)
    assert isinstance(res_review_plur.json(), list)


def test_spaced_review_lifecycle_progression(client, db_session):
    """Verify spaced review objective submission and progressive intervals: 3d -> 7d -> 14d -> 30d."""
    from datetime import datetime, timezone, timedelta
    from app.models.curriculum import CurriculumWeek, CurriculumDay, Concept, QuickCheckQuestion
    from app.models.domain import Domain
    from app.models.understanding import SpacedReviewItem

    auth_headers = get_auth_headers(client, "progression_student@example.com")

    from app.models.user import User
    user = db_session.execute(User.__table__.select().where(User.email == "progression_student@example.com")).first()

    dom = Domain(name="Progression Domain", description="Progression Track")
    db_session.add(dom)
    db_session.flush()
    week = CurriculumWeek(domain_id=dom.id, week_number=1, title="W", goal="G", status="published")
    db_session.add(week)
    db_session.flush()
    day = CurriculumDay(week_id=week.id, day_number=1, title="D", goal="G", status="published")
    db_session.add(day)
    db_session.flush()
    c = Concept(id="spaced_concept_1", day_id=day.id, title="Spaced Test 1", tier="essential", status="published")
    db_session.add(c)
    db_session.flush()

    q1 = QuickCheckQuestion(
        concept_id=c.id, question="Q1", options=["A", "B"], correct_option_index=1, explanation="B", order_index=1
    )
    db_session.add(q1)
    db_session.flush()

    # Initial Repetition 1 item (3 days interval, due now)
    now = datetime.now(timezone.utc)
    rev1 = SpacedReviewItem(
        user_id=user.id,
        concept_id=c.id,
        due_date=now - timedelta(hours=1),
        interval_days=3,
        repetition_number=1,
        status="PENDING",
    )
    db_session.add(rev1)
    db_session.commit()

    # Submit Repetition 1 with objective passing recall -> Next interval 7 days
    ch1 = client.get(f"/curriculum/understanding/review/{rev1.id}/challenge", headers=auth_headers).json()
    res1 = client.post(
        f"/curriculum/understanding/review/{rev1.id}/submit",
        headers=auth_headers,
        json={
            "challenge_token": ch1["challenge_token"],
            "answers": [{"question_id": q1.id, "selected_option_index": 1}],
            "feedback_notes": "Good recall on closures",
        },
    )
    assert res1.status_code == 200
    data1 = res1.json()
    assert data1["passed"] is True
    assert data1["status"] == "COMPLETED"
    assert data1["next_interval_days"] == 7
    assert data1["next_review_id"] is not None

    # Submit Repetition 2 with objective passing recall -> Next interval 14 days
    ch2 = client.get(f"/curriculum/understanding/review/{data1['next_review_id']}/challenge", headers=auth_headers).json()
    res2 = client.post(
        f"/curriculum/understanding/reviews/{data1['next_review_id']}/submit",
        headers=auth_headers,
        json={
            "challenge_token": ch2["challenge_token"],
            "answers": [{"question_id": q1.id, "selected_option_index": 1}],
        },
    )
    assert res2.status_code == 200
    data2 = res2.json()
    assert data2["passed"] is True
    assert data2["next_interval_days"] == 14

    # Submit Repetition 3 with objective passing recall -> Next interval 30 days
    ch3 = client.get(f"/curriculum/understanding/review/{data2['next_review_id']}/challenge", headers=auth_headers).json()
    res3 = client.post(
        f"/curriculum/understanding/review/{data2['next_review_id']}/submit",
        headers=auth_headers,
        json={
            "challenge_token": ch3["challenge_token"],
            "answers": [{"question_id": q1.id, "selected_option_index": 1}],
        },
    )
    assert res3.status_code == 200
    data3 = res3.json()
    assert data3["passed"] is True
    assert data3["next_interval_days"] == 30


def test_spaced_review_failure_resets_interval_to_1_day(client, db_session):
    """Verify failed objective recall (score < 0.70) resets interval to 1 day while preserving history."""
    from datetime import datetime, timezone
    from app.models.curriculum import CurriculumWeek, CurriculumDay, Concept, QuickCheckQuestion
    from app.models.domain import Domain
    from app.models.understanding import SpacedReviewItem, UnderstandingAttemptHistory
    from app.models.user import User

    auth_headers = get_auth_headers(client, "failure_student@example.com")
    user = db_session.execute(User.__table__.select().where(User.email == "failure_student@example.com")).first()

    dom = Domain(name="Fail Domain", description="Fail Track")
    db_session.add(dom)
    db_session.flush()
    week = CurriculumWeek(domain_id=dom.id, week_number=1, title="W", goal="G", status="published")
    db_session.add(week)
    db_session.flush()
    day = CurriculumDay(week_id=week.id, day_number=1, title="D", goal="G", status="published")
    db_session.add(day)
    db_session.flush()
    c = Concept(id="fail_concept_1", day_id=day.id, title="Fail Test 1", tier="essential", status="published")
    db_session.add(c)
    db_session.flush()

    q1 = QuickCheckQuestion(
        concept_id=c.id, question="Q1", options=["Wrong", "Right"], correct_option_index=1, explanation="Right", order_index=1
    )
    db_session.add(q1)
    db_session.flush()

    rev = SpacedReviewItem(
        user_id=user.id,
        concept_id=c.id,
        due_date=datetime.now(timezone.utc),
        interval_days=7,
        repetition_number=2,
        status="PENDING",
    )
    db_session.add(rev)
    db_session.commit()

    # Submit wrong objective answer (score 0.0 < 0.70)
    ch = client.get(f"/curriculum/understanding/review/{rev.id}/challenge", headers=auth_headers).json()
    res = client.post(
        f"/curriculum/understanding/review/{rev.id}/submit",
        headers=auth_headers,
        json={
            "challenge_token": ch["challenge_token"],
            "answers": [{"question_id": q1.id, "selected_option_index": 0}],
            "feedback_notes": "Forgot the closure context mechanics",
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["passed"] is False
    assert data["next_interval_days"] == 1

    # Check attempt history is preserved
    attempts = db_session.query(UnderstandingAttemptHistory).filter_by(
        user_id=user.id, concept_id=c.id, attempt_type="retention"
    ).all()
    assert len(attempts) >= 1
    assert attempts[-1].passed is False
    assert attempts[-1].score == 0.0


def test_spaced_review_ownership_and_duplicate_prevention(client, db_session):
    """Verify unauthorized submission, raw client-score rejection, and duplicate submissions."""
    from datetime import datetime, timezone
    from app.models.curriculum import CurriculumWeek, CurriculumDay, Concept, QuickCheckQuestion
    from app.models.domain import Domain
    from app.models.understanding import SpacedReviewItem
    from app.models.user import User

    auth_student_a = get_auth_headers(client, "student_a@example.com")
    auth_student_b = get_auth_headers(client, "student_b@example.com")

    user_a = db_session.execute(User.__table__.select().where(User.email == "student_a@example.com")).first()

    dom = Domain(name="Security Domain", description="Security Track")
    db_session.add(dom)
    db_session.flush()
    week = CurriculumWeek(domain_id=dom.id, week_number=1, title="W", goal="G", status="published")
    db_session.add(week)
    db_session.flush()
    day = CurriculumDay(week_id=week.id, day_number=1, title="D", goal="G", status="published")
    db_session.add(day)
    db_session.flush()
    c = Concept(id="sec_concept_1", day_id=day.id, title="Security Concept", tier="essential", status="published")
    db_session.add(c)
    db_session.flush()

    q1 = QuickCheckQuestion(
        concept_id=c.id, question="Q1", options=["A", "B"], correct_option_index=1, explanation="B", order_index=1
    )
    db_session.add(q1)
    db_session.flush()

    rev = SpacedReviewItem(
        user_id=user_a.id,
        concept_id=c.id,
        due_date=datetime.now(timezone.utc),
        interval_days=3,
        repetition_number=1,
        status="PENDING",
    )
    db_session.add(rev)
    db_session.commit()

    ch_a = client.get(f"/curriculum/understanding/review/{rev.id}/challenge", headers=auth_student_a).json()

    # Student B attempts to submit Student A's review -> 403 Forbidden
    res_forbidden = client.post(
        f"/curriculum/understanding/review/{rev.id}/submit",
        headers=auth_student_b,
        json={
            "challenge_token": ch_a["challenge_token"],
            "answers": [{"question_id": q1.id, "selected_option_index": 1}],
        },
    )
    assert res_forbidden.status_code == 403

    # Raw score without challenge_token & answers is rejected (400 Bad Request)
    res_raw = client.post(
        f"/curriculum/understanding/review/{rev.id}/submit",
        headers=auth_student_a,
        json={"score": 0.90},
    )
    assert res_raw.status_code == 400

    # Student A submits legitimate objective answers successfully
    res_ok = client.post(
        f"/curriculum/understanding/review/{rev.id}/submit",
        headers=auth_student_a,
        json={
            "challenge_token": ch_a["challenge_token"],
            "answers": [{"question_id": q1.id, "selected_option_index": 1}],
        },
    )
    assert res_ok.status_code == 200

    # Student A attempts to submit the same review again -> 400 Bad Request
    res_dup = client.post(
        f"/curriculum/understanding/review/{rev.id}/submit",
        headers=auth_student_a,
        json={
            "challenge_token": ch_a["challenge_token"],
            "answers": [{"question_id": q1.id, "selected_option_index": 1}],
        },
    )
    assert res_dup.status_code == 400


