import logging
import os
from pathlib import Path
from datetime import datetime, timezone
from typing import Any
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.ai.base import BaseAIClient, AIServiceError, AIValidationError
from app.ai.gemini_client import GeminiClient
from app.ai.mock_generator import generate_mock_plan
from app.ai.template_generator import generate_template_plan
from app.config import settings
from app.models.plan import Plan, PlanStep
from app.models.profile import Profile
from app.models.user import User

import re
import time

logger = logging.getLogger("opportunity.ai.plan_service")
from app.prompts.plan_prompt import (
    PLAN_PROMPT_VERSION,
    PLAN_SYSTEM_PROMPT,
    ROADMAP_PROMPT_VERSION,
    build_plan_user_prompt,
)
from app.schemas.plan import (
    PlanResult,
    ProjectSuggestions,
    Roadmap,
    RolesAnalysis,
    SkillGapsAnalysis,
)


def _extract_profile_dict(profile: Any) -> dict:
    """Normalizes an ORM model, Pydantic schema, or dict into a standard dictionary."""
    if isinstance(profile, dict):
        return profile
    if hasattr(profile, "model_dump"):
        return profile.model_dump()
    if hasattr(profile, "__dict__"):
        return {k: v for k, v in profile.__dict__.items() if not k.startswith("_")}
    raise ValueError(f"Unsupported profile object type: {type(profile)}")


def _normalize_dict(obj: Any) -> dict:
    """Helper to convert Pydantic models or dicts to dictionary."""
    if isinstance(obj, dict):
        return obj
    if hasattr(obj, "model_dump"):
        return obj.model_dump()
    return {}


# --- Plain-Code Validation ---

def validate_plan_result(plan: PlanResult, profile_data: dict) -> tuple[bool, str]:
    """Plain-code validation of generated PlanResult:
    1. Schema validity:
       - Roles: exactly 2 roles ('Web Developer' and 'Data/AI Beginner') with valid qualitative fit_level.
       - Skill gaps: missing_skills is non-empty.
       - Roadmap: total_weeks >= 1, at least 1 phase, and steps in each phase.
       - Projects: exactly 3 distinctive projects.
    2. Step hours fit available time:
       - total step hours should be about 70 to 90 percent of (hours_per_week * total_weeks).
       - We validate that total_step_hours > 0 and within reasonable bounds (40% to 115% of available hours).
    3. No URLs, domain links, or platform course names in text.
    """
    if not isinstance(plan, PlanResult):
        return False, "Plan result is not a valid PlanResult instance"

    # 1. Schema checks
    if len(plan.roles_analysis.roles) != 2:
        return False, f"Expected 2 role evaluations, got {len(plan.roles_analysis.roles)}"

    role_names = {r.role_name for r in plan.roles_analysis.roles}
    if not {"Web Developer", "Data/AI Beginner"}.issubset(role_names):
        return False, f"Roles must cover 'Web Developer' and 'Data/AI Beginner', got {role_names}"

    for r in plan.roles_analysis.roles:
        if r.fit_level not in ("low", "medium", "high"):
            return False, f"Invalid fit level: '{r.fit_level}'"

    if len(plan.skill_gaps.missing_skills) < 1:
        return False, "Missing skills list cannot be empty"

    if len(plan.roadmap.phases) < 1 or plan.roadmap.total_weeks < 1:
        return False, "Roadmap must contain at least 1 phase and positive total_weeks"

    for phase in plan.roadmap.phases:
        if len(phase.steps) < 1:
            return False, f"Phase '{phase.name}' has no steps"

    if len(plan.projects.projects) != 3:
        return False, f"Expected exactly 3 projects, got {len(plan.projects.projects)}"

    # 2. Step hours vs available time pacing check
    hours_per_week = profile_data.get("hours_per_week") or 15
    total_weeks = plan.roadmap.total_weeks
    total_available_hours = hours_per_week * total_weeks

    total_step_hours = sum(
        step.estimated_hours
        for phase in plan.roadmap.phases
        for step in phase.steps
    )

    if total_step_hours <= 0:
        return False, "Total step hours must be greater than zero"

    min_hours = total_available_hours * 0.40
    max_hours = total_available_hours * 1.15
    if not (min_hours <= total_step_hours <= max_hours):
        return False, (
            f"Total step hours ({total_step_hours}h) does not fit available time budget "
            f"({total_available_hours}h for {total_weeks} weeks at {hours_per_week}h/week). "
            f"Expected between {min_hours:.0f}h and {max_hours:.0f}h."
        )

    # 3. Disallowed URLs / course links check
    plan_text = plan.model_dump_json()
    url_pattern = re.compile(
        r"https?://|www\.[a-zA-Z0-9-]+\.[a-zA-Z]{2,}|[a-zA-Z0-9-]+\.(?:com|org|io|net|edu|dev)/|"
        r"\b(?:coursera|udemy|edx|youtube\.com|youtu\.be)\b",
        re.IGNORECASE,
    )
    url_match = url_pattern.search(plan_text)
    if url_match:
        return False, f"Plan contains disallowed external link or course mention: '{url_match.group(0)}'"

    return True, ""


# --- Generation Functions ---

def is_mock_mode_active() -> bool:
    """Checks whether AI_MOCK_MODE is enabled via settings, OS environment, or backend/.env."""
    if getattr(settings, "AI_MOCK_MODE", False):
        return True

    # 1. Check OS environment variable
    env_val = os.getenv("AI_MOCK_MODE", "").strip().lower()
    if env_val in ("true", "1", "yes", "on"):
        return True

    # 2. Check backend/.env dynamically (in case uvicorn process was running before .env was saved)
    # Skip during automated pytest test execution so tests remain completely isolated
    if "PYTEST_CURRENT_TEST" not in os.environ:
        backend_env = Path(__file__).resolve().parent.parent.parent / ".env"
        if backend_env.is_file():
            try:
                for line in backend_env.read_text(encoding="utf-8", errors="ignore").splitlines():
                    line = line.strip()
                    if line.startswith("#") or not line:
                        continue
                    if "=" in line:
                        k, v = line.split("=", 1)
                        if k.strip().upper() == "AI_MOCK_MODE":
                            clean_v = v.strip().strip("'\"").lower()
                            return clean_v in ("true", "1", "yes", "on")
            except Exception:
                pass

    return False


def generate_plan(
    profile: Any,
    ai_client: BaseAIClient | None = None,
) -> PlanResult:
    """Generates a complete career plan with a SINGLE AI call to respect free-tier rate limits.

    1. Checks AI_MOCK_MODE (returns mock PlanResult if enabled).
    2. Builds unified user prompt and invokes Gemini once with response_schema=PlanResult.
    3. Validates response in plain code: schema validity, step hours vs time budget, and no URLs.
    4. Retries once if validation fails.
    5. Logs token usage and latency (privacy-safe: no keys, no personal data).
    """
    profile_data = _extract_profile_dict(profile)
    target_role = profile_data.get("target_role", "Web Developer")

    if is_mock_mode_active() and ai_client is None:
        logger.warning(
            "AI_MOCK_MODE is ENABLED! Generating realistic mock plan for '%s' without calling Gemini.",
            target_role,
        )
        return generate_mock_plan(profile_data)

    client = ai_client or GeminiClient()
    user_prompt = build_plan_user_prompt(profile_data)

    start_time = time.perf_counter()
    max_validation_attempts = 2  # Initial attempt + 1 retry on validation failure

    for attempt in range(max_validation_attempts):
        plan = client.generate_structured(
            system_prompt=PLAN_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_schema=PlanResult,
        )

        is_valid, reason = validate_plan_result(plan, profile_data)
        if is_valid:
            latency = round(time.perf_counter() - start_time, 3)
            token_usage = getattr(client, "last_token_usage", {}) or {}
            prompt_tokens = token_usage.get("prompt_tokens")
            candidate_tokens = token_usage.get("candidate_tokens")
            total_tokens = token_usage.get("total_tokens")

            logger.info(
                "Plan generation completed in %.2fs (attempt=%d, prompt_tokens=%s, candidate_tokens=%s, total_tokens=%s)",
                latency,
                attempt + 1,
                prompt_tokens,
                candidate_tokens,
                total_tokens,
            )
            return plan

        if attempt < max_validation_attempts - 1:
            logger.warning(
                "Plan validation failed on attempt %d/%d (%s). Retrying AI generation once...",
                attempt + 1,
                max_validation_attempts,
                reason,
            )
        else:
            logger.error(
                "Plan validation failed permanently on attempt %d/%d (%s). Triggering fallback.",
                attempt + 1,
                max_validation_attempts,
                reason,
            )
            raise AIValidationError(f"Plan validation failed after retry: {reason}")

    raise AIValidationError("Plan generation failed validation.")


def analyze_roles(
    profile: Any,
    ai_client: BaseAIClient | None = None,
) -> RolesAnalysis:
    """Evaluates qualitative fit for both supported roles via plan generation."""
    return generate_plan(profile, ai_client=ai_client).roles_analysis


def find_skill_gaps(
    profile: Any,
    target_role: str = "Web Developer",
    ai_client: BaseAIClient | None = None,
) -> SkillGapsAnalysis:
    """Analyzes strengths, missing skills, and partial skills via plan generation."""
    return generate_plan(profile, ai_client=ai_client).skill_gaps


def generate_roadmap(
    profile: Any,
    skill_gaps: Any = None,
    ai_client: BaseAIClient | None = None,
) -> Roadmap:
    """Generates the week-by-week learning roadmap via plan generation."""
    return generate_plan(profile, ai_client=ai_client).roadmap


def suggest_projects(
    profile: Any,
    target_role: str = "Web Developer",
    gaps: Any = None,
    ai_client: BaseAIClient | None = None,
) -> ProjectSuggestions:
    """Suggests 3 distinctive, non-trivial, resume-worthy projects via plan generation."""
    return generate_plan(profile, ai_client=ai_client).projects


# --- Database Persistence & Step Tracking ---

def save_plan(
    db: Session,
    user_id: int,
    target_role: str,
    plan_result: PlanResult,
    prompt_version: str = PLAN_PROMPT_VERSION,
    source: str = "ai",
) -> Plan:
    """Persists a generated Plan and unpacks its Roadmap phases into individual PlanStep rows."""
    plan = Plan(
        user_id=user_id,
        target_role=target_role,
        result_json=plan_result.model_dump(),
        prompt_version=prompt_version,
        source=source,
    )
    db.add(plan)
    db.flush()  # Populates plan.id

    order_index = 1
    for phase in plan_result.roadmap.phases:
        for step in phase.steps:
            plan_step = PlanStep(
                plan_id=plan.id,
                phase_name=phase.name,
                title=step.title,
                description=step.description,
                estimated_hours=step.estimated_hours,
                step_type=step.type,
                order_index=order_index,
                is_done=False,
                completed_at=None,
            )
            db.add(plan_step)
            order_index += 1

    db.commit()
    db.refresh(plan)
    return plan


def generate_and_save_plan(
    db: Session,
    user: User,
    profile: Profile,
    ai_client: BaseAIClient | None = None,
) -> Plan:
    """Executes full plan generation and stores the plan and steps in the database.

    If AI service fails (429, 503, 504, timeout or validation error), falls back cleanly
    to a curated, deterministically personalized template plan, saving with source='template'.
    """
    source = "ai"
    try:
        plan_result = generate_plan(profile, ai_client=ai_client)
    except (AIServiceError, AIValidationError, Exception) as exc:
        logger.warning(
            "AI generation failed for user %s (%s). Falling back cleanly to curated template plan.",
            user.id,
            exc,
        )
        plan_result = generate_template_plan(profile)
        source = "template"

    plan = save_plan(
        db=db,
        user_id=user.id,
        target_role=profile.target_role,
        plan_result=plan_result,
        prompt_version=PLAN_PROMPT_VERSION,
        source=source,
    )
    return plan


def get_user_plans(db: Session, user_id: int) -> list[Plan]:
    """Retrieves all plans belonging to a student, ordered newest first."""
    stmt = (
        select(Plan)
        .options(selectinload(Plan.steps))
        .where(Plan.user_id == user_id)
        .order_by(Plan.created_at.desc())
    )
    return list(db.execute(stmt).scalars().all())


def get_plan_by_id(db: Session, plan_id: int, user_id: int) -> Plan | None:
    """Retrieves a specific plan by ID, strictly enforcing that it belongs to user_id."""
    stmt = (
        select(Plan)
        .options(selectinload(Plan.steps))
        .where(Plan.id == plan_id, Plan.user_id == user_id)
    )
    return db.execute(stmt).scalar_one_or_none()


def toggle_plan_step(db: Session, step_id: int, user_id: int) -> PlanStep | None:
    """Toggles the is_done status of a PlanStep, strictly verifying ownership through Plan.user_id."""
    stmt = (
        select(PlanStep)
        .join(Plan, PlanStep.plan_id == Plan.id)
        .where(PlanStep.id == step_id, Plan.user_id == user_id)
    )
    step = db.execute(stmt).scalar_one_or_none()
    if not step:
        return None

    step.is_done = not step.is_done
    step.completed_at = datetime.now(timezone.utc) if step.is_done else None

    db.commit()
    db.refresh(step)
    return step


def count_today_plans_for_user(db: Session, user_id: int) -> int:
    """Counts the number of plans generated by a user today (UTC)."""
    start_of_today = datetime.now(timezone.utc).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    stmt = select(func.count(Plan.id)).where(
        Plan.user_id == user_id,
        Plan.created_at >= start_of_today,
    )
    return db.execute(stmt).scalar() or 0
