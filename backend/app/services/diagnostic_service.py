import random
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.config import settings
from app.models.domain import Domain, Skill
from app.models.profile import Profile
from app.models.question import Question, TestSet, TestSetQuestion
from app.models.diagnostic_test import DiagnosticTest, TestAnswer
from app.models.user import User
from app.schemas.diagnostic import (
    QuestionPublicResponse,
    DiagnosticResultResponse,
    SkillScoreItem,
    BeginnerStartResponse,
)
from app.services.domain_registry import (
    is_domain_enrollable,
    is_domain_curriculum_ready,
)

REQUIRED_COMPOSITION = {
    "basic": {
        "concept_mcq": 4,
        "output_prediction": 3,
        "spot_the_error": 2,
        "complete_the_code": 1,
    },
    "intermediate": {
        "concept_mcq": 3,
        "output_prediction": 3,
        "spot_the_error": 2,
        "complete_the_code": 2,
    },
    "advanced": {
        "concept_mcq": 3,
        "output_prediction": 4,
        "spot_the_error": 1,
        "complete_the_code": 2,
    },
}


def calculate_remaining_seconds(started_at: datetime, time_limit_minutes: int) -> int:
    """Calculates remaining seconds handling timezone awareness safely."""
    if started_at.tzinfo is None:
        started_at = started_at.replace(tzinfo=timezone.utc)
    now = datetime.now(timezone.utc)
    elapsed = (now - started_at).total_seconds()
    return max(0, int(time_limit_minutes * 60 - elapsed))


def validate_test_set_composition(db: Session, test_set: TestSet) -> tuple[bool, bool, dict[str, dict[str, int]], list[str]]:
    """Validates that a test set conforms to the 30-question composition grid."""
    errors: list[str] = []
    grid: dict[str, dict[str, int]] = {
        lvl: {pat: 0 for pat in ["concept_mcq", "output_prediction", "spot_the_error", "complete_the_code"]}
        for lvl in ["basic", "intermediate", "advanced"]
    }

    set_questions = (
        db.execute(
            select(TestSetQuestion)
            .where(TestSetQuestion.test_set_id == test_set.id)
            .order_by(TestSetQuestion.position)
        )
        .scalars()
        .all()
    )

    if len(set_questions) != 30:
        errors.append(f"Set has {len(set_questions)} questions, expected exactly 30.")

    q_ids = [sq.question_id for sq in set_questions]
    questions = db.execute(select(Question).where(Question.id.in_(q_ids))).scalars().all()
    q_map = {q.id: q for q in questions}

    all_approved = True
    seen_texts = set()

    for sq in set_questions:
        q = q_map.get(sq.question_id)
        if not q:
            errors.append(f"Position {sq.position} references missing question {sq.question_id}")
            continue

        if q.status != "approved":
            all_approved = False

        if q.question_text in seen_texts:
            errors.append(f"Duplicate question text at position {sq.position}")
        seen_texts.add(q.question_text)

        if not q.options or len(q.options) != 4:
            errors.append(f"Question {q.id} must have exactly 4 options")
        elif len(set(q.options)) != 4:
            errors.append(f"Question {q.id} has duplicate options")

        if q.options and q.correct_answer not in q.options:
            errors.append(f"Question {q.id} correct answer not found in options")

        diff = (q.difficulty or "").lower()
        pat = (q.pattern or "").lower()
        if diff in grid and pat in grid[diff]:
            grid[diff][pat] += 1
        else:
            errors.append(f"Question {q.id} has invalid difficulty '{q.difficulty}' or pattern '{q.pattern}'")

    for lvl, target_patterns in REQUIRED_COMPOSITION.items():
        for pat, target_count in target_patterns.items():
            actual = grid[lvl][pat]
            if actual != target_count:
                errors.append(f"{lvl.capitalize()} {pat}: expected {target_count}, got {actual}")

    is_valid = len(errors) == 0
    return is_valid, all_approved, grid, errors


def get_active_test_set(db: Session, domain_id: int) -> TestSet | None:
    """Retrieves the active test set for a domain (or latest draft in dev mode)."""
    # 1. Search for active set
    stmt = (
        select(TestSet)
        .where(TestSet.domain_id == domain_id, TestSet.status == "active")
        .order_by(TestSet.version.desc())
    )
    active_set = db.execute(stmt).scalars().first()
    if active_set:
        return active_set

    # 2. If draft questions allowed in development, fall back to draft test set
    if settings.ALLOW_DRAFT_QUESTIONS:
        draft_stmt = (
            select(TestSet)
            .where(TestSet.domain_id == domain_id)
            .order_by(TestSet.version.desc())
        )
        return db.execute(draft_stmt).scalars().first()

    return None


def activate_test_set(db: Session, test_set_id: int) -> TestSet:
    """Validates and activates a test set."""
    test_set = db.execute(select(TestSet).where(TestSet.id == test_set_id)).scalar_one_or_none()
    if not test_set:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Test set with ID {test_set_id} does not exist.",
        )

    is_valid, all_approved, _, errors = validate_test_set_composition(db, test_set)

    # In production, must be valid and all approved
    if not settings.ALLOW_DRAFT_QUESTIONS:
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot activate set: composition errors detected: {'; '.join(errors)}",
            )
        if not all_approved:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot activate set: all 30 questions must be approved by an SME first.",
            )

    # Archive previous active sets for this domain
    db.execute(
        update(TestSet)
        .where(TestSet.domain_id == test_set.domain_id, TestSet.id != test_set.id, TestSet.status == "active")
        .values(status="archived")
    )

    test_set.status = "active"
    db.commit()
    db.refresh(test_set)
    return test_set


def calculate_starting_level(score_basic: int, score_intermediate: int, score_advanced: int) -> str:
    """Calculates starting level from difficulty tiers using configurable score bands:

    - basic < 60% (less than 6/10) -> beginner
    - basic >= 60% and intermediate < 60% -> beginner_plus
    - intermediate >= 60% and advanced < 50% -> intermediate
    - intermediate >= 70% and advanced >= 50% -> advanced
    """
    basic_pct = (score_basic / 10.0) * 100
    inter_pct = (score_intermediate / 10.0) * 100
    adv_pct = (score_advanced / 10.0) * 100

    if basic_pct < 60.0:
        return "beginner"
    elif basic_pct >= 60.0 and inter_pct < 60.0:
        return "beginner_plus"
    elif inter_pct >= 60.0 and adv_pct < 50.0:
        return "intermediate"
    elif inter_pct >= 70.0 and adv_pct >= 50.0:
        return "advanced"
    else:
        return "intermediate"


def start_or_resume_test(db: Session, user: User) -> dict[str, Any]:
    """Starts a new test attempt or resumes an active one."""
    from app.services.profile_service import get_profile_by_user_id

    profile = get_profile_by_user_id(db, user.id)
    if not profile or not profile.onboarding_completed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please complete student onboarding before starting the diagnostic assessment.",
        )

    domain_id = profile.domain_id
    if not domain_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No domain assigned to your student profile.",
        )

    can_enroll, enroll_reason = is_domain_enrollable(domain_id)
    if not can_enroll:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=enroll_reason,
        )

    is_ready, ready_reason = is_domain_curriculum_ready(domain_id)
    if not is_ready:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=ready_reason,
        )

    # 1. ONE-ATTEMPT RULE: Check for prior completed test in this domain
    completed_test = db.execute(
        select(DiagnosticTest).where(
            DiagnosticTest.user_id == user.id,
            DiagnosticTest.domain_id == domain_id,
            DiagnosticTest.is_completed == True,
            DiagnosticTest.total_questions > 0,
        )
    ).scalars().first()

    if completed_test:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already completed the starting diagnostic test for this domain track.",
        )

    # 2. Check for active test set
    test_set = get_active_test_set(db, domain_id)
    if not test_set:
        domain_name = profile.target_role or "selected"
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"No active diagnostic assessment is currently available for the {domain_name} track. Please contact your administrator.",
        )

    # 3. Check for existing in-progress session
    active_test = db.execute(
        select(DiagnosticTest).where(
            DiagnosticTest.user_id == user.id,
            DiagnosticTest.domain_id == domain_id,
            DiagnosticTest.is_completed == False,
        )
    ).scalars().first()

    now = datetime.now(timezone.utc)

    if active_test:
        remaining = calculate_remaining_seconds(active_test.started_at, active_test.time_limit_minutes)

        if remaining <= 0:
            # Time expired -> finalize test
            finalize_test_session(db, active_test)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Your test timer has expired and the test was automatically finalized.",
            )

        # Resume active test
        answered_count = len(active_test.answers)
        current_pos = answered_count + 1
        current_q_id = active_test.question_order[answered_count]
        shuffled_info = active_test.shuffled_data[str(current_q_id)]
        q_obj = db.execute(select(Question).where(Question.id == current_q_id)).scalar_one()

        public_q = QuestionPublicResponse(
            id=q_obj.id,
            question_text=q_obj.question_text,
            pattern=q_obj.pattern,
            difficulty=q_obj.difficulty,
            options=shuffled_info["options"],
            position=current_pos,
            total_questions=30,
        )

        domain = db.execute(select(Domain).where(Domain.id == domain_id)).scalar_one()
        return {
            "test_id": active_test.id,
            "domain_id": domain_id,
            "domain_name": domain.name,
            "current_question_index": current_pos,
            "total_questions": 30,
            "time_limit_minutes": active_test.time_limit_minutes,
            "time_remaining_seconds": remaining,
            "question": public_q,
        }

    # 4. Create new test session using fixed 30 questions with student random seed
    seed = random.randint(1, 1_000_000_000)
    rng = random.Random(seed)

    set_questions = (
        db.execute(
            select(TestSetQuestion)
            .where(TestSetQuestion.test_set_id == test_set.id)
            .order_by(TestSetQuestion.position)
        )
        .scalars()
        .all()
    )

    q_ids = [sq.question_id for sq in set_questions]
    questions = db.execute(select(Question).where(Question.id.in_(q_ids))).scalars().all()
    q_map = {q.id: q for q in questions}

    ordered_qs = [q_map[sq.question_id] for sq in set_questions if sq.question_id in q_map]
    shuffled_qs = list(ordered_qs)
    rng.shuffle(shuffled_qs)

    shuffled_data: dict[str, Any] = {}
    question_order: list[int] = []

    for q in shuffled_qs:
        question_order.append(q.id)
        opts = list(q.options)
        rng.shuffle(opts)
        correct_idx = opts.index(q.correct_answer)
        shuffled_data[str(q.id)] = {
            "options": opts,
            "correct_index": correct_idx,
        }

    new_test = DiagnosticTest(
        user_id=user.id,
        domain_id=domain_id,
        test_set_id=test_set.id,
        random_seed=seed,
        total_questions=30,
        time_limit_minutes=30,
        started_at=now,
        question_order=question_order,
        shuffled_data=shuffled_data,
        is_completed=False,
    )
    db.add(new_test)
    db.commit()
    db.refresh(new_test)

    # First question
    first_q_id = question_order[0]
    first_q_obj = q_map[first_q_id]
    first_shuffled_opts = shuffled_data[str(first_q_id)]["options"]

    public_q = QuestionPublicResponse(
        id=first_q_obj.id,
        question_text=first_q_obj.question_text,
        pattern=first_q_obj.pattern,
        difficulty=first_q_obj.difficulty,
        options=first_shuffled_opts,
        position=1,
        total_questions=30,
    )

    domain = db.execute(select(Domain).where(Domain.id == domain_id)).scalar_one()
    return {
        "test_id": new_test.id,
        "domain_id": domain_id,
        "domain_name": domain.name,
        "current_question_index": 1,
        "total_questions": 30,
        "time_limit_minutes": 30,
        "time_remaining_seconds": 30 * 60,
        "question": public_q,
    }


def finalize_test_session(db: Session, test: DiagnosticTest) -> None:
    """Computes final score, difficulty breakdown, skill metrics, and assigns starting level in plain code.

    Skipped questions are excluded from the scoring denominator and never penalized.
    """
    now = datetime.now(timezone.utc)
    test.is_completed = True
    test.completed_at = now

    answers = db.execute(select(TestAnswer).where(TestAnswer.test_id == test.id)).scalars().all()
    ans_map = {a.question_id: a for a in answers}

    score_basic = 0
    score_intermediate = 0
    score_advanced = 0
    total_attempted = 0

    skill_counts: dict[str, dict[str, int]] = defaultdict(lambda: {"total": 0, "correct": 0})

    q_ids = test.question_order or []
    questions = db.execute(select(Question).where(Question.id.in_(q_ids))).scalars().all()

    for q in questions:
        diff = q.difficulty.lower()
        ans = ans_map.get(q.id)

        # Exclude skipped questions from denominator
        if ans and ans.selected_answer == "__SKIPPED__":
            continue

        total_attempted += 1
        is_corr = ans.is_correct if ans else False

        if diff == "basic":
            if is_corr: score_basic += 1
        elif diff == "intermediate":
            if is_corr: score_intermediate += 1
        elif diff == "advanced":
            if is_corr: score_advanced += 1

        skill_name = q.skill.name if q.skill else "General"
        skill_counts[skill_name]["total"] += 1
        if is_corr:
            skill_counts[skill_name]["correct"] += 1

    total_score = score_basic + score_intermediate + score_advanced

    if total_attempted > 0:
        pct = round((total_score / float(total_attempted)) * 100, 1)
        starting_level = calculate_starting_level(score_basic, score_intermediate, score_advanced)
        test.percentage = pct
        test.starting_level = starting_level
        test.skill_scores = skill_counts
    else:
        # All questions were skipped -> inconclusive, start as beginner
        test.percentage = 0.0
        test.starting_level = "beginner"
        test.skill_scores = {
            "mode": "skipped_all",
            "evaluation": "inconclusive",
            "reason": "All questions skipped",
        }

    test.score = total_score
    test.score_basic = score_basic
    test.score_intermediate = score_intermediate
    test.score_advanced = score_advanced

    db.commit()
    db.refresh(test)


def submit_answer(
    db: Session,
    test_id: int,
    user_id: int,
    question_id: int,
    selected_answer: str | None,
    time_spent_seconds: int,
) -> dict[str, Any]:
    """Records an answer for the current question and returns the next question or final status."""
    test = db.execute(select(DiagnosticTest).where(DiagnosticTest.id == test_id)).scalar_one_or_none()
    if not test or test.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Diagnostic test session not found.")

    if test.is_completed:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Test has already been completed.")

    remaining = calculate_remaining_seconds(test.started_at, test.time_limit_minutes)

    # Evaluate answer server-side
    shuffled_info = test.shuffled_data.get(str(question_id))
    if not shuffled_info:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid question for this test attempt.")

    if selected_answer is None or selected_answer == "__SKIPPED__":
        final_answer = "__SKIPPED__"
        is_correct = False
    else:
        final_answer = selected_answer
        correct_idx = shuffled_info["correct_index"]
        options = shuffled_info["options"]
        correct_option_text = options[correct_idx]
        is_correct = (selected_answer == correct_option_text)

    # Check if already answered
    existing_ans = db.execute(
        select(TestAnswer).where(TestAnswer.test_id == test.id, TestAnswer.question_id == question_id)
    ).scalar_one_or_none()

    if not existing_ans:
        ans = TestAnswer(
            test_id=test.id,
            question_id=question_id,
            selected_answer=final_answer,
            is_correct=is_correct,
            time_spent_seconds=time_spent_seconds,
        )
        db.add(ans)
        db.commit()

    # Check answered count
    answers_count = db.execute(
        select(TestAnswer).where(TestAnswer.test_id == test.id)
    ).scalars().all()
    count = len(answers_count)

    total_q = test.total_questions or 30

    # If all answered or timer expired
    if count >= total_q or remaining <= 0:
        finalize_test_session(db, test)
        return {
            "completed": True,
            "test_id": test.id,
            "next_question_index": None,
            "question": None,
            "time_remaining_seconds": 0,
        }

    # Return next question
    next_pos = count + 1
    next_q_id = test.question_order[count]
    next_q_obj = db.execute(select(Question).where(Question.id == next_q_id)).scalar_one()
    next_opts = test.shuffled_data[str(next_q_id)]["options"]

    public_q = QuestionPublicResponse(
        id=next_q_obj.id,
        question_text=next_q_obj.question_text,
        pattern=next_q_obj.pattern,
        difficulty=next_q_obj.difficulty,
        options=next_opts,
        position=next_pos,
        total_questions=total_q,
    )

    return {
        "completed": False,
        "test_id": test.id,
        "next_question_index": next_pos,
        "question": public_q,
        "time_remaining_seconds": remaining,
    }


def record_tab_switch(db: Session, test_id: int, user_id: int, count: int = 1) -> int:
    """Logs browser tab switch as an anti-cheat indicator without auto-failing."""
    test = db.execute(select(DiagnosticTest).where(DiagnosticTest.id == test_id)).scalar_one_or_none()
    if not test or test.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Diagnostic test session not found.")

    test.tab_switch_count += count
    db.commit()
    return test.tab_switch_count


def start_as_complete_beginner(
    db: Session,
    user: User,
    domain_id: int | None = None,
) -> BeginnerStartResponse:
    """Provides a zero-friction, direct entry point for students with no programming background.

    Idempotent:
    - Does not return an old 30-question benchmark.
    - Preserves existing attempts and history.
    - Resolves repeated requests to the same unassessed beginner-start record.
    """
    from app.services.profile_service import get_profile_by_user_id

    profile = get_profile_by_user_id(db, user.id)
    target_domain_id = domain_id or (profile.domain_id if profile else None)
    if not target_domain_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No domain specified or assigned to your student profile.",
        )

    can_enroll, enroll_reason = is_domain_enrollable(target_domain_id)
    if not can_enroll:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=enroll_reason)

    is_ready, ready_reason = is_domain_curriculum_ready(target_domain_id)
    if not is_ready:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=ready_reason)

    domain = db.execute(select(Domain).where(Domain.id == target_domain_id)).scalar_one_or_none()
    domain_name = domain.name if domain else f"Track {target_domain_id}"

    # Idempotency check: look for existing beginner-start record (total_questions == 0)
    existing_record = db.execute(
        select(DiagnosticTest).where(
            DiagnosticTest.user_id == user.id,
            DiagnosticTest.domain_id == target_domain_id,
            DiagnosticTest.total_questions == 0,
        )
    ).scalars().first()

    now = datetime.now(timezone.utc)

    if existing_record:
        if profile:
            profile.domain_id = target_domain_id
            profile.target_role = domain_name
            profile.onboarding_completed = True
            db.commit()

        return BeginnerStartResponse(
            test_id=existing_record.id,
            domain_id=target_domain_id,
            domain_name=domain_name,
            starting_level="beginner",
            evaluation_mode="not_assessed",
            is_assessed=False,
            message="Welcome back! Your beginner starting track is active and ready.",
            dashboard_url="/dashboard",
            curriculum_url="/today",
        )

    active_set = get_active_test_set(db, target_domain_id)
    if not active_set:
        active_set = db.execute(select(TestSet).where(TestSet.domain_id == target_domain_id)).scalars().first()
    ts_id = active_set.id if active_set else 1

    # Create explicit, backward-compatible beginner direct-start record
    new_record = DiagnosticTest(
        user_id=user.id,
        domain_id=target_domain_id,
        test_set_id=ts_id,
        random_seed=0,
        total_questions=0,
        time_limit_minutes=0,
        started_at=now,
        completed_at=now,
        is_completed=True,
        score=0,
        percentage=0.0,
        score_basic=0,
        score_intermediate=0,
        score_advanced=0,
        starting_level="beginner",
        question_order=[],
        shuffled_data={"beginner_start": True},
        skill_scores={"mode": "beginner_direct_start", "evaluation": "not_assessed"},
    )
    db.add(new_record)

    if profile:
        profile.domain_id = target_domain_id
        profile.target_role = domain_name
        profile.onboarding_completed = True

    db.commit()
    db.refresh(new_record)

    return BeginnerStartResponse(
        test_id=new_record.id,
        domain_id=target_domain_id,
        domain_name=domain_name,
        starting_level="beginner",
        evaluation_mode="not_assessed",
        is_assessed=False,
        message="Welcome to OpportunityAI! You are starting directly from the absolute basics with zero assumed knowledge.",
        dashboard_url="/dashboard",
        curriculum_url="/today",
    )


def finalize_adaptive_test_session(db: Session, test: DiagnosticTest) -> None:
    """Finalizes a 5-question adaptive assessment.

    Skipped questions are excluded from the denominator.
    If all questions are skipped, returns an inconclusive result and recommends beginner-level teaching.
    """
    now = datetime.now(timezone.utc)
    test.is_completed = True
    test.completed_at = now

    answers = db.execute(select(TestAnswer).where(TestAnswer.test_id == test.id)).scalars().all()
    ans_map = {a.question_id: a for a in answers}

    q_ids = test.question_order or []
    questions = db.execute(select(Question).where(Question.id.in_(q_ids))).scalars().all()

    total_attempted = 0
    correct_count = 0

    skill_counts: dict[str, dict[str, int]] = defaultdict(lambda: {"total": 0, "correct": 0})

    for q in questions:
        ans = ans_map.get(q.id)
        skill_name = q.skill.name if q.skill else "Foundations"

        if ans is None or ans.selected_answer == "__SKIPPED__":
            continue

        total_attempted += 1
        skill_counts[skill_name]["total"] += 1
        if ans.is_correct:
            correct_count += 1
            skill_counts[skill_name]["correct"] += 1

    test.score = correct_count
    test.score_basic = correct_count
    test.score_intermediate = 0
    test.score_advanced = 0

    if total_attempted > 0:
        pct = round((correct_count / float(total_attempted)) * 100.0, 1)
        test.percentage = pct
        test.starting_level = "beginner_plus" if pct >= 60.0 else "beginner"
        test.skill_scores = skill_counts
    else:
        # All questions skipped
        test.percentage = 0.0
        test.starting_level = "beginner"
        test.skill_scores = {
            "mode": "adaptive_inconclusive",
            "evaluation": "inconclusive",
            "reason": "All questions skipped",
        }

    db.commit()
    db.refresh(test)


def start_beginner_adaptive_check(
    db: Session,
    user: User,
    domain_id: int | None = None,
) -> dict[str, Any]:
    """Starts a friendly 5-question adaptive check evaluating intuition and foundational concepts."""
    from app.services.profile_service import get_profile_by_user_id

    profile = get_profile_by_user_id(db, user.id)
    target_domain_id = domain_id or (profile.domain_id if profile else None)
    if not target_domain_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No domain specified or assigned to your student profile.",
        )

    can_enroll, enroll_reason = is_domain_enrollable(target_domain_id)
    if not can_enroll:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=enroll_reason)

    is_ready, ready_reason = is_domain_curriculum_ready(target_domain_id)
    if not is_ready:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=ready_reason)

    domain = db.execute(select(Domain).where(Domain.id == target_domain_id)).scalar_one_or_none()
    domain_name = domain.name if domain else f"Track {target_domain_id}"

    # Check for active in-progress adaptive test session
    active_test = db.execute(
        select(DiagnosticTest).where(
            DiagnosticTest.user_id == user.id,
            DiagnosticTest.domain_id == target_domain_id,
            DiagnosticTest.is_completed == False,
        )
    ).scalars().first()

    now = datetime.now(timezone.utc)

    if active_test and active_test.shuffled_data and active_test.shuffled_data.get("is_adaptive"):
        remaining = calculate_remaining_seconds(active_test.started_at, active_test.time_limit_minutes)
        if remaining <= 0:
            finalize_adaptive_test_session(db, active_test)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Your test timer has expired and the test was automatically finalized.",
            )

        answered_count = len(active_test.answers)
        if answered_count >= active_test.total_questions:
            finalize_adaptive_test_session(db, active_test)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="All questions for this adaptive check have already been answered.",
            )

        current_pos = answered_count + 1
        current_q_id = active_test.question_order[answered_count]
        shuffled_info = active_test.shuffled_data[str(current_q_id)]
        q_obj = db.execute(select(Question).where(Question.id == current_q_id)).scalar_one()

        public_q = QuestionPublicResponse(
            id=q_obj.id,
            question_text=q_obj.question_text,
            pattern=q_obj.pattern,
            difficulty=q_obj.difficulty,
            options=shuffled_info["options"],
            position=current_pos,
            total_questions=active_test.total_questions,
        )

        return {
            "test_id": active_test.id,
            "domain_id": target_domain_id,
            "domain_name": domain_name,
            "current_question_index": current_pos,
            "total_questions": active_test.total_questions,
            "time_limit_minutes": active_test.time_limit_minutes,
            "time_remaining_seconds": remaining,
            "is_adaptive": True,
            "question": public_q,
        }

    # Fetch 5 basic questions for this domain
    basic_questions = (
        db.execute(
            select(Question)
            .where(
                Question.domain_id == target_domain_id,
                Question.difficulty == "basic",
            )
            .order_by(Question.id)
            .limit(5)
        )
        .scalars()
        .all()
    )

    if len(basic_questions) < 5:
        basic_questions = (
            db.execute(
                select(Question)
                .where(Question.domain_id == target_domain_id)
                .order_by(Question.id)
                .limit(5)
            )
            .scalars()
            .all()
        )

    if not basic_questions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"No questions are currently configured for {domain_name}.",
        )

    seed = random.randint(1, 1_000_000_000)
    rng = random.Random(seed)

    question_order = []
    shuffled_data: dict[str, Any] = {"is_adaptive": True}

    for q in basic_questions:
        question_order.append(q.id)
        opts = list(q.options)
        rng.shuffle(opts)
        correct_idx = opts.index(q.correct_answer) if q.correct_answer in opts else 0
        shuffled_data[str(q.id)] = {
            "options": opts,
            "correct_index": correct_idx,
        }

    active_set = get_active_test_set(db, target_domain_id)
    if not active_set:
        active_set = db.execute(select(TestSet).where(TestSet.domain_id == target_domain_id)).scalars().first()
    ts_id = active_set.id if active_set else 1

    new_test = DiagnosticTest(
        user_id=user.id,
        domain_id=target_domain_id,
        test_set_id=ts_id,
        random_seed=seed,
        total_questions=len(question_order),
        time_limit_minutes=10,
        started_at=now,
        question_order=question_order,
        shuffled_data=shuffled_data,
        is_completed=False,
    )
    db.add(new_test)

    if profile:
        profile.domain_id = target_domain_id
        profile.target_role = domain_name

    db.commit()
    db.refresh(new_test)

    first_q = basic_questions[0]
    first_opts = shuffled_data[str(first_q.id)]["options"]

    public_q = QuestionPublicResponse(
        id=first_q.id,
        question_text=first_q.question_text,
        pattern=first_q.pattern,
        difficulty=first_q.difficulty,
        options=first_opts,
        position=1,
        total_questions=len(question_order),
    )

    return {
        "test_id": new_test.id,
        "domain_id": target_domain_id,
        "domain_name": domain_name,
        "current_question_index": 1,
        "total_questions": len(question_order),
        "time_limit_minutes": 10,
        "time_remaining_seconds": 600,
        "is_adaptive": True,
        "question": public_q,
    }


def submit_adaptive_question_answer(
    db: Session,
    test_id: int,
    user_id: int,
    question_id: int,
    selected_answer: str | None,
    is_skipped: bool,
    time_spent_seconds: int,
) -> dict[str, Any]:
    """Submits an answer for the 5-question adaptive check, supporting explicit skipping without penalty."""
    test = db.execute(select(DiagnosticTest).where(DiagnosticTest.id == test_id)).scalar_one_or_none()
    if not test or test.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Diagnostic test session not found.")

    if test.is_completed:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Test has already been completed.")

    remaining = calculate_remaining_seconds(test.started_at, test.time_limit_minutes)

    shuffled_info = test.shuffled_data.get(str(question_id)) if test.shuffled_data else None
    if not shuffled_info:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid question for this test attempt.")

    # Check if already answered
    existing_ans = db.execute(
        select(TestAnswer).where(TestAnswer.test_id == test.id, TestAnswer.question_id == question_id)
    ).scalar_one_or_none()
    if existing_ans:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Question has already been answered.")

    if is_skipped or selected_answer is None or selected_answer == "__SKIPPED__":
        final_answer = "__SKIPPED__"
        is_corr = False
    else:
        final_answer = selected_answer
        correct_idx = shuffled_info["correct_index"]
        correct_opt = shuffled_info["options"][correct_idx]
        is_corr = (selected_answer == correct_opt)

    answer_record = TestAnswer(
        test_id=test.id,
        question_id=question_id,
        selected_answer=final_answer,
        is_correct=is_corr,
        time_spent_seconds=time_spent_seconds,
    )
    db.add(answer_record)
    db.commit()

    answered_answers = db.execute(
        select(TestAnswer).where(TestAnswer.test_id == test.id)
    ).scalars().all()
    count = len(answered_answers)

    if count >= test.total_questions or remaining <= 0:
        finalize_adaptive_test_session(db, test)
        return {
            "completed": True,
            "test_id": test.id,
            "next_question_index": None,
            "question": None,
            "time_remaining_seconds": 0,
        }

    next_pos = count + 1
    next_q_id = test.question_order[count]
    next_shuffled = test.shuffled_data[str(next_q_id)]
    next_q_obj = db.execute(select(Question).where(Question.id == next_q_id)).scalar_one()

    public_q = QuestionPublicResponse(
        id=next_q_obj.id,
        question_text=next_q_obj.question_text,
        pattern=next_q_obj.pattern,
        difficulty=next_q_obj.difficulty,
        options=next_shuffled["options"],
        position=next_pos,
        total_questions=test.total_questions,
    )

    return {
        "completed": False,
        "test_id": test.id,
        "next_question_index": next_pos,
        "question": public_q,
        "time_remaining_seconds": remaining,
    }


def get_test_result(db: Session, test_id: int, current_user: User) -> DiagnosticResultResponse:
    """Returns the full scorecard without any answer key or question explanations.

    Handles scored benchmarks, direct beginner start (not_assessed), and all-skipped (inconclusive).
    """
    test = db.execute(select(DiagnosticTest).where(DiagnosticTest.id == test_id)).scalar_one_or_none()
    if not test:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Diagnostic test not found.")

    # Permission check: student owner or admin
    if current_user.role == "student" and test.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied to another student's test results.")

    if not test.is_completed:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This diagnostic test has not been completed yet.")

    domain = db.execute(select(Domain).where(Domain.id == test.domain_id)).scalar_one_or_none()
    domain_name = domain.name if domain else f"Track {test.domain_id}"

    # 1. Direct Beginner Start (Not Assessed)
    is_beginner_start = (
        test.total_questions == 0
        or (test.shuffled_data and test.shuffled_data.get("beginner_start") is True)
        or (isinstance(test.skill_scores, dict) and test.skill_scores.get("mode") == "beginner_direct_start")
    )
    if is_beginner_start:
        return DiagnosticResultResponse(
            test_id=test.id,
            domain_id=test.domain_id,
            domain_name=domain_name,
            score=0,
            total_questions=0,
            percentage=None,
            evaluation_mode="not_assessed",
            is_assessed=False,
            score_basic=0,
            score_intermediate=0,
            score_advanced=0,
            starting_level="beginner",
            self_rated_level=None,
            conflict_note=None,
            tab_switch_count=test.tab_switch_count,
            skill_scores=[],
            strengths=[],
            weak_areas=[],
            advisory_note=(
                "Starting from Scratch: You have chosen to begin directly from the fundamentals with zero assumed knowledge. "
                "Welcome to Day 1!"
            ),
            completed_at=test.completed_at,
        )

    # 2. Inconclusive (All questions skipped)
    is_inconclusive = (
        isinstance(test.skill_scores, dict)
        and test.skill_scores.get("evaluation") == "inconclusive"
    )
    if is_inconclusive:
        return DiagnosticResultResponse(
            test_id=test.id,
            domain_id=test.domain_id,
            domain_name=domain_name,
            score=0,
            total_questions=test.total_questions,
            percentage=None,
            evaluation_mode="inconclusive",
            is_assessed=False,
            inconclusive_reason="All questions were skipped. We recommend starting with Day 1 fundamentals.",
            score_basic=0,
            score_intermediate=0,
            score_advanced=0,
            starting_level="beginner",
            self_rated_level=None,
            conflict_note=None,
            tab_switch_count=test.tab_switch_count,
            skill_scores=[],
            strengths=[],
            weak_areas=[],
            advisory_note=(
                "Assessment Inconclusive: You opted to skip the check. You will start with complete fundamentals."
            ),
            completed_at=test.completed_at,
        )

    # 3. Scored Assessment (Adaptive or 30-question benchmark)
    skill_items: list[SkillScoreItem] = []
    strengths: list[str] = []
    weak_areas: list[str] = []

    if isinstance(test.skill_scores, dict):
        for skill_name, data in test.skill_scores.items():
            if not isinstance(data, dict):
                continue
            total = data.get("total", 0)
            corr = data.get("correct", 0)
            p = round((corr / total * 100.0), 1) if total > 0 else 0.0

            label = None
            if total >= 3:
                if p >= 75.0:
                    label = "strong"
                    strengths.append(skill_name)
                elif p >= 50.0:
                    label = "mixed"
                else:
                    label = "weak"
                    weak_areas.append(skill_name)

            skill_items.append(
                SkillScoreItem(
                    skill_name=skill_name,
                    total_questions=total,
                    correct_count=corr,
                    percentage=p,
                    label=label,
                )
            )

    # Conflict check against self-rated level
    from app.services.profile_service import get_profile_by_user_id
    profile = get_profile_by_user_id(db, test.user_id)
    self_rated = None
    conflict_note = None

    if profile and profile.self_rated_skills:
        levels = [s.get("level") for s in profile.self_rated_skills if s.get("level")]
        if levels:
            self_rated = max(set(levels), key=levels.count)

        if self_rated and self_rated.lower() == "advanced" and test.starting_level in ["beginner", "beginner_plus"]:
            conflict_note = (
                f"Your self-assessment was {self_rated}, but based on your diagnostic score ({test.percentage}%), "
                f"your starting track is set to {test.starting_level.replace('_', ' ').capitalize()} to master core concepts first."
            )
        elif self_rated and self_rated.lower() == "basic" and test.starting_level == "advanced":
            conflict_note = (
                f"You self-rated as {self_rated}, but scored an outstanding {test.percentage}%. "
                "Your roadmap will advance directly to specialized advanced modules!"
            )

    return DiagnosticResultResponse(
        test_id=test.id,
        domain_id=test.domain_id,
        domain_name=domain_name,
        score=test.score,
        total_questions=test.total_questions,
        percentage=test.percentage,
        evaluation_mode="scored",
        is_assessed=True,
        score_basic=test.score_basic,
        score_intermediate=test.score_intermediate,
        score_advanced=test.score_advanced,
        starting_level=test.starting_level or "beginner",
        self_rated_level=self_rated,
        conflict_note=conflict_note,
        tab_switch_count=test.tab_switch_count,
        skill_scores=skill_items,
        strengths=strengths,
        weak_areas=weak_areas,
        completed_at=test.completed_at,
    )
