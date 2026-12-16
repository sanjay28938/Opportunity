import logging
from datetime import datetime, timezone, timedelta
from typing import Any
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.config import settings
from app.models.curriculum import (
    CurriculumWeek,
    CurriculumDay,
    Concept,
    DayTask,
)
from app.models.domain import Domain, Skill
from app.models.plan import Plan, PlanStep
from app.schemas.plan import (
    CheckpointScheduleItem,
    PlanResult,
    ProjectIdea,
    ProjectSuggestions,
    Roadmap,
    RoadmapPhase,
    RoadmapStep,
    RoleFit,
    RolesAnalysis,
    SkillGapsAnalysis,
    SkillItem,
)
from app.ai.template_generator import (
    generate_template_plan,
    get_domain_track_spec,
    _build_checkpoint_schedule,
)

logger = logging.getLogger("opportunity.curriculum_assembly")

# Durations in months mapped to target total curriculum weeks
DURATION_TO_WEEKS: dict[int, int] = {
    3: 13,
    6: 26,
    8: 34,
}

# Configurable starting points mapped to starting week numbers
STARTING_LEVEL_OFFSETS: dict[str, int] = {
    "beginner": 1,
    "beginner_plus": 5,
    "intermediate": 10,
    "advanced": 18,
    "master": 18,
}


def get_target_weeks_for_duration(duration_months: int) -> int:
    """Returns the total number of curriculum weeks for a given duration in months."""
    if duration_months in DURATION_TO_WEEKS:
        return DURATION_TO_WEEKS[duration_months]
    # Default formula: approx 4.33 weeks per month
    return max(4, round(duration_months * 4.33))


def get_start_week_for_level(starting_level: str) -> int:
    """Returns the starting week number based on diagnostic benchmark level."""
    clean_level = (starting_level or "beginner").strip().lower().replace("-", "_").replace(" ", "_")
    return STARTING_LEVEL_OFFSETS.get(clean_level, 1)


def assemble_curriculum_roadmap(
    db: Session,
    domain_id: int | None,
    domain_name: str,
    starting_level: str = "beginner",
    duration_months: int = 6,
    allow_draft: bool | None = None,
) -> Roadmap:
    """Assembles a structured roadmap from curriculum weeks in the database.
    
    1. Determines target total weeks (13 for 3M, 26 for 6M, 34 for 8M).
    2. Determines start week offset (Week 1 for beginner, 5 for beginner_plus, 10 for intermediate, 18 for advanced).
    3. Fetches authored CurriculumWeek records from the DB for domain.
    4. Transforms CurriculumWeek/Day records into RoadmapPhase and RoadmapStep objects.
    5. If future weeks are not yet authored in DB, seamlessly falls back to domain template
       phases to complete the full duration.
    """
    if allow_draft is None:
        allow_draft = getattr(settings, "ALLOW_DRAFT_CONTENT", False)

    target_weeks = get_target_weeks_for_duration(duration_months)
    start_week = get_start_week_for_level(starting_level)
    end_week = start_week + target_weeks - 1

    # 1. Resolve domain_id if not provided
    if not domain_id and domain_name:
        domain = db.execute(
            select(Domain).where(Domain.name.ilike(f"%{domain_name}%"))
        ).scalars().first()
        if domain:
            domain_id = domain.id

    # 2. Query authored curriculum weeks from DB
    weeks_stmt = select(CurriculumWeek).options(
        selectinload(CurriculumWeek.days).selectinload(CurriculumDay.concepts),
        selectinload(CurriculumWeek.days).selectinload(CurriculumDay.tasks),
    )
    if domain_id:
        weeks_stmt = weeks_stmt.where(CurriculumWeek.domain_id == domain_id)
    if not allow_draft:
        weeks_stmt = weeks_stmt.where(CurriculumWeek.status == "published")

    weeks_stmt = weeks_stmt.order_by(CurriculumWeek.week_number.asc())
    db_weeks = list(db.execute(weeks_stmt).scalars().all())

    # Map by week_number for fast lookup
    authored_weeks_map = {w.week_number: w for w in db_weeks}

    # 3. Assemble phases
    phases: list[RoadmapPhase] = []

    for week_num in range(start_week, end_week + 1):
        w = authored_weeks_map.get(week_num)
        sorted_days = (
            [
                d
                for d in sorted(w.days, key=lambda d: d.day_number)
                if allow_draft or getattr(d, "status", None) == "published"
            ]
            if w
            else []
        )
        if w and (allow_draft or sorted_days):
            steps: list[RoadmapStep] = []

            for d in sorted_days:
                # Step 1: Concepts / Theory drill
                concept_titles = [
                    c.title
                    for c in d.concepts
                    if (allow_draft and getattr(c, "status", None) != "archived")
                    or (not allow_draft and getattr(c, "status", None) == "published")
                ]
                theory_q = None
                theory_a = None
                if d.recap_questions and isinstance(d.recap_questions, list) and len(d.recap_questions) > 0:
                    first_rq = d.recap_questions[0]
                    if isinstance(first_rq, dict):
                        theory_q = first_rq.get("question")
                        theory_a = first_rq.get("answer")

                learn_step = RoadmapStep(
                    title=f"Day {d.day_number}: {d.title} (Concepts & Visuals)",
                    description=d.goal or f"Master foundational concepts for {d.title}.",
                    estimated_hours=max(1, round(d.estimated_minutes / 60)) if d.estimated_minutes else 2,
                    type="learn",
                    key_topics=concept_titles,
                    practice_tasks=[],
                    verification_check=f"Complete interactive visualizers and pass Quick Checks for: {', '.join(concept_titles[:3])}" if concept_titles else "Complete interactive drills.",
                    theory_question=theory_q,
                    theory_answer=theory_a,
                    coding_problem=None,
                )
                steps.append(learn_step)

                # Step 2: Practice / Drills
                task_titles = [t.title for t in d.tasks]
                practice_step = RoadmapStep(
                    title=f"Day {d.day_number}: Hands-on Practice Drills",
                    description=f"Implement solutions, verify edge cases, and complete drills for {d.title}.",
                    estimated_hours=max(1, round(sum(getattr(t, "estimated_minutes", 30) for t in d.tasks) / 60)) if d.tasks else 2,
                    type="project" if d.day_number == 6 else "practice",
                    key_topics=concept_titles[:2],
                    practice_tasks=task_titles,
                    verification_check=d.tasks[0].verification_criteria if d.tasks else "All unit tests pass.",
                    theory_question=None,
                    theory_answer=None,
                    coding_problem=d.tasks[0].statement if d.tasks else None,
                )
                steps.append(practice_step)

            # Checkpoint index: approx every 3 weeks (~20 days)
            ckpt_idx = max(1, round((week_num - start_week + 1) * 7 / 20))

            phase = RoadmapPhase(
                name=f"Week {w.week_number}: {w.title}",
                goal=w.goal or f"Master Week {w.week_number} syllabus milestones.",
                weeks=[w.week_number],
                checkpoint_index=ckpt_idx,
                steps=steps if steps else [
                    RoadmapStep(
                        title=f"Week {w.week_number} Core Modules",
                        description=w.goal or "Complete weekly drills.",
                        estimated_hours=15,
                        type="learn",
                        key_topics=[w.title],
                        practice_tasks=["Weekly project and revision"],
                        verification_check="Submit weekly deliverable.",
                    )
                ],
            )
            phases.append(phase)
        else:
            # Week is not yet authored in DB: generate from domain template outline
            ckpt_idx = max(1, round((week_num - start_week + 1) * 7 / 20))
            outline_phase = RoadmapPhase(
                name=f"Week {week_num}: Advanced {domain_name} Systems",
                goal=f"Deepen mastery of {domain_name} production architectures, testing, and portfolio deployment.",
                weeks=[week_num],
                checkpoint_index=ckpt_idx,
                steps=[
                    RoadmapStep(
                        title=f"Week {week_num} Architecture & Theory",
                        description=f"Study enterprise architectural patterns and production best practices in {domain_name}.",
                        estimated_hours=6,
                        type="learn",
                        key_topics=[f"{domain_name} Module {week_num}", "Design Patterns", "Performance"],
                        practice_tasks=[],
                        verification_check=f"Explain trade-offs of architectural decisions in Week {week_num}.",
                        theory_question=f"Describe the production lifecycle and deployment strategy for {domain_name}.",
                        theory_answer=f"Production readiness requires CI/CD, unit tests, and telemetry.",
                        coding_problem=None,
                    ),
                    RoadmapStep(
                        title=f"Week {week_num} Hands-on Implementation",
                        description=f"Build practical services, APIs, or data pipelines exercising Week {week_num} concepts.",
                        estimated_hours=10,
                        type="practice",
                        key_topics=[f"{domain_name} Implementation", "Testing", "Integration"],
                        practice_tasks=[f"Exercise {week_num}.1", f"Exercise {week_num}.2"],
                        verification_check="Pass automated integration test suite.",
                        theory_question=None,
                        theory_answer=None,
                        coding_problem=f"Implement and benchmark Week {week_num} service component.",
                    ),
                ],
            )
            phases.append(outline_phase)

    summary_text = (
        f"Curriculum-assembled {duration_months}-month roadmap ({target_weeks} weeks) for {domain_name}. "
        f"Starting level: {starting_level.replace('_', ' ').title()} (Week {start_week}). "
        f"Engineered with daily drill structure: concepts with interactive visualizers, hands-on tasks, and 20-day checkpoints."
    )

    return Roadmap(
        summary=summary_text,
        total_weeks=target_weeks,
        phases=phases,
    )


def generate_intro_text(
    profile_dict: dict,
    starting_level: str,
    duration_months: int,
) -> str:
    """Generates an optional concise personalized intro summary using AI if available,
    falling back to clean deterministic prose.
    """
    target_role = profile_dict.get("target_role", "Developer")
    level_str = starting_level.replace("_", " ").title()

    from app.services.plan_service import is_mock_mode_active

    if settings.GEMINI_API_KEY and not is_mock_mode_active():
        try:
            from app.ai.gemini_client import GeminiClient
            client = GeminiClient(api_key=settings.GEMINI_API_KEY)
            prompt = (
                f"Write a 2-sentence encouraging, personalized career introduction for a student "
                f"targeting {target_role}. Current level: {level_str}. Program duration: {duration_months} months. "
                f"Focus on structured daily drills and practical mastery. Do not include URLs or course names."
            )
            res = client.generate_text(prompt, max_output_tokens=150)
            if res and len(res.strip()) > 20:
                return res.strip()
        except Exception as exc:
            logger.debug("Optional AI intro generation skipped/failed: %s", exc)

    return (
        f"Welcome to your personalized {duration_months}-month {target_role} roadmap. "
        f"Calibrated for your starting level ({level_str}), this curriculum combines clear conceptual lessons, "
        f"interactive code visualizers, and daily deliberate practice drills to guide you from fundamentals to production readiness."
    )


def _build_week_checkpoint_schedule(
    phases: list[RoadmapPhase],
    duration_months: int,
    start_time,
) -> list[CheckpointScheduleItem]:
    """Builds the 20-day checkpoint cadence over week-based assembly phases.

    Assembly phases are single weeks, so the checkpoint count must come from
    the plan duration (one checkpoint every 20 days), NOT from the phase
    count. Each checkpoint maps to the week-phase covering that day, and its
    target concepts are that phase's real curriculum concepts.
    """
    num_checkpoints = max(1, round((duration_months * 30) / 20))
    schedule: list[CheckpointScheduleItem] = []
    for idx in range(1, num_checkpoints + 1):
        day_num = idx * 20
        sched_date = (start_time + timedelta(days=day_num)).strftime("%Y-%m-%d")
        week_offset = (day_num - 1) // 7  # 0-based week index from plan start
        phase = phases[min(week_offset, len(phases) - 1)] if phases else None
        # Checkpoint target concepts = topics covered up to this checkpoint
        # (cumulative from plan start through the covering week).
        upto = min(week_offset, len(phases) - 1) if phases else -1
        concepts = (
            list(
                dict.fromkeys(
                    t for ph in phases[: upto + 1] for s in ph.steps for t in s.key_topics if t
                )
            )[:4]
            if phases
            else []
        )
        schedule.append(
            CheckpointScheduleItem(
                checkpoint_index=idx,
                day_number=day_num,
                scheduled_date=sched_date,
                phase_name=phase.name if phase else f"Checkpoint {idx}",
                target_concepts=concepts,
            )
        )
    return schedule


def assemble_full_plan(
    db: Session,
    profile_dict: dict,
    domain_id: int | None = None,
    allow_draft: bool | None = None,
) -> PlanResult:
    """Assembles a complete PlanResult using plain-code curriculum assembly."""
    target_role = profile_dict.get("target_role", "Python Developer")
    duration_months = int(profile_dict.get("duration_months") or 6)
    starting_level = profile_dict.get("starting_level", "beginner")
    diagnostic_score = profile_dict.get("diagnostic_score")

    # Roadmap pattern: pattern_1 if score >= 50, pattern_2 otherwise
    if diagnostic_score is not None:
        try:
            roadmap_pattern = "pattern_1" if float(diagnostic_score) >= 50.0 else "pattern_2"
        except (ValueError, TypeError):
            roadmap_pattern = "pattern_2"
    else:
        roadmap_pattern = profile_dict.get("roadmap_pattern", "pattern_2")

    # Generate template baseline for roles, skills, and projects
    template_baseline = generate_template_plan(profile_dict)

    # Assemble curriculum-driven roadmap
    roadmap = assemble_curriculum_roadmap(
        db=db,
        domain_id=domain_id,
        domain_name=target_role,
        starting_level=starting_level,
        duration_months=duration_months,
        allow_draft=allow_draft,
    )

    # Optional AI intro text
    intro_summary = generate_intro_text(profile_dict, starting_level, duration_months)
    roadmap.summary = intro_summary

    # Build 20-day milestone checkpoints mapped onto the covering week-phase
    # (phases here are weeks, so checkpoint count derives from duration).
    start_time = datetime.now(timezone.utc)
    checkpoints = _build_week_checkpoint_schedule(roadmap.phases, duration_months, start_time)

    return PlanResult(
        roles_analysis=template_baseline.roles_analysis,
        skill_gaps=template_baseline.skill_gaps,
        roadmap=roadmap,
        projects=template_baseline.projects,
        duration_months=duration_months,
        roadmap_pattern=roadmap_pattern,
        starting_level=starting_level,
        checkpoint_schedule=checkpoints,
    )


def migrate_legacy_plan(plan: Plan, db: Session | None = None) -> Plan:
    """Migrates an existing legacy plan so it keeps opening seamlessly without schema breakage."""
    if not plan or not plan.result_json:
        return plan

    rj = dict(plan.result_json)
    dirty = False

    # 1. Ensure roadmap structure
    if "roadmap" not in rj or not isinstance(rj.get("roadmap"), dict):
        rj["roadmap"] = {
            "summary": "Migrated personalized learning plan.",
            "total_weeks": getattr(plan, "duration_months", 3) * 4,
            "phases": [],
        }
        dirty = True

    # 2. Ensure checkpoint schedule
    if not plan.checkpoint_schedule or not rj.get("checkpoint_schedule"):
        phases_data = rj.get("roadmap", {}).get("phases", [])
        schedule = []
        now = plan.created_at or datetime.now(timezone.utc)
        if now.tzinfo is None:
            now = now.replace(tzinfo=timezone.utc)

        duration = getattr(plan, "duration_months", 3)
        num_ckpts = max(3, round((duration * 30) / 20))
        for idx in range(1, num_ckpts + 1):
            day_num = idx * 20
            sched_date = (now + timedelta(days=day_num)).strftime("%Y-%m-%d")
            phase_name = phases_data[idx - 1]["name"] if idx - 1 < len(phases_data) else f"Milestone Phase {idx}"
            schedule.append({
                "checkpoint_index": idx,
                "day_number": day_num,
                "scheduled_date": sched_date,
                "phase_name": phase_name,
                "target_concepts": ["Core competencies", "Applied problem solving"],
            })
        plan.checkpoint_schedule = schedule
        rj["checkpoint_schedule"] = schedule
        dirty = True

    # 3. Ensure starting_level and roadmap_pattern
    if not getattr(plan, "starting_level", None):
        plan.starting_level = rj.get("starting_level", "beginner")
        dirty = True
    if not getattr(plan, "roadmap_pattern", None):
        plan.roadmap_pattern = rj.get("roadmap_pattern", "pattern_2")
        dirty = True

    if dirty:
        plan.result_json = rj
        plan.prompt_version = "learning_engine_v3"
        if db:
            db.commit()
            db.refresh(plan)

    return plan
