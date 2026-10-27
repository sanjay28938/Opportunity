import logging
import os
from pathlib import Path
from datetime import datetime, timezone
from typing import Any
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.ai.base import BaseAIClient
from app.ai.gemini_client import GeminiClient
from app.ai.mock_generator import generate_mock_plan
from app.config import settings
from app.models.plan import Plan, PlanStep
from app.models.profile import Profile
from app.models.user import User

logger = logging.getLogger("opportunity.ai.plan_service")
from app.prompts.projects_prompt import (
    PROJECTS_PROMPT_VERSION,
    PROJECTS_SYSTEM_PROMPT,
    build_projects_user_prompt,
)
from app.prompts.roadmap_prompt import (
    ROADMAP_PROMPT_VERSION,
    ROADMAP_SYSTEM_PROMPT,
    build_roadmap_user_prompt,
)
from app.prompts.roles_prompt import (
    ROLES_PROMPT_VERSION,
    ROLES_SYSTEM_PROMPT,
    build_roles_user_prompt,
)
from app.prompts.skill_gaps_prompt import (
    SKILL_GAPS_PROMPT_VERSION,
    SKILL_GAPS_SYSTEM_PROMPT,
    build_skill_gaps_user_prompt,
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


# --- Individual AI Generation Functions ---

def analyze_roles(
    profile: Any,
    ai_client: BaseAIClient | None = None,
) -> RolesAnalysis:
    """Evaluates qualitative fit for both supported roles."""
    client = ai_client or GeminiClient()
    profile_data = _extract_profile_dict(profile)
    prompt = build_roles_user_prompt(profile_data)
    return client.generate_structured(
        system_prompt=ROLES_SYSTEM_PROMPT,
        user_prompt=prompt,
        response_schema=RolesAnalysis,
    )


def find_skill_gaps(
    profile: Any,
    target_role: str,
    ai_client: BaseAIClient | None = None,
) -> SkillGapsAnalysis:
    """Analyzes strengths, missing skills, and partial skills for target role."""
    client = ai_client or GeminiClient()
    profile_data = _extract_profile_dict(profile)
    prompt = build_skill_gaps_user_prompt(profile_data, target_role)
    return client.generate_structured(
        system_prompt=SKILL_GAPS_SYSTEM_PROMPT,
        user_prompt=prompt,
        response_schema=SkillGapsAnalysis,
    )


def generate_roadmap(
    profile: Any,
    skill_gaps: Any = None,
    ai_client: BaseAIClient | None = None,
) -> Roadmap:
    """Generates the week-by-week learning roadmap."""
    client = ai_client or GeminiClient()
    profile_data = _extract_profile_dict(profile)
    gaps_dict = _normalize_dict(skill_gaps) if skill_gaps else None
    prompt = build_roadmap_user_prompt(profile_data, gaps_dict)
    return client.generate_structured(
        system_prompt=ROADMAP_SYSTEM_PROMPT,
        user_prompt=prompt,
        response_schema=Roadmap,
    )


def suggest_projects(
    profile: Any,
    target_role: str,
    gaps: Any,
    ai_client: BaseAIClient | None = None,
) -> ProjectSuggestions:
    """Suggests 3 distinctive, non-trivial, resume-worthy projects."""
    client = ai_client or GeminiClient()
    profile_data = _extract_profile_dict(profile)
    gaps_dict = _normalize_dict(gaps)
    prompt = build_projects_user_prompt(profile_data, target_role, gaps_dict)
    return client.generate_structured(
        system_prompt=PROJECTS_SYSTEM_PROMPT,
        user_prompt=prompt,
        response_schema=ProjectSuggestions,
    )


def is_mock_mode_active() -> bool:
    """Checks whether AI_MOCK_MODE is enabled via settings, OS environment, or backend/.env."""
    if getattr(settings, "AI_MOCK_MODE", False):
        return True

    # 1. Check OS environment variable
    env_val = os.getenv("AI_MOCK_MODE", "").strip().lower()
    if env_val in ("true", "1", "yes", "on"):
        return True

    # 2. Check backend/.env dynamically (in case uvicorn process was running before .env was saved)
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
    """Runs all 4 AI generation steps sequentially to respect rate limits:

    1. analyze_roles
    2. find_skill_gaps
    3. generate_roadmap (incorporating gaps)
    4. suggest_projects

    When AI_MOCK_MODE is active and no explicit ai_client is supplied,
    bypasses Gemini and returns a tailored mock PlanResult using student profile data.
    """
    profile_data = _extract_profile_dict(profile)
    target_role = profile_data.get("target_role", "Web Developer")

    if is_mock_mode_active() and ai_client is None:
        logger.warning(
            "AI_MOCK_MODE is ENABLED! Generating realistic mock plan for '%s' without calling Gemini.",
            target_role,
        )
        return generate_mock_plan(profile_data)

    roles = analyze_roles(profile_data, ai_client=ai_client)
    gaps = find_skill_gaps(profile_data, target_role, ai_client=ai_client)
    roadmap = generate_roadmap(profile_data, skill_gaps=gaps, ai_client=ai_client)
    projects = suggest_projects(profile_data, target_role, gaps=gaps, ai_client=ai_client)

    return PlanResult(
        roles_analysis=roles,
        skill_gaps=gaps,
        roadmap=roadmap,
        projects=projects,
    )


# --- Database Persistence & Step Tracking ---

def save_plan(
    db: Session,
    user_id: int,
    target_role: str,
    plan_result: PlanResult,
    prompt_version: str = "v1",
) -> Plan:
    """Persists a generated Plan and unpacks its Roadmap phases into individual PlanStep rows."""
    plan = Plan(
        user_id=user_id,
        target_role=target_role,
        result_json=plan_result.model_dump(),
        prompt_version=prompt_version,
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
    """Executes full plan generation and stores the plan and steps in the database."""
    plan_result = generate_plan(profile, ai_client=ai_client)
    plan = save_plan(
        db=db,
        user_id=user.id,
        target_role=profile.target_role,
        plan_result=plan_result,
        prompt_version=ROADMAP_PROMPT_VERSION,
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
