import pytest
from datetime import datetime, timezone
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.college import College
from app.models.domain import Domain
from app.models.user import User
from app.models.profile import Profile
from app.models.plan import Plan, PlanStep
from app.models.curriculum import (
    CurriculumWeek,
    CurriculumDay,
    Concept,
    QuickCheckQuestion,
    DayTask,
    TaskHint,
    StudentConceptProgress,
    StudentDayProgress,
    StudentTaskAttempt,
    StudentReflection,
)
from app.services.auth_service import create_access_token, hash_password
from app.services.college_service import get_college_tpo_analytics


def create_test_student(
    db: Session,
    email: str = "curriculum_student@example.com",
    college_id: int = 1,
    domain_id: int = 2,
    domain_name: str = "Python Developer",
) -> tuple[User, str]:
    """Helper to create a student user with active profile, plan, and JWT bearer token."""
    user = User(
        email=email,
        full_name=email.split("@")[0].replace("_", " ").title(),
        hashed_password=hash_password("SecurePassword123!"),
        role="student",
        college_id=college_id,
        is_active=True,
        consent_given=True,
    )
    db.add(user)
    db.flush()

    profile = Profile(
        user_id=user.id,
        college_name="Demo Institute of Technology",
        course="Computer Science",
        year_of_study=3,
        hours_per_week=20,
        domain_id=domain_id,
        target_role=domain_name,
        duration_months=3,
        onboarding_completed=True,
    )
    db.add(profile)

    plan = Plan(
        user_id=user.id,
        target_role=domain_name,
        duration_months=3,
        roadmap_pattern="pattern_1",
        starting_level="beginner",
        result_json={"curriculum_driven": True},
    )
    db.add(plan)
    db.flush()

    step = PlanStep(
        plan_id=plan.id,
        phase_name="Week 1",
        title="Python Fundamentals",
        description="Day 1 Drills",
        estimated_hours=2,
        step_type="study",
        order_index=1,
        is_done=False,
    )
    db.add(step)
    db.commit()
    db.refresh(user)

    token = create_access_token(str(user.id))
    return user, token


def create_test_curriculum(db: Session, domain_id: int = 2) -> tuple[CurriculumWeek, CurriculumDay, CurriculumDay, Concept, DayTask]:
    """Helper to seed Week 1, Day 1 (with concept and task) and Day 2."""
    week = CurriculumWeek(
        domain_id=domain_id,
        week_number=1,
        title="Python Core Fundamentals",
        goal="Master core syntax, data types, and functions",
        status="published",
    )
    db.add(week)
    db.flush()

    day1 = CurriculumDay(
        week_id=week.id,
        day_number=1,
        title="Day 1: Runtime & Variables",
        goal="Learn variables and print statements",
        estimated_minutes=150,
        prepare_items=["Verify Python installed", "Open VS Code"],
        recap_questions=[],
        status="published",
    )
    day2 = CurriculumDay(
        week_id=week.id,
        day_number=2,
        title="Day 2: Conditionals & Logic",
        goal="Master if/elif/else branching",
        estimated_minutes=150,
        prepare_items=["Review Day 1 notes"],
        recap_questions=[{"question": "How to define variable?", "answer": "x = value"}],
        status="published",
    )
    db.add_all([day1, day2])
    db.flush()

    concept = Concept(
        id="py_w1d1_vars",
        day_id=day1.id,
        order_index=1,
        title="Variables & Data Types",
        estimated_minutes=8,
        is_core=True,
        difficulty="basic",
        status="published",
        content_blocks=[
            {"type": "points", "items": [{"text": "Variables in Python are dynamically typed."}]}
        ],
    )
    db.add(concept)
    db.flush()

    # 3 quick check questions for server-side grading
    qc1 = QuickCheckQuestion(
        concept_id=concept.id,
        question="What is the type of 42?",
        options=["int", "str", "float", "bool"],
        correct_option_index=0,
        explanation="42 is an integer",
        order_index=1,
    )
    qc2 = QuickCheckQuestion(
        concept_id=concept.id,
        question="What is the type of 'Hello'?",
        options=["int", "str", "float", "bool"],
        correct_option_index=1,
        explanation="Quotes denote strings",
        order_index=2,
    )
    qc3 = QuickCheckQuestion(
        concept_id=concept.id,
        question="What is the type of 3.14?",
        options=["int", "str", "float", "bool"],
        correct_option_index=2,
        explanation="Decimals represent floats",
        order_index=3,
    )
    db.add_all([qc1, qc2, qc3])

    task = DayTask(
        day_id=day1.id,
        task_key="py_w1d1_task1",
        task_type="write_code",
        title="Variable Declaration",
        statement="Declare a variable named score with value 100 and name with 'Alex'.",
        verification_criteria="score is 100, name is 'Alex'",
        starter_code="# Write your code below\n",
        reference_solution="score = 100\nname = 'Alex'",
        order_index=1,
    )
    db.add(task)
    db.flush()

    h1 = TaskHint(task_id=task.id, hint_level=1, content="Use assignment operator '='.")
    h2 = TaskHint(task_id=task.id, hint_level=2, content="Assign integer 100 to score and 'Alex' in quotes to name.")
    h3 = TaskHint(task_id=task.id, hint_level=3, content="score = 100\nname = 'Alex'")
    db.add_all([h1, h2, h3])

    db.commit()
    db.refresh(week)
    db.refresh(day1)
    db.refresh(day2)
    db.refresh(concept)
    db.refresh(task)

    return week, day1, day2, concept, task


# ============================================================================
# 1. DAY UNLOCK PROGRESSION TESTS
# ============================================================================

def test_day_unlock_progression(client: TestClient, db_session: Session):
    """Day 1 is available initially, Day 2 is locked until Day 1 is completed."""
    user, token = create_test_student(db_session, email="progression_user@example.com")
    week, day1, day2, concept, task = create_test_curriculum(db_session)
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Check week overview: Day 1 available, Day 2 locked
    res = client.get("/curriculum/weeks", headers=headers)
    assert res.status_code == 200
    weeks = res.json()
    assert len(weeks) >= 1
    w1 = next(w for w in weeks if w["week_number"] == 1)
    d1 = next(d for d in w1["days"] if d["day_number"] == 1)
    d2 = next(d for d in w1["days"] if d["day_number"] == 2)
    assert d1["user_status"] in ("available", "in_progress")
    assert d2["user_status"] == "locked"

    # 2. Check Day 2 detail directly: must be locked
    res_d2 = client.get("/curriculum/days/1/2", headers=headers)
    assert res_d2.status_code == 200
    assert res_d2.json()["user_status"] == "locked"

    # 3. Complete Day 1: mark concept complete and submit reflection
    client.post(
        f"/curriculum/concepts/{concept.id}/complete",
        json={"notes": "All done"},
        headers=headers,
    )
    ref_res = client.post(
        f"/curriculum/days/{day1.id}/reflection",
        json={"what_learned": "Learned Python variables and runtime", "what_confused": "Nothing confused"},
        headers=headers,
    )
    assert ref_res.status_code == 200

    # 4. Day 2 must now unlock and become available!
    res_d2_after = client.get("/curriculum/days/1/2", headers=headers)
    assert res_d2_after.status_code == 200
    assert res_d2_after.json()["user_status"] == "available"


# ============================================================================
# 2. QUICK CHECK SERVER-SIDE GRADING & SHIELDING TESTS
# ============================================================================

def test_quick_check_shielding_and_grading(client: TestClient, db_session: Session):
    """Correct answers are NEVER exposed in GET; server grades and applies 2/3 pass threshold."""
    user, token = create_test_student(db_session, email="qc_student@example.com")
    week, day1, day2, concept, task = create_test_curriculum(db_session)
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Verify GET /curriculum/days/1/1 does NOT leak correct_option_index
    res_day = client.get("/curriculum/days/1/1", headers=headers)
    assert res_day.status_code == 200
    day_json = res_day.json()
    c = day_json["concepts"][0]
    for q in c["quick_checks"]:
        assert "correct_option_index" not in q
        assert "options" in q
        assert len(q["options"]) == 4

    # 2. Submit answers per question to /curriculum/quick-checks/{question_id}/answer
    qcs = db_session.query(QuickCheckQuestion).filter(QuickCheckQuestion.concept_id == concept.id).order_by(QuickCheckQuestion.order_index).all()
    
    # Question 1: correct (option 0)
    res_q1 = client.post(
        f"/curriculum/quick-checks/{qcs[0].id}/answer",
        json={"question_id": qcs[0].id, "selected_option_index": 0},
        headers=headers,
    )
    assert res_q1.status_code == 200
    data_q1 = res_q1.json()
    assert data_q1["is_correct"] is True
    assert data_q1["correct_option_index"] == 0
    assert "explanation" in data_q1

    # Question 2: correct (option 1) -> triggers >= 2 correct threshold
    res_q2 = client.post(
        f"/curriculum/quick-checks/{qcs[1].id}/answer",
        json={"question_id": qcs[1].id, "selected_option_index": 1},
        headers=headers,
    )
    assert res_q2.status_code == 200
    assert res_q2.json()["is_correct"] is True

    # Verify concept progress is recorded as completed in DB
    cp = db_session.query(StudentConceptProgress).filter(
        StudentConceptProgress.user_id == user.id,
        StudentConceptProgress.concept_id == concept.id,
    ).first()
    assert cp is not None
    assert cp.status == "completed"
    assert cp.quick_check_score >= 2


def test_quick_check_retry_and_needs_revision(client: TestClient, db_session: Session):
    """Failing quick check questions flags needs_revision after 2 attempts with score < 2."""
    user, token = create_test_student(db_session, email="qc_retry_student@example.com")
    week, day1, day2, concept, task = create_test_curriculum(db_session)
    headers = {"Authorization": f"Bearer {token}"}

    qcs = db_session.query(QuickCheckQuestion).filter(QuickCheckQuestion.concept_id == concept.id).order_by(QuickCheckQuestion.order_index).all()

    # Attempt 1: wrong answer (option 3 is wrong, correct is 0)
    r1 = client.post(
        f"/curriculum/quick-checks/{qcs[0].id}/answer",
        json={"question_id": qcs[0].id, "selected_option_index": 3},
        headers=headers,
    )
    assert r1.status_code == 200
    assert r1.json()["is_correct"] is False

    # Check status is in_progress
    cp1 = db_session.query(StudentConceptProgress).filter(
        StudentConceptProgress.user_id == user.id,
        StudentConceptProgress.concept_id == concept.id,
    ).first()
    assert cp1.status == "in_progress"

    # Attempt 2: wrong answer (option 3 is wrong, correct is 1)
    r2 = client.post(
        f"/curriculum/quick-checks/{qcs[1].id}/answer",
        json={"question_id": qcs[1].id, "selected_option_index": 3},
        headers=headers,
    )
    assert r2.status_code == 200
    assert r2.json()["is_correct"] is False

    # Now attempts >= 2 and score < 2 -> flags needs_revision
    db_session.refresh(cp1)
    assert cp1.status == "needs_revision"


# ============================================================================
# 3. HINT GATING & ORDERING TESTS
# ============================================================================

def test_hint_gating_30_char_requirement_and_sequential_order(client: TestClient, db_session: Session):
    """Hint 1 requires >= 30 chars attempt; sequential ordering (1 -> 2 -> 3) is strictly enforced."""
    user, token = create_test_student(db_session, email="hint_student@example.com")
    week, day1, day2, concept, task = create_test_curriculum(db_session)
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Request Hint 1 with attempt < 30 chars -> 400 Bad Request
    short_attempt = "score = 10"  # 10 chars
    res_short = client.post(
        f"/curriculum/tasks/{task.id}/hints/1",
        json={"attempt_text": short_attempt},
        headers=headers,
    )
    assert res_short.status_code == 400
    assert "at least 30 characters" in res_short.json()["detail"]

    # 2. Request Hint 1 with attempt >= 30 chars -> 200 OK
    valid_attempt = "# Attempting to declare my variables\nscore = 100\nname = 'Alex'"
    res_h1 = client.post(
        f"/curriculum/tasks/{task.id}/hints/1",
        json={"attempt_text": valid_attempt},
        headers=headers,
    )
    assert res_h1.status_code == 200
    h1_data = res_h1.json()
    assert h1_data["hint_level"] == 1
    assert "content" in h1_data

    # 3. Request Hint 3 directly while Hint 2 is locked -> 400 Bad Request
    res_skip = client.post(
        f"/curriculum/tasks/{task.id}/hints/3",
        json={},
        headers=headers,
    )
    assert res_skip.status_code == 400
    assert "sequential" in res_skip.json()["detail"].lower()

    # 4. Request Hint 2 -> 200 OK
    res_h2 = client.post(
        f"/curriculum/tasks/{task.id}/hints/2",
        json={},
        headers=headers,
    )
    assert res_h2.status_code == 200
    assert res_h2.json()["hint_level"] == 2

    # 5. Request Hint 3 -> 200 OK
    res_h3 = client.post(
        f"/curriculum/tasks/{task.id}/hints/3",
        json={},
        headers=headers,
    )
    assert res_h3.status_code == 200
    assert res_h3.json()["hint_level"] == 3


# ============================================================================
# 4. REFERENCE SOLUTION SHIELDING TESTS
# ============================================================================

def test_reference_solution_shielded_until_submission(client: TestClient, db_session: Session):
    """Reference solution is shielded (None) until student submits their task attempt."""
    user, token = create_test_student(db_session, email="ref_solution_student@example.com")
    week, day1, day2, concept, task = create_test_curriculum(db_session)
    headers = {"Authorization": f"Bearer {token}"}

    # 1. In Day view, reference_solution is None
    res_day = client.get("/curriculum/days/1/1", headers=headers)
    assert res_day.status_code == 200
    tasks = res_day.json()["tasks"]
    assert len(tasks) >= 1
    t = tasks[0]
    assert t["reference_solution"] is None

    # 2. Submit task attempt
    res_submit = client.post(
        f"/curriculum/tasks/{task.id}/attempt",
        json={"attempt_text": "score = 100\nname = 'Alex'"},
        headers=headers,
    )
    assert res_submit.status_code == 200
    submit_data = res_submit.json()
    assert submit_data["is_submitted"] is True
    assert submit_data["reference_solution"] == "score = 100\nname = 'Alex'"

    # 3. Now in Day view, reference_solution is accessible
    res_day_after = client.get("/curriculum/days/1/1", headers=headers)
    assert res_day_after.status_code == 200
    t_after = res_day_after.json()["tasks"][0]
    assert t_after["reference_solution"] == "score = 100\nname = 'Alex'"


# ============================================================================
# 5. REFLECTION PRIVACY & STUDENT ISOLATION
# ============================================================================

def test_reflection_privacy_and_isolation(client: TestClient, db_session: Session):
    """Reflections are strictly isolated per student."""
    user_a, token_a = create_test_student(db_session, email="student_alice@example.com")
    user_b, token_b = create_test_student(db_session, email="student_bob@example.com")
    week, day1, day2, concept, task = create_test_curriculum(db_session)

    headers_a = {"Authorization": f"Bearer {token_a}"}
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # Student Alice submits reflection
    res_a = client.post(
        f"/curriculum/days/{day1.id}/reflection",
        json={"what_learned": "Alice's private learning notes", "what_confused": "Alice's confusions"},
        headers=headers_a,
    )
    assert res_a.status_code == 200

    # Verify Alice's reflection exists in DB
    ref_a = db_session.query(StudentReflection).filter(StudentReflection.user_id == user_a.id).first()
    assert ref_a is not None
    assert ref_a.what_learned == "Alice's private learning notes"

    # Verify Bob has NO reflection in DB
    ref_b = db_session.query(StudentReflection).filter(StudentReflection.user_id == user_b.id).first()
    assert ref_b is None

    # Bob's Day 1 progress does NOT inherit Alice's reflection
    res_bob_drill = client.get("/curriculum/today", headers=headers_b)
    assert res_bob_drill.status_code == 200
    assert res_bob_drill.json()["day_status"] != "completed"


# ============================================================================
# 6. COLLEGE ADMIN STUDENT TABLE CURRICULUM METRICS
# ============================================================================

def test_college_admin_student_table_metrics(client: TestClient, db_session: Session):
    """College admin analytics include current_week, current_day, days_completed, on_track_status."""
    user, token = create_test_student(db_session, email="college_metrics_student@example.com", college_id=1)
    week, day1, day2, concept, task = create_test_curriculum(db_session)

    # Mark Day 1 completed for user
    day_prog = StudentDayProgress(
        user_id=user.id,
        day_id=day1.id,
        status="completed",
        prep_completed=True,
        recap_score=100,
        concepts_completed=True,
        tasks_completed=True,
        completed_at=datetime.now(timezone.utc),
    )
    db_session.add(day_prog)
    db_session.commit()

    analytics = get_college_tpo_analytics(db_session, college_id=1)
    assert analytics.total_students >= 1

    student_item = next((s for s in analytics.students if s.id == user.id), None)
    assert student_item is not None
    assert student_item.days_completed == 1
    assert student_item.current_day == 2
    assert student_item.current_week == 1
    assert student_item.on_track_status in ("on_track", "behind")
