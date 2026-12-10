import logging
import os
import re
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.ai.base import BaseAIClient, AIServiceError, AIValidationError
from app.ai.gemini_client import GeminiClient
from app.ai.mock_generator import generate_mock_plan
from app.ai.template_generator import generate_template_plan, _build_checkpoint_schedule
from app.config import settings
from app.models.plan import Plan, PlanStep
from app.models.profile import Profile
from app.models.user import User
from app.models.diagnostic_test import DiagnosticTest
from app.models.domain import Skill

logger = logging.getLogger("opportunity.ai.plan_service")
from app.prompts.plan_prompt import (
    PLAN_PROMPT_VERSION,
    PLAN_SYSTEM_PROMPT,
    ROADMAP_PROMPT_VERSION,
    build_plan_user_prompt,
)
from app.schemas.plan import (
    CheckpointScheduleItem,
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

def validate_plan_result(
    plan: PlanResult,
    profile_data: dict,
    domain_core_skills: list[str] | None = None,
) -> tuple[bool, str]:
    """Plain-code validation of generated PlanResult for Phase 4:
    1. Schema validity:
       - Roles: contains at least 1 valid role evaluation.
       - Skill gaps: missing_skills is non-empty.
       - Projects: exactly 3 distinctive projects.
    2. Duration and Phase Architecture:
       - 3-Month track: exactly 4 sequential phases.
       - 6-Month track: exactly 9 sequential phases.
       - Each phase must have at least 2 steps.
    3. Domain Core Concept Coverage:
       - If domain_core_skills provided, the plan must mention core concepts.
    4. Guardrails:
       - No external URLs, website links, or course platform names (Coursera, Udemy, etc.).
       - No job guarantees or salary claims (LPA, 100% placement, guaranteed job).
    """
    if not isinstance(plan, PlanResult):
        return False, "Plan result is not a valid PlanResult instance"

    # 1. Schema checks
    if len(plan.roles_analysis.roles) < 1:
        return False, "Roles analysis must contain at least one domain evaluation"

    for r in plan.roles_analysis.roles:
        if r.fit_level not in ("low", "medium", "high"):
            return False, f"Invalid fit level: '{r.fit_level}'"
        if not r.role_name or len(r.role_name.strip()) < 2:
            return False, f"Invalid domain role name: '{r.role_name}'"

    if len(plan.skill_gaps.missing_skills) < 1:
        return False, "Missing skills list cannot be empty"

    if len(plan.projects.projects) != 3:
        return False, f"Expected exactly 3 projects, got {len(plan.projects.projects)}"

    if plan.roadmap_pattern not in ("pattern_1", "pattern_2"):
        return False, f"Invalid roadmap pattern: '{plan.roadmap_pattern}', must be 'pattern_1' or 'pattern_2'"

    # 2. Duration & Phase Check (Calibrated to 20-day checkpoints: 3m=4, 4m=6, 5m=7, 6m=9, 7m=10, 8m=12)
    duration_months = profile_data.get("duration_months") or 5
    phase_mapping = {3: 4, 4: 6, 5: 7, 6: 9, 7: 10, 8: 12}
    expected_phases = phase_mapping.get(duration_months, max(4, round((duration_months * 30) / 20)))

    if len(plan.roadmap.phases) != expected_phases:
        return False, (
            f"Expected exactly {expected_phases} phases for a {duration_months}-month roadmap, "
            f"got {len(plan.roadmap.phases)}"
        )

    for idx, phase in enumerate(plan.roadmap.phases, start=1):
        if len(phase.steps) < 2:
            return False, f"Phase {idx} ('{phase.name}') must contain at least 2 steps, got {len(phase.steps)}"
        for step in phase.steps:
            if not step.title or len(step.title.strip()) < 3:
                return False, f"Invalid step title in phase '{phase.name}'"
            if step.estimated_hours < 1:
                return False, f"Step '{step.title}' estimated_hours must be at least 1"

    # 3. Domain Core Concepts Coverage (from domain data)
    plan_text = plan.model_dump_json().lower()
    if domain_core_skills and len(domain_core_skills) > 0:
        matched_skills = [s for s in domain_core_skills if s.lower() in plan_text]
        min_required_match = min(2, len(domain_core_skills))
        if len(matched_skills) < min_required_match:
            return False, (
                f"Plan fails core concept coverage: expected concepts from {domain_core_skills}, "
                f"only matched: {matched_skills}"
            )

    # 4. Disallowed URLs / course links check
    url_pattern = re.compile(
        r"https?://|www\.[a-zA-Z0-9-]+\.[a-zA-Z]{2,}|[a-zA-Z0-9-]+\.(?:com|org|io|net|edu|dev)/|"
        r"\b(?:coursera|udemy|edx|youtube\.com|youtu\.be)\b",
        re.IGNORECASE,
    )
    url_match = url_pattern.search(plan_text)
    if url_match:
        return False, f"Plan contains disallowed external link or course mention: '{url_match.group(0)}'"

    # 5. Disallowed salary / job guarantee claims
    claims_pattern = re.compile(
        r"\b(?:\d+\s*lpa|100%\s*placement|guaranteed\s*job|placement\s*guarantee|salary\s*guarantee|package\s*of\s*\d+)\b",
        re.IGNORECASE,
    )
    claim_match = claims_pattern.search(plan_text)
    if claim_match:
        return False, f"Plan contains disallowed salary or job guarantee claim: '{claim_match.group(0)}'"

    return True, ""


# --- Generation Functions ---

def is_mock_mode_active() -> bool:
    """Checks whether AI_MOCK_MODE is enabled via settings, OS environment, or backend/.env."""
    if getattr(settings, "AI_MOCK_MODE", False):
        return True

    env_val = os.getenv("AI_MOCK_MODE", "").strip().lower()
    if env_val in ("true", "1", "yes", "on"):
        return True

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
    domain_core_skills: list[str] | None = None,
) -> PlanResult:
    """Generates a complete career plan with a SINGLE AI call to respect free-tier rate limits.

    1. Checks AI_MOCK_MODE (returns mock PlanResult if enabled).
    2. Builds duration-based user prompt and invokes Gemini once with response_schema=PlanResult.
    3. Validates response in plain code: schema validity, duration phases, core concepts, no URLs.
    4. Retries once if validation fails.
    5. Fallback cleanly to duration-based template generator if permanent failure.
    """
    profile_data = _extract_profile_dict(profile)
    target_role = profile_data.get("target_role", "Python Developer")

    if is_mock_mode_active() and ai_client is None:
        logger.warning(
            "AI_MOCK_MODE is ENABLED! Generating realistic mock plan for '%s' without calling Gemini.",
            target_role,
        )
        return generate_mock_plan(profile_data)

    client = ai_client or GeminiClient()
    user_prompt = build_plan_user_prompt(profile_data)

    start_time = time.perf_counter()
    max_validation_attempts = 2

    for attempt in range(max_validation_attempts):
        plan = client.generate_structured(
            system_prompt=PLAN_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_schema=PlanResult,
        )

        is_valid, reason = validate_plan_result(plan, profile_data, domain_core_skills)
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
    target_role: str = "Python Developer",
    ai_client: BaseAIClient | None = None,
) -> SkillGapsAnalysis:
    """Analyzes strengths, missing skills, and partial skills via plan generation."""
    return generate_plan(profile, ai_client=ai_client).skill_gaps


def generate_roadmap(
    profile: Any,
    skill_gaps: Any = None,
    ai_client: BaseAIClient | None = None,
    db: Session | None = None,
) -> Roadmap:
    """Generates the learning roadmap via plain-code assembly from curriculum by level and duration."""
    from app.services.curriculum_assembly_service import assemble_curriculum_roadmap
    profile_dict = _extract_profile_dict(profile)
    target_role = profile_dict.get("target_role", "Python Developer")
    starting_level = profile_dict.get("starting_level", "beginner")
    duration_months = profile_dict.get("duration_months", 6)
    domain_id = profile_dict.get("domain_id")

    if db is not None:
        return assemble_curriculum_roadmap(
            db=db,
            domain_id=domain_id,
            domain_name=target_role,
            starting_level=starting_level,
            duration_months=duration_months,
            allow_draft=settings.ALLOW_DRAFT_CONTENT,
        )
    else:
        from app.database import SessionLocal
        with SessionLocal() as session:
            return assemble_curriculum_roadmap(
                db=session,
                domain_id=domain_id,
                domain_name=target_role,
                starting_level=starting_level,
                duration_months=duration_months,
                allow_draft=settings.ALLOW_DRAFT_CONTENT,
            )


def suggest_projects(
    profile: Any,
    target_role: str = "Python Developer",
    gaps: Any = None,
    ai_client: BaseAIClient | None = None,
) -> ProjectSuggestions:
    """Suggests 3 distinctive, non-trivial, resume-worthy projects via plan generation."""
    return generate_plan(profile, ai_client=ai_client).projects


# --- Database Persistence & Step Tracking ---

def get_next_checkpoint(plan: Plan) -> CheckpointScheduleItem | None:
    """Calculates the upcoming 20-day checkpoint based on elapsed days since plan creation."""
    schedule = getattr(plan, "checkpoint_schedule", None) or []
    if not schedule:
        return None

    now = datetime.now(timezone.utc)
    created_at = plan.created_at
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)
    elapsed_days = max(0, (now - created_at).days)

    for item in schedule:
        item_dict = item if isinstance(item, dict) else item.model_dump()
        day_num = item_dict.get("day_number", 20)
        if day_num >= elapsed_days:
            return CheckpointScheduleItem(**item_dict)

    # If all scheduled days have passed, return the final checkpoint
    last = schedule[-1]
    last_dict = last if isinstance(last, dict) else last.model_dump()
    return CheckpointScheduleItem(**last_dict)


def save_plan(
    db: Session,
    user_id: int,
    target_role: str,
    plan_result: PlanResult,
    duration_months: int = 5,
    roadmap_pattern: str = "pattern_2",
    starting_level: str = "beginner",
    prompt_version: str = PLAN_PROMPT_VERSION,
    source: str = "ai",
) -> Plan:
    """Persists a generated Plan and unpacks its Roadmap phases into individual PlanStep rows."""
    plan_result.roadmap_pattern = roadmap_pattern
    raw_schedule = getattr(plan_result, "checkpoint_schedule", []) or []
    checkpoint_dicts = [
        item.model_dump() if hasattr(item, "model_dump") else item
        for item in raw_schedule
    ]

    plan = Plan(
        user_id=user_id,
        target_role=target_role,
        duration_months=duration_months,
        roadmap_pattern=roadmap_pattern,
        starting_level=starting_level,
        checkpoint_schedule=checkpoint_dicts,
        result_json=plan_result.model_dump(),
        prompt_version=prompt_version,
        source=source,
    )
    db.add(plan)
    db.flush()  # Populates plan.id

    order_index = 1
    for p_idx, phase in enumerate(plan_result.roadmap.phases, start=1):
        ckpt_index = phase.checkpoint_index or p_idx
        for step in phase.steps:
            plan_step = PlanStep(
                plan_id=plan.id,
                phase_name=phase.name,
                checkpoint_index=ckpt_index,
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
    hydrate_plan_steps(plan)
    return plan


def generate_and_save_plan(
    db: Session,
    user: User,
    profile: Profile,
    ai_client: BaseAIClient | None = None,
) -> Plan:
    """Executes duration-based plan generation calibrated with diagnostic test scores."""
    # 1. Fetch latest completed DiagnosticTest for this user and domain
    diag_stmt = (
        select(DiagnosticTest)
        .where(
            DiagnosticTest.user_id == user.id,
            DiagnosticTest.domain_id == profile.domain_id,
            DiagnosticTest.is_completed == True,
        )
        .order_by(DiagnosticTest.completed_at.desc())
    )
    diag = db.execute(diag_stmt).scalars().first()

    from app.services.profile_service import (
        compute_semester_planning_metrics,
        get_profile_academic_context,
    )

    acad_ctx = get_profile_academic_context(db, user.id)
    sem_metrics = compute_semester_planning_metrics(
        course=profile.course,
        degree_duration_years=profile.degree_duration_years,
        current_semester=profile.current_semester,
        hours_per_week=profile.hours_per_week,
        usable_weeks_per_semester=acad_ctx["usable_weeks_per_semester"],
    )

    onboarding_starting = (
        acad_ctx["starting_knowledge"].lower()
        if acad_ctx["starting_knowledge"]
        else "beginner"
    )
    starting_level = diag.starting_level if diag else onboarding_starting
    diagnostic_score = diag.percentage if diag else None
    skill_scores = diag.skill_scores if diag else {}

    strengths = []
    weak_areas = []
    if isinstance(skill_scores, dict):
        for s, d in skill_scores.items():
            if isinstance(d, dict):
                total = d.get("total", 0)
                correct = d.get("correct", 0)
                pct = (correct / total) if total > 0 else 0
                if total >= 3 and pct >= 0.75:
                    strengths.append(s)
                elif total > 0 and pct < 0.50:
                    weak_areas.append(s)
            elif isinstance(d, (int, float)):
                pct = d / 100.0 if d > 1.0 else d
                if pct >= 0.75:
                    strengths.append(s)
                elif pct < 0.50:
                    weak_areas.append(s)

    roadmap_pattern = "pattern_1" if (diagnostic_score is not None and diagnostic_score >= 50.0) else "pattern_2"

    from app.ai.template_generator import get_domain_track_spec
    track_spec = get_domain_track_spec(profile.target_role or "Web Developer", roadmap_pattern)

    if diagnostic_score is not None:
        duration_months = track_spec["duration_months"]
        profile.duration_months = duration_months
    else:
        duration_months = profile.duration_months or track_spec["duration_months"]

    # 2. Fetch domain core skills for validation
    core_skills: list[str] = []
    if profile.domain_id:
        skills_db = (
            db.execute(
                select(Skill).where(Skill.domain_id == profile.domain_id, Skill.is_core == True)
            )
            .scalars()
            .all()
        )
        core_skills = [s.name for s in skills_db]

    profile_dict = _extract_profile_dict(profile)
    profile_dict.update({
        "duration_months": duration_months,
        "roadmap_pattern": roadmap_pattern,
        "starting_level": starting_level,
        "starting_knowledge": acad_ctx["starting_knowledge"],
        "current_semester": profile.current_semester,
        "degree_duration_years": sem_metrics["degree_duration_years"],
        "total_semesters": sem_metrics["total_semesters"],
        "remaining_semesters": sem_metrics["remaining_semesters"],
        "usable_weeks_per_semester": sem_metrics["usable_weeks_per_semester"],
        "available_study_hours_per_semester": sem_metrics["available_study_hours_per_semester"],
        "diagnostic_score": diagnostic_score,
        "skill_scores": skill_scores,
        "strengths": strengths,
        "weak_areas": weak_areas,
    })

    source = "ai"
    try:
        plan_result = generate_plan(
            profile=profile_dict,
            ai_client=ai_client,
            domain_core_skills=core_skills,
        )
    except (AIServiceError, AIValidationError, Exception) as exc:
        logger.warning(
            "AI generation failed for user %s (%s). Falling back cleanly to curated template plan.",
            user.id,
            exc,
        )
        plan_result = generate_template_plan(profile_dict)
        source = "template"

    # Ensure roadmap_pattern and checkpoint schedule are populated
    plan_result.roadmap_pattern = roadmap_pattern
    if not plan_result.checkpoint_schedule:
        now = datetime.now(timezone.utc)
        schedule = _build_checkpoint_schedule(plan_result.roadmap.phases, duration_months, now)
        plan_result.checkpoint_schedule = schedule

    plan = save_plan(
        db=db,
        user_id=user.id,
        target_role=profile.target_role,
        plan_result=plan_result,
        duration_months=duration_months,
        roadmap_pattern=roadmap_pattern,
        starting_level=starting_level,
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


def hydrate_plan_steps(plan: Plan | None) -> None:
    """Enriches PlanStep instances with key_topics, practice_tasks, theory_question,
    theory_answer, coding_problem, and verification_check from plan.result_json."""
    if not plan or not plan.result_json:
        return

    rj_steps_map: dict[tuple[str, str], dict] = {}
    rj_steps_list: list[dict] = []

    for ph in plan.result_json.get("roadmap", {}).get("phases", []):
        phase_name = ph.get("name", "")
        for st in ph.get("steps", []):
            rj_steps_list.append(st)
            title = st.get("title", "")
            rj_steps_map[(phase_name, title)] = st
            rj_steps_map[("", title)] = st

    for idx, step in enumerate(plan.steps):
        rj_step = rj_steps_map.get((step.phase_name, step.title))
        if not rj_step and idx < len(rj_steps_list):
            rj_step = rj_steps_list[idx]

        if rj_step:
            step.key_topics = rj_step.get("key_topics") or []
            step.practice_tasks = rj_step.get("practice_tasks") or []
            step.verification_check = rj_step.get("verification_check")
            step.theory_question = rj_step.get("theory_question")
            step.theory_answer = rj_step.get("theory_answer")
            step.coding_problem = rj_step.get("coding_problem")


def hydrate_single_step(step: PlanStep | None, plan: Plan | None) -> None:
    """Enriches a single PlanStep instance from its parent Plan's result_json."""
    if not step or not plan or not plan.result_json:
        return
    for ph in plan.result_json.get("roadmap", {}).get("phases", []):
        for st in ph.get("steps", []):
            if st.get("title") == step.title or (
                ph.get("name") == step.phase_name and st.get("title") == step.title
            ):
                step.key_topics = st.get("key_topics") or []
                step.practice_tasks = st.get("practice_tasks") or []
                step.verification_check = st.get("verification_check")
                step.theory_question = st.get("theory_question")
                step.theory_answer = st.get("theory_answer")
                step.coding_problem = st.get("coding_problem")
                return


def get_plan_by_id(db: Session, plan_id: int, user_id: int) -> Plan | None:
    """Retrieves a specific plan by ID, strictly enforcing that it belongs to user_id."""
    stmt = (
        select(Plan)
        .options(selectinload(Plan.steps))
        .where(Plan.id == plan_id, Plan.user_id == user_id)
    )
    plan = db.execute(stmt).scalar_one_or_none()
    if plan:
        from app.services.curriculum_assembly_service import migrate_legacy_plan
        migrate_legacy_plan(plan, db=db)
        hydrate_plan_steps(plan)
    return plan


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

    # Synchronize curriculum day progress with plan step completion
    try:
        from app.services.curriculum_service import sync_plan_steps_to_curriculum
        sync_plan_steps_to_curriculum(db, user_id, step.plan_id)
    except Exception as e:
        logger.warning(f"Failed to sync plan steps to curriculum: {e}")

    # Hydrate step from parent plan
    parent_plan = db.execute(select(Plan).where(Plan.id == step.plan_id)).scalar_one_or_none()
    if parent_plan:
        hydrate_single_step(step, parent_plan)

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
