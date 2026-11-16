import logging
from datetime import datetime, timezone
from typing import Any
from sqlalchemy import select, func
from sqlalchemy.orm import Session, selectinload

from app.config import settings
from app.models.curriculum import (
    CurriculumWeek,
    CurriculumDay,
    Concept,
    QuickCheckQuestion,
    DayTask,
    TaskHint,
    StudentDayProgress,
    StudentConceptProgress,
    StudentTaskAttempt,
    StudentReflection,
)
from app.models.plan import Plan, PlanStep
from app.models.profile import Profile
from app.schemas.curriculum import (
    CurriculumWeekResponse,
    CurriculumDayResponse,
    ConceptResponse,
    QuickCheckQuestionResponse,
    DayTaskResponse,
    TaskHintResponse,
    QuickCheckQuestionGradedResult,
    QuickCheckGradeResponse,
    TaskAttemptResponse,
    StudentReflectionResponse,
    TodaysDrillResponse,
    CodeRunResult,
    TaskGradeResult,
    ShortLessonResponse,
    ShortLessonExample,
    ShortLessonVisualizer,
    GoDeeperResponse,
    CornerCaseItem,
    InterviewQAItem,
)
from app.services.code_runner_service import run_sandboxed_code
from app.services.auto_grader_service import grade_task_submission

logger = logging.getLogger("opportunity.curriculum_service")


def build_short_lesson_and_go_deeper(
    concept_title: str,
    content_blocks: list[dict[str, Any]] | None,
    difficulty: str = "basic",
) -> tuple[ShortLessonResponse, GoDeeperResponse]:
    """Deterministically transforms raw content_blocks into a clean, digestible Short Lesson
    and an expandable/collapsible Go Deeper (Deep Dive) technical module.
    Works seamlessly across all 4 domains and 3,000+ concepts with 0 AI calls.
    """
    blocks = content_blocks or []

    # 1. Identify constituent blocks
    points_blocks = [b for b in blocks if b.get("type") == "points"]
    example_blocks = [b for b in blocks if b.get("type") == "example"]
    program_blocks = [b for b in blocks if b.get("type") == "program"]
    visual_blocks = [b for b in blocks if b.get("type") == "visual"]
    tdd_block = next((b for b in blocks if b.get("type") == "theory_deep_dive"), None)
    takeaway_block = next((b for b in blocks if b.get("type") == "takeaway"), None)
    common_mistakes_blocks = [b for b in blocks if b.get("type") == "common_mistakes"]
    key_terms_blocks = [b for b in blocks if b.get("type") == "key_terms"]
    summary_blocks = [b for b in blocks if b.get("type") == "summary"]

    # --- SHORT LESSON CONSTRUCTION ---
    # Definition
    definition = ""
    if tdd_block and tdd_block.get("paragraphs"):
        paras = tdd_block.get("paragraphs")
        if paras and isinstance(paras, list) and paras[0]:
            definition = str(paras[0]).strip()
    if not definition and points_blocks:
        first_items = points_blocks[0].get("items", [])
        if first_items and isinstance(first_items, list):
            first_item = first_items[0]
            if isinstance(first_item, dict) and first_item.get("text"):
                definition = str(first_item["text"]).strip()
    if not definition and summary_blocks:
        items = summary_blocks[0].get("items", [])
        if items and isinstance(items, list) and items[0]:
            definition = str(items[0]).strip()
    if not definition:
        definition = f"Fundamental concept and operational invariants for {concept_title} in production engineering."

    # Mental Model & Analogy
    mental_model = ""
    if tdd_block and tdd_block.get("analogy"):
        mental_model = str(tdd_block["analogy"]).strip()
    elif takeaway_block and takeaway_block.get("content"):
        mental_model = str(takeaway_block["content"]).strip()
    elif points_blocks:
        for pb in points_blocks:
            for item in pb.get("items", []):
                for sub in item.get("subpoints", []):
                    if "analogy" in str(sub).lower():
                        clean_sub = (
                            str(sub)
                            .replace("**Everyday Analogy**:", "")
                            .replace("Everyday Analogy:", "")
                            .replace("**Intuitive Analogy**:", "")
                            .replace("Intuitive Analogy:", "")
                            .strip()
                        )
                        mental_model = clean_sub
                        break
                if mental_model:
                    break
            if mental_model:
                break
    if not mental_model and key_terms_blocks:
        kt_items = key_terms_blocks[0].get("items", [])
        if kt_items:
            first_kt = kt_items[0]
            mental_model = f"Core Mental Model: {first_kt.get('term', concept_title)} operates as {first_kt.get('definition', 'an authoritative state engine')}."
    if not mental_model:
        mental_model = f"Think of {concept_title} as an atomic software construct enforcing strict type and state invariants."

    # Working Example
    working_example: ShortLessonExample | None = None
    if example_blocks and example_blocks[0].get("code"):
        ex = example_blocks[0]
        working_example = ShortLessonExample(
            title=ex.get("title") or f"{concept_title} Working Example",
            code=str(ex.get("code")).strip(),
            explanation=ex.get("explanation"),
            expected_output=ex.get("output"),
        )
    elif program_blocks and program_blocks[0].get("code"):
        prog = program_blocks[0]
        working_example = ShortLessonExample(
            title=prog.get("title") or f"{concept_title} Executable Program",
            code=str(prog.get("code")).strip(),
            explanation=prog.get("goal"),
            expected_output=prog.get("expected_output"),
        )
    else:
        working_example = ShortLessonExample(
            title=f"{concept_title} Implementation",
            code=f"# Practical {concept_title} execution\nprint('Running: {concept_title}')",
            explanation="Executable syntax demonstration enforcing operational mechanics.",
            expected_output=f"Running: {concept_title}",
        )

    # Visualizer
    visualizer: ShortLessonVisualizer | None = None
    if visual_blocks:
        vis = visual_blocks[0]
        visualizer = ShortLessonVisualizer(
            visualizer=vis.get("visualizer") or "variable_reference_memory",
            alt_text=vis.get("alt_text") or f"Visual execution flow for {concept_title}",
            params=vis.get("params") or {},
            steps=vis.get("steps") or [],
        )

    # Key Takeaways
    takeaways: list[str] = []
    if takeaway_block and takeaway_block.get("content"):
        content_str = str(takeaway_block["content"]).strip()
        sentences = [s.strip() for s in content_str.split(". ") if len(s.strip()) > 5]
        takeaways.extend(sentences[:4])
    if not takeaways and summary_blocks:
        for s in summary_blocks:
            takeaways.extend([str(item).strip() for item in s.get("items", []) if str(item).strip()])
    if not takeaways and points_blocks:
        for pb in points_blocks:
            for item in pb.get("items", []):
                txt = item.get("text")
                if txt and str(txt).strip():
                    takeaways.append(str(txt).strip())
                if len(takeaways) >= 4:
                    break
            if len(takeaways) >= 4:
                break
    if not takeaways:
        takeaways = [
            f"Always enforce strict input validation when working with {concept_title}.",
            "Maintain separation between state representation and business presentation logic.",
            "Profile performance under peak load to avoid unexpected latency regressions.",
        ]

    short_lesson = ShortLessonResponse(
        definition=definition,
        mental_model=mental_model,
        working_example=working_example,
        visualizer=visualizer,
        takeaways=takeaways[:5],
    )

    # --- GO DEEPER CONSTRUCTION ---
    runtime_internals: list[str] = []
    if tdd_block:
        if tdd_block.get("mechanics_explanation"):
            runtime_internals.append(str(tdd_block["mechanics_explanation"]).strip())
        if tdd_block.get("mechanics"):
            for m in tdd_block["mechanics"]:
                runtime_internals.append(str(m).strip())
        if tdd_block.get("formal_foundations"):
            for ff in tdd_block["formal_foundations"]:
                runtime_internals.append(str(ff).strip())
        if tdd_block.get("code_anatomy"):
            for ca in tdd_block["code_anatomy"]:
                runtime_internals.append(str(ca).strip())

    if not runtime_internals and program_blocks:
        prog = program_blocks[0]
        steps = prog.get("steps", [])
        for st in steps:
            if isinstance(st, dict) and "line" in st and "explanation" in st:
                runtime_internals.append(f"Line {st['line']}: {st['explanation']}")
    if not runtime_internals and points_blocks:
        for pb in points_blocks:
            for item in pb.get("items", []):
                for sub in item.get("subpoints", []):
                    runtime_internals.append(str(sub).strip())

    if not runtime_internals:
        runtime_internals = [
            f"Step 1: Bytecode Compilation & Parsing — The interpreter parses {concept_title} syntax into an Abstract Syntax Tree (AST).",
            f"Step 2: Memory Allocation — Variables and objects are allocated on the managed heap with reference counting.",
            f"Step 3: Invariant Verification — Type constraints and scope bounds are enforced at instruction execution time.",
        ]

    # Corner Cases & Mistakes
    corner_cases: list[CornerCaseItem] = []
    if common_mistakes_blocks:
        for cm in common_mistakes_blocks:
            for item in cm.get("items", []):
                if isinstance(item, dict):
                    corner_cases.append(
                        CornerCaseItem(
                            case_or_mistake=item.get("mistake") or "Unhandled edge condition",
                            why_it_happens=item.get("why") or "Fails due to implicit type coercion or missing bounds check.",
                            defensive_solution=item.get("correction") or "Apply explicit defensive guardrail.",
                        )
                    )
    if tdd_block and tdd_block.get("failure_modes"):
        for fm in tdd_block["failure_modes"]:
            if isinstance(fm, dict):
                corner_cases.append(
                    CornerCaseItem(
                        case_or_mistake=fm.get("mode") or fm.get("failure") or "Failure Mode",
                        why_it_happens=fm.get("cause") or "Resource starvation or unhandled exception.",
                        defensive_solution=fm.get("mitigation") or "Implement circuit breaker and fallback.",
                    )
                )
            elif isinstance(fm, str) and fm.strip():
                corner_cases.append(
                    CornerCaseItem(
                        case_or_mistake=fm.strip(),
                        why_it_happens="Violates runtime contract or memory lifecycle constraints.",
                        defensive_solution="Enforce explicit precondition check before dispatch.",
                    )
                )
    if not corner_cases:
        corner_cases = [
            CornerCaseItem(
                case_or_mistake=f"Unchecked Null or Undefined Inputs in {concept_title}",
                why_it_happens="Passing uninitialized or missing arguments triggers NullPointer / TypeError at runtime.",
                defensive_solution="Use optional chaining, explicit None checks, or default fallbacks before dereferencing.",
            ),
            CornerCaseItem(
                case_or_mistake="Off-by-One and Boundary Overflows",
                why_it_happens="Iterating past index boundaries or miscalculating slice lengths exhausts valid memory ranges.",
                defensive_solution="Clamp indices strictly within [0, len - 1] and prefer high-level iterators.",
            ),
        ]

    # Defensive Coding Rules
    defensive_rules: list[str] = [
        cc.defensive_solution for cc in corner_cases if cc.defensive_solution
    ]
    if len(defensive_rules) < 2:
        defensive_rules.extend([
            "Always wrap external I/O or network dispatch calls in structured try/except blocks.",
            "Assert state invariants immediately after mutating state variables.",
        ])

    # Architectural Problem Solved
    arch_problem = None
    if tdd_block and tdd_block.get("problem_solved"):
        arch_problem = str(tdd_block["problem_solved"]).strip()
    else:
        arch_problem = f"Eliminates tight coupling and unpredictable runtime failures by enforcing deterministic encapsulation around {concept_title}."

    # Tradeoffs Matrix
    tradeoffs_matrix = {}
    if tdd_block and tdd_block.get("tradeoffs_matrix") and isinstance(tdd_block["tradeoffs_matrix"], dict):
        tradeoffs_matrix = tdd_block["tradeoffs_matrix"]
    else:
        tradeoffs_matrix = {
            "Time Complexity": "O(1) optimal lookup / O(N) linear traversal",
            "Space Complexity": "O(1) auxiliary memory footprint",
            "Pros": "High readability, deterministic behavior, fast iteration",
            "Cons": "Requires defensive boundary checks under high-concurrency throughput",
        }

    # Interview QA
    interview_qa: list[InterviewQAItem] = []
    if tdd_block and tdd_block.get("interview_qa"):
        for qa in tdd_block["interview_qa"]:
            if isinstance(qa, dict) and qa.get("question") and qa.get("answer"):
                interview_qa.append(
                    InterviewQAItem(
                        question=str(qa["question"]).strip(),
                        answer=str(qa["answer"]).strip(),
                    )
                )
    if not interview_qa:
        interview_qa = [
            InterviewQAItem(
                question=f"How does the runtime optimize {concept_title} in production systems?",
                answer=f"The runtime caches immutable references and amortizes allocation overhead. Engineers must ensure thread-safety and avoid leaking state across concurrent worker threads.",
            ),
            InterviewQAItem(
                question=f"What is the single biggest reliability risk when scaling {concept_title}?",
                answer="Silent data corruption or unhandled error propagation. Defensive invariants and automated test suites are critical.",
            ),
        ]

    # Key Terms
    key_terms: list[dict[str, str]] = []
    if key_terms_blocks:
        for kt in key_terms_blocks:
            for item in kt.get("items", []):
                if isinstance(item, dict) and item.get("term") and item.get("definition"):
                    key_terms.append({
                        "term": str(item["term"]).strip(),
                        "definition": str(item["definition"]).strip(),
                    })
    if not key_terms:
        key_terms = [
            {"term": "Invariant", "definition": "A condition that must always remain true throughout execution."},
            {"term": "Idempotency", "definition": "The property of an operation where applying it multiple times yields the same result."},
        ]

    go_deeper = GoDeeperResponse(
        runtime_internals=runtime_internals,
        memory_or_engine_layout=f"Heap Allocation & Execution Stack for {concept_title}",
        corner_cases_and_mistakes=corner_cases,
        defensive_coding_rules=defensive_rules[:4],
        architectural_problem_solved=arch_problem,
        tradeoffs_matrix=tradeoffs_matrix,
        interview_qa=interview_qa[:3],
        key_terms=key_terms[:5],
    )

    return short_lesson, go_deeper


def get_curriculum_weeks_for_student(
    db: Session,
    user_id: int,
    domain_id: int,
    allow_draft: bool | None = None,
) -> list[CurriculumWeekResponse]:
    """Retrieves all weeks for a domain with student's progress and day unlock statuses."""
    if allow_draft is None:
        allow_draft = getattr(settings, "ALLOW_DRAFT_CONTENT", False)

    # Ensure 26 weeks are seeded for this domain
    week_count = db.execute(
        select(func.count(CurriculumWeek.id)).where(CurriculumWeek.domain_id == domain_id)
    ).scalar() or 0
    if week_count < 26:
        try:
            from app.curriculum.seed_26w import seed_26_weeks_curriculum
            seed_26_weeks_curriculum(db, domain_id=domain_id)
        except Exception as seed_err:
            logger.warning("Could not auto-seed 26 weeks: %s", seed_err)

    stmt = select(CurriculumWeek).options(
        selectinload(CurriculumWeek.days).selectinload(CurriculumDay.concepts),
        selectinload(CurriculumWeek.days).selectinload(CurriculumDay.tasks),
    ).where(CurriculumWeek.domain_id == domain_id)

    if not allow_draft:
        stmt = stmt.where(CurriculumWeek.status == "published")

    stmt = stmt.order_by(CurriculumWeek.week_number.asc())
    weeks = list(db.execute(stmt).scalars().all())

    # Get student day progress for all days in these weeks
    day_ids = [d.id for w in weeks for d in w.days]
    progress_map: dict[int, StudentDayProgress] = {}
    if day_ids:
        p_stmt = select(StudentDayProgress).where(
            StudentDayProgress.user_id == user_id,
            StudentDayProgress.day_id.in_(day_ids),
        )
        for p in db.execute(p_stmt).scalars().all():
            progress_map[p.day_id] = p

    # Get student concept progress for all concepts in these weeks
    concept_ids = [c.id for w in weeks for d in w.days for c in d.concepts]
    concept_prog_map: dict[str, str] = {}
    if concept_ids:
        cp_stmt = select(StudentConceptProgress).where(
            StudentConceptProgress.user_id == user_id,
            StudentConceptProgress.concept_id.in_(concept_ids),
        )
        for cp in db.execute(cp_stmt).scalars().all():
            concept_prog_map[cp.concept_id] = cp.status

    results: list[CurriculumWeekResponse] = []
    prev_day_completed = True  # Day 1 is always available

    for w in weeks:
        days_resp: list[CurriculumDayResponse] = []
        sorted_days = sorted(w.days, key=lambda d: d.day_number)

        for d in sorted_days:
            prog = progress_map.get(d.id)
            if prog and prog.status == "completed":
                day_status = "completed"
                prev_day_completed = True
            elif prog and prog.status == "in_progress":
                day_status = "in_progress"
                prev_day_completed = False
            elif prev_day_completed:
                day_status = "available"
                prev_day_completed = False
            else:
                day_status = "locked"

            concepts_resp = [
                ConceptResponse(
                    id=c.id,
                    day_id=c.day_id,
                    order_index=c.order_index,
                    title=c.title,
                    estimated_minutes=c.estimated_minutes,
                    is_core=c.is_core,
                    difficulty=c.difficulty,
                    prerequisites=c.prerequisites or [],
                    visual_waived=c.visual_waived,
                    visual_waived_reason=c.visual_waived_reason,
                    content_blocks=c.content_blocks or [],
                    quick_checks=[],
                    user_status=concept_prog_map.get(c.id, "not_started"),
                )
                for c in sorted(d.concepts, key=lambda c: c.order_index)
            ]

            days_resp.append(
                CurriculumDayResponse(
                    id=d.id,
                    week_id=d.week_id,
                    day_number=d.day_number,
                    title=d.title,
                    goal=d.goal,
                    estimated_minutes=d.estimated_minutes,
                    prepare_items=d.prepare_items or [],
                    recap_questions=d.recap_questions or [],
                    concepts=concepts_resp,
                    tasks=[],
                    user_status=day_status,
                )
            )

        results.append(
            CurriculumWeekResponse(
                id=w.id,
                domain_id=w.domain_id,
                week_number=w.week_number,
                title=w.title,
                goal=w.goal,
                status=w.status,
                days=days_resp,
            )
        )

    return results


def get_curriculum_day_detail(
    db: Session,
    user_id: int,
    domain_id: int,
    week_number: int,
    day_number: int,
    allow_draft: bool | None = None,
) -> CurriculumDayResponse | None:
    """Retrieves full day lesson details with concepts, interactive visualizer configs,
    tasks, and user progress. Server-side grades quick checks and hides answers until answered.
    """
    if allow_draft is None:
        allow_draft = getattr(settings, "ALLOW_DRAFT_CONTENT", False)

    stmt = (
        select(CurriculumDay)
        .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
        .options(
            selectinload(CurriculumDay.concepts).selectinload(Concept.quick_checks),
            selectinload(CurriculumDay.tasks).selectinload(DayTask.hints),
        )
        .where(
            CurriculumWeek.domain_id == domain_id,
            CurriculumWeek.week_number == week_number,
            CurriculumDay.day_number == day_number,
        )
    )
    if not allow_draft:
        stmt = stmt.where(CurriculumWeek.status == "published")

    day = db.execute(stmt).scalars().first()
    if not day:
        return None

    # Fetch student progress for day, concepts, and tasks
    day_prog = db.execute(
        select(StudentDayProgress).where(
            StudentDayProgress.user_id == user_id,
            StudentDayProgress.day_id == day.id,
        )
    ).scalars().first()

    concept_ids = [c.id for c in day.concepts]
    concept_prog_map: dict[str, StudentConceptProgress] = {}
    if concept_ids:
        cp_stmt = select(StudentConceptProgress).where(
            StudentConceptProgress.user_id == user_id,
            StudentConceptProgress.concept_id.in_(concept_ids),
        )
        for cp in db.execute(cp_stmt).scalars().all():
            concept_prog_map[cp.concept_id] = cp

    task_ids = [t.id for t in day.tasks]
    task_attempt_map: dict[int, StudentTaskAttempt] = {}
    if task_ids:
        ta_stmt = select(StudentTaskAttempt).where(
            StudentTaskAttempt.user_id == user_id,
            StudentTaskAttempt.task_id.in_(task_ids),
        )
        for ta in db.execute(ta_stmt).scalars().all():
            task_attempt_map[ta.task_id] = ta

    # Build student-safe ConceptResponses (hiding correct_option_index)
    concept_responses: list[ConceptResponse] = []
    sorted_concepts = sorted(day.concepts, key=lambda c: c.order_index)
    for c in sorted_concepts:
        qc_responses = [
            QuickCheckQuestionResponse(
                id=q.id,
                concept_id=q.concept_id,
                question=q.question,
                options=q.options,
                order_index=q.order_index,
            )
            for q in sorted(c.quick_checks, key=lambda q: q.order_index)
        ]
        c_prog = concept_prog_map.get(c.id)
        user_status = c_prog.status if c_prog else "not_started"

        short_lesson, go_deeper = build_short_lesson_and_go_deeper(
            concept_title=c.title,
            content_blocks=c.content_blocks,
            difficulty=c.difficulty,
        )

        concept_responses.append(
            ConceptResponse(
                id=c.id,
                day_id=c.day_id,
                order_index=c.order_index,
                title=c.title,
                estimated_minutes=c.estimated_minutes,
                is_core=c.is_core,
                difficulty=c.difficulty,
                prerequisites=c.prerequisites or [],
                visual_waived=c.visual_waived,
                visual_waived_reason=c.visual_waived_reason,
                content_blocks=c.content_blocks or [],
                quick_checks=qc_responses,
                user_status=user_status,
                short_lesson=short_lesson,
                go_deeper=go_deeper,
            )
        )


    # Build student-safe DayTaskResponses (hiding reference solution unless submitted)
    task_responses: list[DayTaskResponse] = []
    sorted_tasks = sorted(day.tasks, key=lambda t: t.order_index)
    for t in sorted_tasks:
        attempt = task_attempt_map.get(t.id)
        unlocked_level = attempt.unlocked_hint_level if attempt else 0
        unlocked_hints = [
            TaskHintResponse(hint_level=h.hint_level, content=h.content)
            for h in t.hints
            if h.hint_level <= unlocked_level
        ]
        # Only reveal reference solution if student has submitted an attempt
        ref_sol = t.reference_solution if (attempt and attempt.is_submitted) else None

        task_responses.append(
            DayTaskResponse(
                id=t.id,
                task_key=t.task_key,
                task_type=t.task_type,
                title=t.title,
                statement=t.statement,
                requires_concepts=t.requires_concepts or [],
                verification_criteria=t.verification_criteria,
                starter_code=t.starter_code,
                expected_output=t.expected_output,
                order_index=t.order_index,
                unlocked_hints=unlocked_hints,
                reference_solution=ref_sol,
            )
        )

    if day_prog:
        day_user_status = day_prog.status
    else:
        # Check if previous day is completed
        prev_day_stmt = select(CurriculumDay).join(
            CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id
        ).where(
            CurriculumWeek.domain_id == domain_id,
            (
                (CurriculumWeek.week_number == week_number) & (CurriculumDay.day_number == day_number - 1)
            ) | (
                (CurriculumWeek.week_number == week_number - 1) & (CurriculumDay.day_number == 7)
            )
        )
        prev_day = db.execute(prev_day_stmt).scalars().first()
        if not prev_day:
            day_user_status = "available"
        else:
            prev_prog = db.execute(
                select(StudentDayProgress).where(
                    StudentDayProgress.user_id == user_id,
                    StudentDayProgress.day_id == prev_day.id,
                    StudentDayProgress.status == "completed",
                )
            ).scalars().first()
            day_user_status = "available" if prev_prog else "locked"

    return CurriculumDayResponse(
        id=day.id,
        week_id=day.week_id,
        day_number=day.day_number,
        title=day.title,
        goal=day.goal,
        estimated_minutes=day.estimated_minutes,
        prepare_items=day.prepare_items or [],
        recap_questions=day.recap_questions or [],
        concepts=concept_responses,
        tasks=task_responses,
        user_status=day_user_status,
    )


def complete_concept_for_student(
    db: Session,
    user_id: int,
    concept_id: str,
) -> StudentConceptProgress:
    """Marks a concept as completed for the student."""
    concept = db.execute(select(Concept).where(Concept.id == concept_id)).scalar_one_or_none()
    if not concept:
        raise ValueError(f"Concept '{concept_id}' not found.")

    prog = db.execute(
        select(StudentConceptProgress).where(
            StudentConceptProgress.user_id == user_id,
            StudentConceptProgress.concept_id == concept_id,
        )
    ).scalar_one_or_none()

    now = datetime.now(timezone.utc)
    if not prog:
        prog = StudentConceptProgress(
            user_id=user_id,
            concept_id=concept_id,
            status="completed",
            blocks_viewed=True,
            quick_check_attempts=0,
            quick_check_score=0,
            completed_at=now,
        )
        db.add(prog)
    else:
        prog.status = "completed"
        prog.blocks_viewed = True
        prog.completed_at = now

    db.commit()
    db.refresh(prog)
    return prog


def grade_quick_check_answer(
    db: Session,
    user_id: int,
    question_id: int,
    selected_option_index: int,
) -> QuickCheckQuestionGradedResult:
    """Grades a quick check question server-side without exposing correct_option_index in advance."""
    q = db.execute(
        select(QuickCheckQuestion).where(QuickCheckQuestion.id == question_id)
    ).scalar_one_or_none()
    if not q:
        raise ValueError(f"Question with ID {question_id} not found.")

    is_correct = (selected_option_index == q.correct_option_index)

    # Record / update concept progress
    prog = db.execute(
        select(StudentConceptProgress).where(
            StudentConceptProgress.user_id == user_id,
            StudentConceptProgress.concept_id == q.concept_id,
        )
    ).scalar_one_or_none()

    now = datetime.now(timezone.utc)
    if not prog:
        prog = StudentConceptProgress(
            user_id=user_id,
            concept_id=q.concept_id,
            status="in_progress",
            blocks_viewed=True,
            quick_check_attempts=1,
            quick_check_score=1 if is_correct else 0,
        )
        db.add(prog)
    else:
        prog.quick_check_attempts += 1
        if is_correct:
            prog.quick_check_score += 1
        # If student passes 2 or more, mark completed
        if prog.quick_check_score >= 2:
            prog.status = "completed"
            prog.completed_at = now
        elif prog.quick_check_attempts >= 2 and prog.quick_check_score < 2:
            prog.status = "needs_revision"

    db.commit()

    return QuickCheckQuestionGradedResult(
        question_id=q.id,
        selected_option_index=selected_option_index,
        correct_option_index=q.correct_option_index,
        is_correct=is_correct,
        explanation=q.explanation,
    )


def unlock_task_hint(
    db: Session,
    user_id: int,
    task_id: int,
    target_hint_level: int,
    attempt_text: str | None = None,
) -> TaskHintResponse:
    """Unlocks a progressive hint (level 1, 2, or 3) for the student.

    Enforces:
    1. An attempt of at least 30 characters must be written before Hint 1 unlocks.
    2. Hints unlock strictly one level at a time (Hint 1 -> Hint 2 -> Hint 3).
    """
    hint = db.execute(
        select(TaskHint).where(
            TaskHint.task_id == task_id,
            TaskHint.hint_level == target_hint_level,
        )
    ).scalar_one_or_none()

    if not hint:
        raise ValueError(f"Hint level {target_hint_level} for task {task_id} not found.")

    attempt = db.execute(
        select(StudentTaskAttempt).where(
            StudentTaskAttempt.user_id == user_id,
            StudentTaskAttempt.task_id == task_id,
        )
    ).scalar_one_or_none()

    # Rule: Student must write an attempt of at least 30 characters before hints unlock
    existing_text = attempt.attempt_text.strip() if (attempt and attempt.attempt_text) else ""
    provided_text = attempt_text.strip() if attempt_text else ""
    effective_text = provided_text or existing_text

    if len(effective_text) < 30:
        raise ValueError(
            f"An attempt of at least 30 characters is required before unlocking hints (currently {len(effective_text)} characters)."
        )

    current_unlocked = attempt.unlocked_hint_level if attempt else 0

    # Rule: Hints unlock one level at a time
    if target_hint_level > current_unlocked + 1:
        raise ValueError(
            f"Hints must be unlocked sequentially. Please unlock Hint {current_unlocked + 1} first."
        )

    if not attempt:
        attempt = StudentTaskAttempt(
            user_id=user_id,
            task_id=task_id,
            attempt_text=effective_text,
            unlocked_hint_level=target_hint_level,
            is_submitted=False,
        )
        db.add(attempt)
    else:
        if provided_text:
            attempt.attempt_text = provided_text
        if target_hint_level > attempt.unlocked_hint_level:
            attempt.unlocked_hint_level = target_hint_level

    db.commit()
    return TaskHintResponse(hint_level=hint.hint_level, content=hint.content)


def submit_task_attempt(
    db: Session,
    user_id: int,
    task_id: int,
    attempt_text: str,
) -> TaskAttemptResponse:
    """Submits a student's solution or drill attempt and reveals the reference solution."""
    task = db.execute(select(DayTask).where(DayTask.id == task_id)).scalar_one_or_none()
    if not task:
        raise ValueError(f"Task with ID {task_id} not found.")

    attempt = db.execute(
        select(StudentTaskAttempt).where(
            StudentTaskAttempt.user_id == user_id,
            StudentTaskAttempt.task_id == task_id,
        )
    ).scalar_one_or_none()

    now = datetime.now(timezone.utc)
    if not attempt:
        attempt = StudentTaskAttempt(
            user_id=user_id,
            task_id=task_id,
            attempt_text=attempt_text,
            unlocked_hint_level=0,
            is_submitted=True,
            submitted_at=now,
            self_check_passed=True,
        )
        db.add(attempt)
    else:
        attempt.attempt_text = attempt_text
        attempt.is_submitted = True
        attempt.submitted_at = now
        attempt.self_check_passed = True

    db.commit()
    db.refresh(attempt)

    return TaskAttemptResponse(
        task_id=task.id,
        attempt_text=attempt.attempt_text,
        unlocked_hint_level=attempt.unlocked_hint_level,
        is_submitted=True,
        reference_solution=task.reference_solution,
        auto_grade_score=attempt.auto_grade_score,
        self_check_passed=attempt.self_check_passed,
    )


def run_task_code_in_sandbox(
    db: Session,
    user_id: int,
    task_id: int,
    code: str,
    language: str = "python",
    stdin_input: str | None = None,
) -> CodeRunResult:
    """Executes student code in a live sandbox environment for feedback without persisting submission."""
    task = db.execute(select(DayTask).where(DayTask.id == task_id)).scalar_one_or_none()
    if not task:
        raise ValueError(f"Task with ID {task_id} not found.")

    res = run_sandboxed_code(code, language=language, stdin_input=stdin_input)
    return CodeRunResult(
        status=res["status"],
        stdout=res.get("stdout", ""),
        stderr=res.get("stderr", ""),
        exit_code=res.get("exit_code", 0),
        execution_time_ms=res.get("execution_time_ms", 0.0),
        error_detail=res.get("error_detail"),
    )


def grade_task_code_submission(
    db: Session,
    user_id: int,
    task_id: int,
    code: str,
    language: str = "python",
) -> TaskGradeResult:
    """Grades student code in sandbox, records attempt metrics, and reveals reference solution if passed/submitted."""
    task = db.execute(select(DayTask).where(DayTask.id == task_id)).scalar_one_or_none()
    if not task:
        raise ValueError(f"Task with ID {task_id} not found.")

    grade_res = grade_task_submission(task, code, language=language)

    attempt = db.execute(
        select(StudentTaskAttempt).where(
            StudentTaskAttempt.user_id == user_id,
            StudentTaskAttempt.task_id == task_id,
        )
    ).scalar_one_or_none()

    now = datetime.now(timezone.utc)
    if not attempt:
        attempt = StudentTaskAttempt(
            user_id=user_id,
            task_id=task_id,
            attempt_text=code,
            unlocked_hint_level=0,
            is_submitted=True,
            auto_grade_score=grade_res["score"],
            self_check_passed=grade_res["passed"],
            submitted_at=now,
        )
        db.add(attempt)
    else:
        attempt.attempt_text = code
        attempt.is_submitted = True
        attempt.auto_grade_score = grade_res["score"]
        attempt.self_check_passed = grade_res["passed"]
        attempt.submitted_at = now

    db.commit()
    db.refresh(attempt)

    return TaskGradeResult(
        status=grade_res["status"],
        passed=grade_res["passed"],
        score=grade_res["score"],
        stdout=grade_res.get("stdout", ""),
        stderr=grade_res.get("stderr", ""),
        expected_output=grade_res.get("expected_output"),
        actual_output=grade_res.get("actual_output"),
        feedback=grade_res.get("feedback", ""),
        execution_time_ms=grade_res.get("execution_time_ms", 0.0),
        reference_solution=task.reference_solution,
    )


def save_student_reflection(
    db: Session,
    user_id: int,
    day_id: int,
    what_learned: str,
    what_confused: str,
) -> StudentReflectionResponse:
    """Saves student daily reflection and updates StudentDayProgress status."""
    day = db.execute(select(CurriculumDay).where(CurriculumDay.id == day_id)).scalar_one_or_none()
    if not day:
        raise ValueError(f"Day with ID {day_id} not found.")

    reflection = db.execute(
        select(StudentReflection).where(
            StudentReflection.user_id == user_id,
            StudentReflection.day_id == day_id,
        )
    ).scalar_one_or_none()

    now = datetime.now(timezone.utc)
    if not reflection:
        reflection = StudentReflection(
            user_id=user_id,
            day_id=day_id,
            what_learned=what_learned,
            what_confused=what_confused,
            created_at=now,
        )
        db.add(reflection)
    else:
        reflection.what_learned = what_learned
        reflection.what_confused = what_confused
        reflection.created_at = now

    # Update or create StudentDayProgress
    day_prog = db.execute(
        select(StudentDayProgress).where(
            StudentDayProgress.user_id == user_id,
            StudentDayProgress.day_id == day_id,
        )
    ).scalar_one_or_none()

    if not day_prog:
        day_prog = StudentDayProgress(
            user_id=user_id,
            day_id=day_id,
            status="completed",
            prep_completed=True,
            concepts_completed=True,
            tasks_completed=True,
            completed_at=now,
        )
        db.add(day_prog)
    else:
        day_prog.status = "completed"
        day_prog.concepts_completed = True
        day_prog.tasks_completed = True
        day_prog.completed_at = now

    db.commit()
    db.refresh(reflection)

    return StudentReflectionResponse(
        day_id=reflection.day_id,
        what_learned=reflection.what_learned,
        what_confused=reflection.what_confused,
        created_at=reflection.created_at,
    )


def sync_plan_steps_to_curriculum(db: Session, user_id: int, plan_id: int | None = None) -> int:
    """Synchronizes completed PlanSteps with StudentDayProgress in curriculum."""
    if plan_id:
        plan = db.execute(select(Plan).where(Plan.id == plan_id, Plan.user_id == user_id)).scalars().first()
    else:
        plan = db.execute(select(Plan).where(Plan.user_id == user_id).order_by(Plan.created_at.desc())).scalars().first()

    if not plan:
        return 0

    profile = db.execute(select(Profile).where(Profile.user_id == user_id)).scalars().first()
    domain_id = profile.domain_id if profile else None
    if not domain_id:
        return 0

    allow_draft = getattr(settings, "ALLOW_DRAFT_CONTENT", False)
    day_stmt = (
        select(CurriculumDay)
        .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
        .where(CurriculumWeek.domain_id == domain_id)
    )
    if not allow_draft:
        day_stmt = day_stmt.where(CurriculumWeek.status == "published")
    day_stmt = day_stmt.order_by(CurriculumWeek.week_number.asc(), CurriculumDay.day_number.asc())
    all_days = list(db.execute(day_stmt).scalars().all())

    if not all_days:
        return 0

    completed_steps = list(
        db.execute(
            select(PlanStep).where(
                PlanStep.plan_id == plan.id,
                PlanStep.is_done == True,
            ).order_by(PlanStep.order_index.asc())
        ).scalars().all()
    )

    if not completed_steps:
        effective_days = 0
    else:
        max_order = max(s.order_index for s in completed_steps)
        # Step 1 (HTML concepts) maps to Day 2 (Day 1 being onboarding/tools).
        # Thus, max_order steps completed = max_order + 1 curriculum days completed.
        effective_days = min(max_order + 1, len(all_days))

    now = datetime.now(timezone.utc)
    changed = False

    for i, d in enumerate(all_days):
        prog = db.execute(
            select(StudentDayProgress).where(
                StudentDayProgress.user_id == user_id,
                StudentDayProgress.day_id == d.id,
            )
        ).scalars().first()

        if i < effective_days:
            if not prog:
                db.add(StudentDayProgress(
                    user_id=user_id,
                    day_id=d.id,
                    plan_id=plan.id,
                    status="completed",
                    prep_completed=True,
                    concepts_completed=True,
                    tasks_completed=True,
                    completed_at=now,
                ))
                changed = True
            elif prog.status != "completed":
                prog.status = "completed"
                prog.concepts_completed = True
                prog.tasks_completed = True
                if not prog.completed_at:
                    prog.completed_at = now
                if not prog.plan_id:
                    prog.plan_id = plan.id
                changed = True
        else:
            # If day was previously synced from plan but step was untoggled, reset status to available
            if prog and prog.status == "completed" and prog.plan_id == plan.id:
                has_reflection = db.execute(
                    select(func.count(StudentReflection.id)).where(
                        StudentReflection.user_id == user_id,
                        StudentReflection.day_id == d.id,
                    )
                ).scalar() or 0
                if has_reflection == 0:
                    prog.status = "available"
                    changed = True

    if changed:
        db.commit()

    return effective_days


def get_todays_drill_summary(db: Session, user_id: int) -> TodaysDrillResponse:
    """Calculates Today's Drill widget for the student dashboard based on active plan and curriculum."""
    latest_plan = db.execute(
        select(Plan).where(Plan.user_id == user_id).order_by(Plan.created_at.desc())
    ).scalars().first()

    if not latest_plan:
        return TodaysDrillResponse(has_active_plan=False)

    # Automatically sync roadmap steps with curriculum days
    sync_plan_steps_to_curriculum(db, user_id, latest_plan.id)

    # Find student profile and domain
    profile = db.execute(
        select(Profile).where(Profile.user_id == user_id)
    ).scalars().first()

    domain_id = profile.domain_id if profile else None
    allow_draft = getattr(settings, "ALLOW_DRAFT_CONTENT", False)

    # Find earliest uncompleted day in the curriculum
    day_stmt = (
        select(CurriculumDay)
        .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
        .options(
            selectinload(CurriculumDay.concepts),
            selectinload(CurriculumDay.tasks),
        )
    )
    if domain_id:
        day_stmt = day_stmt.where(CurriculumWeek.domain_id == domain_id)
    if not allow_draft:
        day_stmt = day_stmt.where(CurriculumWeek.status == "published")

    day_stmt = day_stmt.order_by(CurriculumWeek.week_number.asc(), CurriculumDay.day_number.asc())
    all_days = list(db.execute(day_stmt).scalars().all())

    if not all_days:
        return TodaysDrillResponse(
            has_active_plan=True,
            plan_id=latest_plan.id,
            target_role=latest_plan.target_role,
        )

    # Check progress
    day_ids = [d.id for d in all_days]
    completed_day_ids = set(
        db.execute(
            select(StudentDayProgress.day_id).where(
                StudentDayProgress.user_id == user_id,
                StudentDayProgress.day_id.in_(day_ids),
                StudentDayProgress.status == "completed",
            )
        ).scalars().all()
    )

    current_day = None
    for d in all_days:
        if d.id not in completed_day_ids:
            current_day = d
            break

    if not current_day:
        # All days completed! Show last day
        current_day = all_days[-1]
        day_user_status = "completed"
    else:
        day_user_status = "available"

    # Get week number
    week = db.execute(
        select(CurriculumWeek).where(CurriculumWeek.id == current_day.week_id)
    ).scalars().first()
    week_number = week.week_number if week else 1

    # Count completed concepts and tasks for this day
    concept_ids = [c.id for c in current_day.concepts]
    completed_concepts = 0
    if concept_ids:
        completed_concepts = db.execute(
            select(func.count(StudentConceptProgress.id)).where(
                StudentConceptProgress.user_id == user_id,
                StudentConceptProgress.concept_id.in_(concept_ids),
                StudentConceptProgress.status == "completed",
            )
        ).scalar() or 0

    task_ids = [t.id for t in current_day.tasks]
    completed_tasks = 0
    if task_ids:
        completed_tasks = db.execute(
            select(func.count(StudentTaskAttempt.id)).where(
                StudentTaskAttempt.user_id == user_id,
                StudentTaskAttempt.task_id.in_(task_ids),
                StudentTaskAttempt.is_submitted == True,
            )
        ).scalar() or 0

    # Calculate days elapsed since plan creation to detect pacing
    now = datetime.now(timezone.utc)
    plan_created = latest_plan.created_at
    if plan_created.tzinfo is None:
        plan_created = plan_created.replace(tzinfo=timezone.utc)
    elapsed_days = max(1, (now - plan_created).days + 1)
    target_completed_days = min(len(all_days), elapsed_days)
    actual_completed_days = len(completed_day_ids)

    days_behind = max(0, target_completed_days - actual_completed_days)
    status_label = "behind" if days_behind >= 2 else "on_track"

    return TodaysDrillResponse(
        has_active_plan=True,
        plan_id=latest_plan.id,
        target_role=latest_plan.target_role,
        week_number=week_number,
        day_number=current_day.day_number,
        day_title=current_day.title,
        day_goal=current_day.goal,
        estimated_minutes=current_day.estimated_minutes,
        status=status_label,
        days_behind=days_behind,
        day_status=day_user_status,
        concepts_count=len(current_day.concepts),
        completed_concepts_count=completed_concepts,
        tasks_count=len(current_day.tasks),
        completed_tasks_count=completed_tasks,
    )


def get_student_path_summary(db: Session, user_id: int) -> dict[str, Any] | None:
    """Retrieve or automatically generate the multi-semester learning path for a student."""
    from app.models.user import User
    from app.models.domain import Domain
    from app.models.curriculum_engine import StudentPath, StudentPathSet, CurriculumUnit, Program
    from app.services.curriculum_splitter_service import generate_student_path

    profile = db.execute(
        select(Profile).where(Profile.user_id == user_id)
    ).scalar_one_or_none()

    if not profile:
        return None

    # Check for existing active path
    path = db.execute(
        select(StudentPath)
        .where(StudentPath.student_id == user_id, StudentPath.status == "active")
        .order_by(StudentPath.created_at.desc())
    ).scalars().first()

    # If active path is for a different domain, archive it
    if path and profile.domain_id and path.domain_id != profile.domain_id:
        path.status = "archived"
        path.updated_at = datetime.now(timezone.utc)
        db.flush()
        path = None

    if not path:


        user = db.get(User, user_id)
        college_id = user.college_id if user else None
        target_domain_id = profile.domain_id or 3
        course = profile.course or "BCA"
        p_code = "MCA" if "mca" in course.lower() else "BCA"
        max_yr = 2 if p_code == "MCA" else 3
        clamped_yr = min(max_yr, max(1, profile.year_of_study))

        try:
            path = generate_student_path(
                db=db,
                student_id=user_id,
                domain_id=target_domain_id,
                program_code=p_code,
                year_of_study=clamped_yr,
                college_id=college_id,
            )
        except Exception as exc:
            logger.warning(f"Could not auto-generate student path in summary: {exc}")
            return None

    # Load Domain & Program
    domain = db.get(Domain, path.domain_id)
    program = db.get(Program, path.program_id)

    # Fetch all units for this domain to quickly map unit_ids
    domain_units = {
        u.id: u
        for u in db.execute(
            select(CurriculumUnit).where(CurriculumUnit.domain_id == path.domain_id)
        ).scalars().all()
    }

    # Sort path sets
    sets_sorted = sorted(path.path_sets, key=lambda s: s.set_number)
    current_set_number = 1
    sets_data = []

    for s in sets_sorted:
        if s.status == "unlocked" and current_set_number == 1:
            current_set_number = s.set_number

        unit_list = []
        for uid in (s.unit_ids or []):
            u_obj = domain_units.get(uid)
            if u_obj:
                unit_list.append({
                    "id": u_obj.id,
                    "code": u_obj.code,
                    "title": u_obj.title,
                    "hours": u_obj.hours,
                    "tier": u_obj.tier,
                    "order_index": u_obj.order_index,
                    "week_number": u_obj.order_index + 1,
                    "is_project": u_obj.is_project,
                    "summary": u_obj.summary,
                    "visuals": u_obj.visuals,
                })

        sets_data.append({
            "id": s.id,
            "set_number": s.set_number,
            "hours": s.hours,
            "weekly_hours": s.weekly_hours,
            "status": s.status,
            "unit_ids": s.unit_ids,
            "units": unit_list,
        })

    return {
        "id": path.id,
        "student_id": path.student_id,
        "domain_id": path.domain_id,
        "domain_name": domain.name if domain else "Technical Domain",
        "program_code": program.code if program else "BCA",
        "year_at_start": path.year_at_start,
        "set_count": path.set_count,
        "tiers": path.tiers,
        "status": path.status,
        "current_set_number": current_set_number,
        "sets": sets_data,
    }


def mark_unit_completed(
    db: Session,
    student_id: int,
    unit_id: int,
    score: float | None = 100.0,
) -> Any:
    """Marks a curriculum unit as completed for the student, then automatically evaluates rollover."""
    from app.models.curriculum_engine import StudentUnitProgress

    unit_prog = db.execute(
        select(StudentUnitProgress).where(
            StudentUnitProgress.student_id == student_id,
            StudentUnitProgress.unit_id == unit_id,
        )
    ).scalar_one_or_none()

    now = datetime.now(timezone.utc)
    if not unit_prog:
        unit_prog = StudentUnitProgress(
            student_id=student_id,
            unit_id=unit_id,
            status="completed",
            score=score,
            completed_at=now,
        )
        db.add(unit_prog)
    else:
        unit_prog.status = "completed"
        unit_prog.score = score
        unit_prog.completed_at = now

    db.commit()
    db.refresh(unit_prog)

    # Automatically check and apply rollover if this completed the active set
    evaluate_semester_rollover(db, student_id)
    return unit_prog


def evaluate_semester_rollover(
    db: Session,
    student_id: int,
) -> dict[str, Any]:
    """Evaluates whether all units in the currently active/unlocked semester set are completed.
    If all units in the unlocked set are passed:
      - marks the set as 'completed'
      - unlocks the next set (status = 'unlocked')
      - if the last set was completed, marks the entire StudentPath as 'completed'
    Returns structured status of the rollover check.
    """
    from app.models.curriculum_engine import StudentPath, StudentPathSet, StudentUnitProgress

    path = db.execute(
        select(StudentPath)
        .options(selectinload(StudentPath.path_sets))
        .where(
            StudentPath.student_id == student_id,
            StudentPath.status.in_(["active", "completed"]),
        )
        .order_by(StudentPath.created_at.desc())
    ).scalars().first()

    if not path:
        return {
            "path_id": None,
            "rolled_over": False,
            "message": "No curriculum path found for student.",
            "path_completed": False,
        }

    if path.status == "completed":
        return {
            "path_id": path.id,
            "rolled_over": False,
            "message": "Curriculum path is fully completed.",
            "path_completed": True,
        }

    # Find the current unlocked set
    sets_sorted = sorted(path.path_sets, key=lambda s: s.set_number)
    unlocked_set: StudentPathSet | None = None
    for s in sets_sorted:
        if s.status == "unlocked":
            unlocked_set = s
            break

    if not unlocked_set:
        all_completed = all(s.status == "completed" for s in sets_sorted)
        if all_completed and path.status != "completed":
            path.status = "completed"
            path.updated_at = datetime.now(timezone.utc)
            db.commit()
        return {
            "path_id": path.id,
            "rolled_over": False,
            "message": "All sets are completed or no set is currently unlocked.",
            "path_completed": path.status == "completed",
        }

    # Check completion of all units in this unlocked set
    unit_ids = unlocked_set.unit_ids or []
    if not unit_ids:
        unlocked_set.status = "completed"
        unlocked_set.updated_at = datetime.now(timezone.utc)
        next_set = next((s for s in sets_sorted if s.set_number == unlocked_set.set_number + 1), None)
        if next_set:
            next_set.status = "unlocked"
            next_set.updated_at = datetime.now(timezone.utc)
            path_is_done = False
            msg = f"Set {unlocked_set.set_number} completed and advanced to Set {next_set.set_number}."
        else:
            path.status = "completed"
            path.updated_at = datetime.now(timezone.utc)
            path_is_done = True
            msg = f"Set {unlocked_set.set_number} completed! Curriculum path fully completed."
        db.commit()
        return {
            "path_id": path.id,
            "rolled_over": True,
            "completed_set_number": unlocked_set.set_number,
            "unlocked_set_number": next_set.set_number if next_set else None,
            "path_completed": path_is_done,
            "message": msg,
        }

    # Fetch completed units for student
    completed_unit_ids = set(
        db.execute(
            select(StudentUnitProgress.unit_id).where(
                StudentUnitProgress.student_id == student_id,
                StudentUnitProgress.unit_id.in_(unit_ids),
                StudentUnitProgress.status.in_(["completed", "mastered_by_placement"]),
            )
        ).scalars().all()
    )

    all_units_done = all(uid in completed_unit_ids for uid in unit_ids)

    if not all_units_done:
        pending_count = len(unit_ids) - len(completed_unit_ids)
        return {
            "path_id": path.id,
            "rolled_over": False,
            "current_set_number": unlocked_set.set_number,
            "completed_units_count": len(completed_unit_ids),
            "total_set_units_count": len(unit_ids),
            "pending_units_count": pending_count,
            "message": f"Set {unlocked_set.set_number} has {pending_count} pending unit(s).",
            "path_completed": False,
        }

    # All units done in this set! Advance rollover:
    unlocked_set.status = "completed"
    unlocked_set.updated_at = datetime.now(timezone.utc)

    next_set = next((s for s in sets_sorted if s.set_number == unlocked_set.set_number + 1), None)
    if next_set:
        next_set.status = "unlocked"
        next_set.updated_at = datetime.now(timezone.utc)
        path_is_done = False
        msg = f"Set {unlocked_set.set_number} completed! Advanced to Set {next_set.set_number}."
    else:
        path.status = "completed"
        path.updated_at = datetime.now(timezone.utc)
        path_is_done = True
        msg = f"Set {unlocked_set.set_number} completed! All semester sets in curriculum path mastered."

    db.commit()
    db.refresh(path)

    return {
        "path_id": path.id,
        "rolled_over": True,
        "completed_set_number": unlocked_set.set_number,
        "unlocked_set_number": next_set.set_number if next_set else None,
        "path_completed": path_is_done,
        "message": msg,
    }


