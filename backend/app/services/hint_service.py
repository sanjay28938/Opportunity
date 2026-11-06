from datetime import datetime, timezone
import logging
from typing import Any
from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.ai.base import BaseAIClient, AIServiceError, AIValidationError
from app.ai.gemini_client import GeminiClient
from app.config import settings
from app.models.plan import Plan, PlanStep
from app.models.practice_attempt import PracticeAttempt
from app.prompts.hint_prompt import HINT_COACH_SYSTEM_PROMPT, build_hint_prompt
from app.schemas.hint import HintRequest, HintResponse, HintResult, PracticeAttemptResponse
from app.services.plan_service import is_mock_mode_active

logger = logging.getLogger("opportunity.services.hint")


def count_today_hints_for_user(db: Session, user_id: int) -> int:
    """Counts the number of hints unlocked by a user today in UTC."""
    start_of_today = datetime.now(timezone.utc).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    stmt = select(func.count(PracticeAttempt.id)).where(
        PracticeAttempt.user_id == user_id,
        PracticeAttempt.created_at >= start_of_today,
    )
    return db.execute(stmt).scalar() or 0


def get_step_problem_statement(plan_step: PlanStep, problem_index: int) -> str:
    """Extracts problem statement from the parent plan's result_json for this step."""
    plan = plan_step.plan
    if plan and plan.result_json:
        roadmap = plan.result_json.get("roadmap", {})
        phases = roadmap.get("phases", [])
        for phase in phases:
            for s in phase.get("steps", []):
                if s.get("title", "").strip().lower() == plan_step.title.strip().lower():
                    tasks = s.get("practice_tasks", [])
                    if 0 <= problem_index < len(tasks):
                        return tasks[problem_index]
    return f"Practice Exercise #{problem_index + 1} for '{plan_step.title}'"


def generate_mock_hint(attempt_text: str, level: int) -> str:
    """Generates a prompt-compliant, deterministic hint for AI_MOCK_MODE."""
    trimmed = attempt_text.strip()
    preview = trimmed[:45] + "..." if len(trimmed) > 45 else trimmed
    if level == 1:
        return (
            f"Guiding question: You mentioned '{preview}'. "
            "Have you verified the data types and boundary conditions before executing your main loop?"
        )
    elif level == 2:
        return (
            "Concept nudge: Look closely at your core data structures. "
            "Consider utilizing standard library aggregation or dictionary lookups to eliminate nested iterations."
        )
    elif level == 3:
        return (
            "Partial hint: First, sanitize and filter incoming records with a defensive check. "
            "Next, transform each valid record into your target format before accumulating the results."
        )
    else:
        return (
            "Approach outline: 1. Validate inputs and handle empty or null values defensively. "
            "2. Apply the filtering logic across valid items. 3. Aggregate or format results and return the final payload."
        )


def request_hint_for_step(
    db: Session,
    user_id: int,
    step_id: int,
    payload: HintRequest,
    ai_client: BaseAIClient | None = None,
) -> HintResponse:
    """Validates student effort, enforces strict sequential hint unlocking, and generates hint."""
    # 1. Ownership & Step Existence Check
    stmt = (
        select(PlanStep)
        .join(Plan, PlanStep.plan_id == Plan.id)
        .where(PlanStep.id == step_id, Plan.user_id == user_id)
    )
    step = db.execute(stmt).scalar_one_or_none()
    if not step:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plan step not found or does not belong to you.",
        )

    # 2. Rule: attempt_text must be at least 30 characters (the student must try first)
    cleaned_attempt = payload.attempt_text.strip()
    if len(cleaned_attempt) < 30:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="What you have tried must be at least 30 characters explaining your thought process or code.",
        )

    # 3. Rule: Level bounds and sequential ladder rule
    if payload.level < 1 or payload.level > 4:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Hint level must be between 1 and 4.",
        )

    # Find highest level already unlocked for this specific problem
    highest_level_stmt = select(func.max(PracticeAttempt.hint_level_used)).where(
        PracticeAttempt.user_id == user_id,
        PracticeAttempt.plan_step_id == step_id,
        PracticeAttempt.problem_index == payload.problem_index,
    )
    highest_level = db.execute(highest_level_stmt).scalar() or 0

    if payload.level != highest_level + 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Requested level {payload.level} is invalid. "
                f"Hints must be unlocked sequentially. Next expected level is {highest_level + 1}."
            ),
        )

    # 4. Rate Limiting Check
    today_count = count_today_hints_for_user(db, user_id)
    if today_count >= settings.MAX_HINTS_PER_USER_PER_DAY:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=(
                f"Daily limit of {settings.MAX_HINTS_PER_USER_PER_DAY} hints reached for today. "
                "Try writing out your thoughts and come back tomorrow!"
            ),
        )

    # 5. Determine problem statement context
    problem_text = payload.problem_text or get_step_problem_statement(step, payload.problem_index)

    # 6. Generate Hint (AI_MOCK_MODE or Gemini)
    if is_mock_mode_active():
        logger.info(
            "AI_MOCK_MODE active: generating mock hint for user %s, step %s, problem %s, level %s",
            user_id,
            step_id,
            payload.problem_index,
            payload.level,
        )
        hint_content = generate_mock_hint(cleaned_attempt, payload.level)
    else:
        client = ai_client or GeminiClient()
        user_prompt = build_hint_prompt(
            problem_text=problem_text,
            attempt_text=cleaned_attempt,
            level=payload.level,
        )
        try:
            result = client.generate_structured(
                system_prompt=HINT_COACH_SYSTEM_PROMPT,
                user_prompt=user_prompt,
                response_schema=HintResult,
            )
            hint_content = result.hint.strip()
        except (AIServiceError, AIValidationError, Exception) as exc:
            logger.warning("Hint generation failed via AI (%s). Returning friendly retry message.", exc)
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="The hint coach is momentarily busy. Please try again in a minute.",
            )

    # 7. Persist PracticeAttempt
    attempt = PracticeAttempt(
        user_id=user_id,
        plan_step_id=step_id,
        problem_index=payload.problem_index,
        attempt_text=cleaned_attempt,
        hint_level_used=payload.level,
        hint_text=hint_content,
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)

    new_today_count = today_count + 1
    remaining = max(0, settings.MAX_HINTS_PER_USER_PER_DAY - new_today_count)

    return HintResponse(
        id=attempt.id,
        plan_step_id=step_id,
        problem_index=payload.problem_index,
        hint_level_used=payload.level,
        hint_text=hint_content,
        hints_used_today=new_today_count,
        remaining_today=remaining,
        created_at=attempt.created_at,
    )


def get_step_hints(db: Session, user_id: int, step_id: int) -> list[PracticeAttempt]:
    """Retrieves all unlocked practice attempts for a student's step."""
    stmt = (
        select(PlanStep)
        .join(Plan, PlanStep.plan_id == Plan.id)
        .where(PlanStep.id == step_id, Plan.user_id == user_id)
    )
    step = db.execute(stmt).scalar_one_or_none()
    if not step:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plan step not found or does not belong to you.",
        )

    attempts_stmt = (
        select(PracticeAttempt)
        .where(
            PracticeAttempt.user_id == user_id,
            PracticeAttempt.plan_step_id == step_id,
        )
        .order_by(PracticeAttempt.problem_index.asc(), PracticeAttempt.hint_level_used.asc())
    )
    return list(db.execute(attempts_stmt).scalars().all())
