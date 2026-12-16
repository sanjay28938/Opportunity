import logging
import random
import re
import time
from datetime import datetime, timezone
from typing import Any, Literal
from sqlalchemy import select, func, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session, selectinload
from app.models.understanding import UnderstandingAttemptHistory
from app.curriculum.pedagogy_registry import get_curated_pedagogy, SynthesizedSourcePedagogy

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
    StudentPilotFeedback,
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
    StudentPilotFeedbackCreate,
    StudentPilotFeedbackResponse,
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


class CompletionEvidenceRequiredError(ValueError):
    """Raised when a completion action lacks the server-recorded graded
    evidence required by the unified completion rules (Batch F, M-SEC-03).
    Subclasses ValueError so existing handlers keep working; the curriculum
    API maps it to 409 instead of 404."""


def _verified_quick_check_evidence(db: Session, user_id: int, concept_id: str) -> tuple[int, int, int]:
    """Return (distinct passed quick-check questions, total questions, required).

    Reuses the exact thresholds of the unified completion rules in
    _execute_serialized_quick_check_grading (1-question concept needs 1
    distinct correct; multi-question needs >= 2). Thresholds are NOT new.
    """
    total_qc = db.execute(
        select(func.count(QuickCheckQuestion.id)).where(QuickCheckQuestion.concept_id == concept_id)
    ).scalar() or 0
    required = 1 if total_qc <= 1 else 2
    past = db.execute(
        select(UnderstandingAttemptHistory.submission_payload).where(
            UnderstandingAttemptHistory.user_id == user_id,
            UnderstandingAttemptHistory.concept_id == concept_id,
            UnderstandingAttemptHistory.attempt_type == "quick_check",
            UnderstandingAttemptHistory.passed == True,  # noqa: E712
        )
    ).scalars().all()
    distinct: set[int] = set()
    for payload in past:
        if isinstance(payload, dict) and payload.get("question_id") is not None:
            try:
                distinct.add(int(payload["question_id"]))
            except (ValueError, TypeError):
                pass
    return len(distinct), int(total_qc), required

_SQL_TASK_RE = re.compile(
    r"^\s*(?:SELECT|CREATE\s+(?:TABLE|INDEX|VIEW)|INSERT\s+INTO|WITH\s+[A-Za-z_]\w*\s+AS|UPDATE\s+\w+\s+SET|DELETE\s+FROM)\b",
    re.IGNORECASE | re.MULTILINE,
)
_JAVA_CODE_RE = re.compile(
    r"(?m)(?:\b(?:public|private|protected|final)\s+(?:abstract\s+)?(?:class|interface|enum)\s+[A-Z]\w*|\babstract\s+class\s+[A-Z]\w*|^\s*interface\s+[A-Z]\w*\s*\{|\bpublic\s+static\s+void\s+main\b|\bimport\s+java\.|\bSystem\.out\.print)"
)
_PYTHON_CODE_RE = re.compile(
    r"^\s*(?:def\s+[A-Za-z_]\w*\s*\(|class\s+[A-Za-z_]\w*\s*(?:\(|:)|from\s+[A-Za-z_][\w.]*\s+import\s+|if\s+__name__\s*==)",
    re.MULTILINE,
)
_JS_CODE_RE = re.compile(
    r"(?:^\s*(?:function\s+[A-Za-z_$]|const\s+[A-Za-z_$]|let\s+[A-Za-z_$]|var\s+[A-Za-z_$]|export\s+(?:default\s+|function\s+|const\s+|class\s+)|import\s+.+?\s+from\s+['\"])|\bconsole\.log\s*\(|\bclass\s+[A-Z]\w*\s*\{)",
    re.MULTILINE,
)


def _strip_code_comments(starter_code: str) -> str:
    without_block = re.sub(r"/\*[\s\S]*?\*/", "", starter_code)
    return "\n".join(
        line
        for line in without_block.splitlines()
        if line.strip() and not line.lstrip().startswith(("#", "--", "//"))
    )


def _infer_domain_id_from_task_key(task_key: str | None) -> int | None:
    key = (task_key or "").strip().lower()
    if key.startswith("d1_"):
        return 1
    if key.startswith("py_"):
        return 2
    if key.startswith("task_w"):
        return 3
    if key.startswith("task_d4_"):
        return 4
    m = re.match(r"^d(\d+)_", key)
    return int(m.group(1)) if m else None


def resolve_task_runtime_language(
    task_key: str | None,
    task_type: str | None,
    starter_code: str | None = None,
    domain_id: int | None = None,
) -> Literal["python", "javascript", "sql", "java", "spreadsheet"]:
    """Resolves canonical runtime language from explicit metadata and starter syntax only."""
    if task_type == "spreadsheet_analysis":
        return "spreadsheet"
    if task_type == "sql_query":
        return "sql"

    sc = (starter_code or "").strip()
    if sc:
        if _SQL_TASK_RE.search(sc):
            return "sql"
        code_body = _strip_code_comments(sc)
        if code_body:
            if _PYTHON_CODE_RE.search(code_body):
                return "python"
            if _JAVA_CODE_RE.search(code_body):
                return "java"
            if _JS_CODE_RE.search(code_body):
                return "javascript"
        elif re.search(r"^\s*--\s+", sc, re.MULTILINE):
            return "sql"

    effective_domain_id = domain_id if domain_id is not None else _infer_domain_id_from_task_key(task_key)
    if effective_domain_id == 1:
        return "java"
    if effective_domain_id == 3:
        return "javascript"
    return "python"

# Curated Java Visualizer Mapping for Foundational Concepts (Domain 1)
JAVA_VISUALIZER_MAP: dict[str, dict[str, Any]] = {
    # JVM Memory Model (Week 1 Day 1)
    "d1_w1d1_c1": {
        "visualizer": "jvm_memory",
        "alt_text": "Interactive JVM Memory Model: Heap, Metaspace, Stack Frames, and GC regions.",
        "params": {"heap_mb": 512, "eden_mb": 128, "survivor_mb": 32, "tenured_mb": 352},
    },
    "d1_w1d1_c2": {
        "visualizer": "jvm_memory",
        "alt_text": "Interactive JVM Memory Model: Heap, Metaspace, Stack Frames, and GC regions.",
        "params": {"heap_mb": 512, "eden_mb": 128, "survivor_mb": 32, "tenured_mb": 352},
    },
    "d1_w1d1_c3": {
        "visualizer": "jvm_memory",
        "alt_text": "Interactive JVM Memory Model: Heap, Metaspace, Stack Frames, and GC regions.",
        "params": {"heap_mb": 512, "eden_mb": 128, "survivor_mb": 32, "tenured_mb": 352},
    },

    # OOP Objects & Method Dispatch (Week 3 Day 1)
    "d1_w3d1_c1": {
        "visualizer": "oop_objects",
        "alt_text": "Interactive Java OOP & Method Dispatch: Classes, Instance Objects, and Virtual Method Tables.",
        "params": {"inheritance_depth": 2, "show_vtable": True},
    },
    "d1_w3d1_c2": {
        "visualizer": "oop_objects",
        "alt_text": "Interactive Java OOP & Method Dispatch: Classes, Instance Objects, and Virtual Method Tables.",
        "params": {"inheritance_depth": 2, "show_vtable": True},
    },
    "d1_w3d1_c3": {
        "visualizer": "oop_objects",
        "alt_text": "Interactive Java OOP & Method Dispatch: Classes, Instance Objects, and Virtual Method Tables.",
        "params": {"inheritance_depth": 2, "show_vtable": True},
    },

    # HashMap Buckets & Collision Chains (Week 6 Day 1)
    "d1_w6d1_c1": {
        "visualizer": "hashmap_buckets",
        "alt_text": "Interactive HashMap Bucket Array: Hash computation, bucket indexing, and collision linked-list chaining.",
        "params": {"bucket_count": 8, "load_factor": 0.75},
    },
    "d1_w6d1_c2": {
        "visualizer": "hashmap_buckets",
        "alt_text": "Interactive HashMap Bucket Array: Hash computation, bucket indexing, and collision linked-list chaining.",
        "params": {"bucket_count": 8, "load_factor": 0.75},
    },
    "d1_w6d1_c3": {
        "visualizer": "hashmap_buckets",
        "alt_text": "Interactive HashMap Bucket Array: Hash computation, bucket indexing, and collision linked-list chaining.",
        "params": {"bucket_count": 8, "load_factor": 0.75},
    },

    # Exception Propagation & Try-Catch-Finally (Week 11 Days 1 and 2)
    "d1_w11d1_c1": {
        "visualizer": "exception_flow",
        "alt_text": "Interactive Java Exception Flow: Call-stack unwinding, catch block matching, and finally execution.",
        "params": {"exception_type": "ArithmeticException", "is_checked": False},
    },
    "d1_w11d1_c2": {
        "visualizer": "exception_flow",
        "alt_text": "Interactive Java Exception Flow: Call-stack unwinding, catch block matching, and finally execution.",
        "params": {"exception_type": "IOException", "is_checked": True},
    },
    "d1_w11d1_c3": {
        "visualizer": "exception_flow",
        "alt_text": "Interactive Java Exception Flow: Call-stack unwinding, catch block matching, and finally execution.",
        "params": {"exception_type": "ArithmeticException", "is_checked": False},
    },
    "d1_w11d2_c1": {
        "visualizer": "exception_flow",
        "alt_text": "Interactive Java Exception Flow: Call-stack unwinding, catch block matching, and finally execution.",
        "params": {"exception_type": "CustomAppException", "is_checked": True},
    },
    "d1_w11d2_c2": {
        "visualizer": "exception_flow",
        "alt_text": "Interactive Java Exception Flow: Call-stack unwinding, catch block matching, and finally execution.",
        "params": {"exception_type": "RuntimeException", "is_checked": False},
    },

    # Java Multi-Threading & Thread Lifecycle (Week 12 Day 1)
    "d1_w12d1_c1": {
        "visualizer": "thread_timeline",
        "alt_text": "Interactive Java Thread Timeline: NEW, RUNNABLE, BLOCKED, WAITING, and TERMINATED states.",
        "params": {"thread_count": 3, "synchronized_lock": True},
    },
    "d1_w12d1_c2": {
        "visualizer": "thread_timeline",
        "alt_text": "Interactive Java Thread Timeline: NEW, RUNNABLE, BLOCKED, WAITING, and TERMINATED states.",
        "params": {"thread_count": 3, "synchronized_lock": True},
    },
    "d1_w12d1_c3": {
        "visualizer": "thread_timeline",
        "alt_text": "Interactive Java Thread Timeline: NEW, RUNNABLE, BLOCKED, WAITING, and TERMINATED states.",
        "params": {"thread_count": 3, "synchronized_lock": True},
    },
}


def build_short_lesson_and_go_deeper(
    concept_title: str,
    content_blocks: list[dict[str, Any]] | None,
    difficulty: str = "basic",
    concept_id: str | None = None,
) -> tuple[ShortLessonResponse, GoDeeperResponse]:
    """Deterministically transforms raw content_blocks into a clean, digestible Short Lesson
    and an expandable/collapsible Go Deeper (Deep Dive) technical module.
    Works seamlessly across all 4 domains and 3,000+ concepts with 0 AI calls.
    """
    # Check Curated Pedagogy Registry first (foundational concepts across Domains 1-4)
    curated = get_curated_pedagogy(concept_id)
    if curated:
        working_example = ShortLessonExample(
            title=curated.working_example.get("title") or f"{concept_title} Implementation",
            code=curated.working_example.get("code") or "",
            explanation=curated.working_example.get("explanation"),
            expected_output=curated.working_example.get("expected_output"),
        )
        visualizer = ShortLessonVisualizer(
            visualizer=curated.visualizer_kind,
            alt_text=f"Interactive visualization of {concept_title}",
            params=curated.visualizer_params,
            steps=[],
        )
        short_lesson = ShortLessonResponse(
            definition=curated.definition,
            mental_model=curated.mental_model,
            working_example=working_example,
            visualizer=visualizer,
            takeaways=curated.key_takeaways,
        )
        runtime_internals = [
            f"Execution runtime behavior and state lifecycle for {concept_title}.",
            "Memory model allocations and pointer invariants across execution boundaries.",
            "Thread-safety and concurrency considerations under peak load.",
        ]
        edge_cases = [
            CornerCaseItem(
                case_or_mistake=m["misconception"],
                why_it_happens=m["truth"],
                defensive_solution=m["correction"],
            )
            for m in curated.common_misconceptions
        ]
        interview_qa = [
            InterviewQAItem(
                question=f"How does {concept_title} work internally and what are its key trade-offs?",
                answer=f"{curated.definition} Key invariants: {', '.join(curated.key_takeaways[:2])}",
            )
        ]
        go_deeper = GoDeeperResponse(
            runtime_internals=runtime_internals,
            corner_cases_and_mistakes=edge_cases,
            interview_qa=interview_qa,
        )
        return short_lesson, go_deeper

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
    if concept_id and concept_id in JAVA_VISUALIZER_MAP:
        curated = JAVA_VISUALIZER_MAP[concept_id]
        visualizer = ShortLessonVisualizer(
            visualizer=curated["visualizer"],
            alt_text=curated["alt_text"],
            params=curated.get("params") or {},
            steps=curated.get("steps") or [],
        )
    elif visual_blocks:
        vis = visual_blocks[0]
        visualizer = ShortLessonVisualizer(
            visualizer=vis.get("visualizer") or "variable_reference_memory",
            alt_text=vis.get("alt_text") or f"Visual execution flow for {concept_title}",
            params=vis.get("params") or {},
            steps=vis.get("steps") or [],
        )
    elif concept_id and concept_id.startswith("d1_"):
        visualizer = ShortLessonVisualizer(
            visualizer="code_trace",
            alt_text=f"Step-by-step Java code trace for {concept_title}",
            params={},
            steps=[],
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


def _is_domain_student_accessible(db: Session, domain_id: int) -> bool:
    """Returns True when a domain is active/enrollable for students."""
    from app.services.domain_registry import get_domain_registry_entry

    entry = get_domain_registry_entry(domain_id)
    if entry is not None:
        return bool(entry.is_enrollable and entry.curriculum_ready)

    from app.models.domain import Domain
    from app.services.profile_service import is_domain_in_authoring

    domain = db.execute(select(Domain).where(Domain.id == domain_id)).scalar_one_or_none()
    if domain and is_domain_in_authoring(domain.name):
        return False
    return True


def _resolve_allow_draft(allow_draft: bool | None) -> bool:
    if allow_draft is None:
        return bool(getattr(settings, "ALLOW_DRAFT_CONTENT", False))
    return bool(allow_draft)


def is_week_published_for_student(
    week: CurriculumWeek | None,
    *,
    allow_draft: bool | None = None,
    db: Session | None = None,
) -> bool:
    """Checks whether a CurriculumWeek is visible under the student publication policy."""
    if not week:
        return False
    if _resolve_allow_draft(allow_draft):
        return True
    if db is not None and not _is_domain_student_accessible(db, week.domain_id):
        return False
    return getattr(week, "status", None) == "published"


def is_day_published_for_student(
    day: CurriculumDay | None,
    week: CurriculumWeek | None = None,
    *,
    allow_draft: bool | None = None,
    db: Session | None = None,
) -> bool:
    """Checks whether both parent CurriculumWeek and CurriculumDay are published for students."""
    if not day:
        return False
    parent_week = week or getattr(day, "week", None)
    if parent_week is None and db is not None:
        parent_week = db.execute(
            select(CurriculumWeek).where(CurriculumWeek.id == day.week_id)
        ).scalar_one_or_none()
    if not is_week_published_for_student(parent_week, allow_draft=allow_draft, db=db):
        return False
    if _resolve_allow_draft(allow_draft):
        return True
    return getattr(day, "status", None) == "published"


def is_concept_published_for_student(
    concept: Concept | None,
    day: CurriculumDay | None = None,
    week: CurriculumWeek | None = None,
    *,
    allow_draft: bool | None = None,
    db: Session | None = None,
) -> bool:
    """Checks whether a Concept is non-archived and published along with its parent Day and Week."""
    if not concept:
        return False
    concept_status = getattr(concept, "status", None)
    if concept_status == "archived":
        return False
    parent_day = day or getattr(concept, "day", None)
    if parent_day is None and db is not None:
        parent_day = db.execute(
            select(CurriculumDay).where(CurriculumDay.id == concept.day_id)
        ).scalar_one_or_none()
    if not is_day_published_for_student(parent_day, week=week, allow_draft=allow_draft, db=db):
        return False
    if _resolve_allow_draft(allow_draft):
        return True
    return concept_status == "published"


def get_published_concept_for_student(
    db: Session,
    concept_id: str,
    *,
    allow_draft: bool | None = None,
) -> Concept | None:
    """Returns Concept only if it satisfies student-facing publication policy."""
    concept = db.execute(select(Concept).where(Concept.id == concept_id)).scalar_one_or_none()
    if not concept:
        return None
    if not is_concept_published_for_student(concept, allow_draft=allow_draft, db=db):
        return None
    return concept


def get_published_day_for_student(
    db: Session,
    day_id: int,
    *,
    allow_draft: bool | None = None,
) -> CurriculumDay | None:
    """Returns CurriculumDay only if both parent week and day satisfy student publication policy."""
    day = db.execute(select(CurriculumDay).where(CurriculumDay.id == day_id)).scalar_one_or_none()
    if not day:
        return None
    if not is_day_published_for_student(day, allow_draft=allow_draft, db=db):
        return None
    return day


def get_published_task_for_student(
    db: Session,
    task_id: int,
    *,
    allow_draft: bool | None = None,
) -> DayTask | None:
    """Returns DayTask only if its parent day and week satisfy student publication policy."""
    task = db.execute(select(DayTask).where(DayTask.id == task_id)).scalar_one_or_none()
    if not task:
        return None
    if not get_published_day_for_student(db, task.day_id, allow_draft=allow_draft):
        return None
    return task


def get_curriculum_weeks_for_student(
    db: Session,
    user_id: int,
    domain_id: int,
    allow_draft: bool | None = None,
) -> list[CurriculumWeekResponse]:
    """Retrieves all weeks for a domain with student's progress and day unlock statuses."""
    allow_draft = _resolve_allow_draft(allow_draft)

    if not allow_draft and not _is_domain_student_accessible(db, domain_id):
        return []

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

    def _day_visible(d: CurriculumDay) -> bool:
        return allow_draft or getattr(d, "status", None) == "published"

    def _concept_visible(c: Concept) -> bool:
        status_val = getattr(c, "status", None)
        if allow_draft:
            return status_val != "archived"
        return status_val == "published"

    # Get student day progress only for student-visible days
    day_ids = [d.id for w in weeks for d in w.days if _day_visible(d)]
    progress_map: dict[int, StudentDayProgress] = {}
    if day_ids:
        p_stmt = select(StudentDayProgress).where(
            StudentDayProgress.user_id == user_id,
            StudentDayProgress.day_id.in_(day_ids),
        )
        for p in db.execute(p_stmt).scalars().all():
            progress_map[p.day_id] = p

    # Get student concept progress only for student-visible concepts
    concept_ids = [
        c.id
        for w in weeks
        for d in w.days
        if _day_visible(d)
        for c in d.concepts
        if _concept_visible(c)
    ]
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

    from app.models.user import User
    from app.services import admission_service

    student_obj = db.get(User, user_id)
    college_id_for_user = student_obj.college_id if (student_obj and student_obj.role == "student") else None
    is_student = bool(student_obj and student_obj.role == "student")

    for w in weeks:
        week_set_unlocked = True
        if is_student:
            week_set_num = admission_service.map_week_number_to_set_number(
                db, user_id=user_id, domain_id=domain_id, week_number=w.week_number
            )
            week_set_unlocked, _ = admission_service.is_set_unlocked_for_student(
                db,
                user_id=user_id,
                college_id=college_id_for_user,
                domain_id=domain_id,
                set_number=week_set_num,
            )

        days_resp: list[CurriculumDayResponse] = []
        sorted_days = sorted((d for d in w.days if _day_visible(d)), key=lambda d: d.day_number)

        for d in sorted_days:
            prog = progress_map.get(d.id)
            if not week_set_unlocked:
                day_status = "locked"
                prev_day_completed = False
            elif prog and prog.status == "completed":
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

            active_concepts = [c for c in d.concepts if _concept_visible(c)]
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
                for c in sorted(active_concepts, key=lambda c: c.order_index)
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

        if not allow_draft and not days_resp:
            continue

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
    allow_draft = _resolve_allow_draft(allow_draft)

    if not allow_draft and not _is_domain_student_accessible(db, domain_id):
        return None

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
        stmt = stmt.where(
            CurriculumWeek.status == "published",
            CurriculumDay.status == "published",
        )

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

    active_concepts = [
        c
        for c in day.concepts
        if (allow_draft and getattr(c, "status", None) != "archived")
        or (not allow_draft and getattr(c, "status", None) == "published")
    ]
    concept_ids = [c.id for c in active_concepts]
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
    sorted_concepts = sorted(active_concepts, key=lambda c: c.order_index)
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
            concept_id=c.id,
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
                domain_id=domain_id,
                language=resolve_task_runtime_language(
                    task_key=t.task_key,
                    task_type=t.task_type,
                    starter_code=t.starter_code,
                    domain_id=domain_id,
                ),
                unlocked_hints=unlocked_hints,
                reference_solution=ref_sol,
            )
        )

    if day_prog:
        day_user_status = day_prog.status
    else:
        # Check if previous published day is completed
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
        if not allow_draft:
            prev_day_stmt = prev_day_stmt.where(
                CurriculumWeek.status == "published",
                CurriculumDay.status == "published",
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
    """Marks a concept as completed for the student.

    SECURITY (M-SEC-03, Batch F): completion requires server-recorded graded
    evidence under the existing unified rules. Concepts with no quick-check
    questions may still be marked viewed-complete (matches the plan-step
    gate's has-quick-check logic); concepts WITH quick checks require the
    distinct-passed threshold before status can become "completed" here.
    Historical "completed" rows are never downgraded by this check.
    """
    concept = get_published_concept_for_student(db, concept_id)
    if not concept:
        raise ValueError(f"Concept '{concept_id}' not found.")

    _distinct, _total_qc, _required = _verified_quick_check_evidence(db, user_id, concept_id)
    if _total_qc > 0 and _distinct < _required:
        raise CompletionEvidenceRequiredError(
            "Concept completion requires passing quick-check evidence first."
        )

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


def _execute_serialized_quick_check_grading(
    db: Session,
    user_id: int,
    question_id: int,
    selected_option_index: int,
) -> QuickCheckQuestionGradedResult:
    """Internal serialized grading execution within an active write-locked transaction."""
    q = db.execute(
        select(QuickCheckQuestion).where(QuickCheckQuestion.id == question_id)
    ).scalar_one_or_none()
    if not q or not get_published_concept_for_student(db, q.concept_id):
        raise ValueError(f"Question with ID {question_id} not found.")

    is_correct = (selected_option_index == q.correct_option_index)
    now = datetime.now(timezone.utc)

    # 1. Record attempt history with attempt_type="quick_check" (strictly isolated from CUI prediction)
    attempt = UnderstandingAttemptHistory(
        user_id=user_id,
        concept_id=q.concept_id,
        attempt_type="quick_check",
        score=1.0 if is_correct else 0.0,
        passed=is_correct,
        submission_payload={"question_id": q.id, "selected_option_index": selected_option_index},
        feedback_details={"correct_option_index": q.correct_option_index, "explanation": q.explanation},
        attempted_at=now,
    )
    db.add(attempt)
    db.flush()

    # 2. Aggregate distinct verified correctly answered question IDs for this concept
    past_records = db.execute(
        select(UnderstandingAttemptHistory.submission_payload)
        .where(
            UnderstandingAttemptHistory.user_id == user_id,
            UnderstandingAttemptHistory.concept_id == q.concept_id,
            UnderstandingAttemptHistory.attempt_type == "quick_check",
            UnderstandingAttemptHistory.passed == True,
        )
    ).scalars().all()

    distinct_correct_qids: set[int] = set()
    for payload in past_records:
        if isinstance(payload, dict) and "question_id" in payload and payload["question_id"] is not None:
            try:
                distinct_correct_qids.add(int(payload["question_id"]))
            except (ValueError, TypeError):
                pass

    distinct_verified_score = len(distinct_correct_qids)

    # 3. Count total available quick check questions for this concept
    total_qc = db.execute(
        select(func.count(QuickCheckQuestion.id))
        .where(QuickCheckQuestion.concept_id == q.concept_id)
    ).scalar() or 1

    # 4. Fetch or create StudentConceptProgress
    prog = db.execute(
        select(StudentConceptProgress).where(
            StudentConceptProgress.user_id == user_id,
            StudentConceptProgress.concept_id == q.concept_id,
        )
    ).scalar_one_or_none()

    if not prog:
        prog = StudentConceptProgress(
            user_id=user_id,
            concept_id=q.concept_id,
            status="in_progress",
            blocks_viewed=True,
            quick_check_attempts=1,
            quick_check_score=distinct_verified_score,
        )
        db.add(prog)
        db.flush()
    else:
        prog.quick_check_attempts += 1
        if distinct_verified_score > prog.quick_check_score:
            prog.quick_check_score = distinct_verified_score

    # 5. Apply UNIFIED COMPLETION RULES:
    # Rule A: Immutable completed status: once completed, stays completed
    if prog.status != "completed":
        # Rule B: An incorrect answer NEVER triggers completion
        if is_correct:
            # Rule C: 1-question concept completes on 1 distinct correct answer
            if total_qc == 1:
                if distinct_verified_score >= 1:
                    prog.status = "completed"
                    prog.completed_at = now
            # Rule D: Multi-question concept strictly requires >= 2 distinct verified correct questions
            else:
                if distinct_verified_score >= 2:
                    prog.status = "completed"
                    prog.completed_at = now
                elif prog.quick_check_attempts >= 2 and distinct_verified_score < 2:
                    prog.status = "needs_revision"
        else:
            # Incorrect submission
            if prog.quick_check_attempts >= 2 and distinct_verified_score < 2:
                prog.status = "needs_revision"

    return QuickCheckQuestionGradedResult(
        question_id=q.id,
        selected_option_index=selected_option_index,
        correct_option_index=q.correct_option_index,
        is_correct=is_correct,
        explanation=q.explanation,
        distinct_score=distinct_verified_score,
        legacy_score=prog.quick_check_score,
        is_completed=(prog.status == "completed"),
    )


def grade_quick_check_answer_with_retry(
    db: Session,
    user_id: int,
    question_id: int,
    selected_option_index: int,
    max_retries: int = 5,
) -> QuickCheckQuestionGradedResult:
    """Grades a quick check question with SQLite BEGIN IMMEDIATE transaction serialization and retry."""
    q_pre = db.execute(
        select(QuickCheckQuestion).where(QuickCheckQuestion.id == question_id)
    ).scalar_one_or_none()
    if not q_pre or not get_published_concept_for_student(db, q_pre.concept_id):
        raise ValueError(f"Question with ID {question_id} not found.")

    last_err = None
    for attempt in range(max_retries):
        try:
            bind = db.get_bind()
            if bind.dialect.name == "sqlite":
                if attempt > 0 and db.in_transaction():
                    db.rollback()
                if not db.in_transaction():
                    try:
                        db.execute(text("BEGIN IMMEDIATE"))
                    except OperationalError as oe:
                        err_msg = str(oe).lower()
                        if "cannot start a transaction within a transaction" in err_msg:
                            pass
                        elif "locked" in err_msg or "busy" in err_msg:
                            raise
                        else:
                            raise

            result = _execute_serialized_quick_check_grading(
                db=db,
                user_id=user_id,
                question_id=question_id,
                selected_option_index=selected_option_index,
            )
            db.commit()
            return result
        except OperationalError as exc:
            err_msg = str(exc).lower()
            if "locked" in err_msg or "busy" in err_msg:
                last_err = exc
                try:
                    db.rollback()
                except Exception:
                    pass
                backoff = 0.05 * (2 ** attempt) + random.uniform(0.01, 0.05)
                time.sleep(backoff)
                continue
            try:
                db.rollback()
            except Exception:
                pass
            raise
        except Exception:
            try:
                db.rollback()
            except Exception:
                pass
            raise

    if last_err:
        raise last_err
    raise RuntimeError("Failed to grade quick check after maximum retries.")


def grade_quick_check_answer(
    db: Session,
    user_id: int,
    question_id: int,
    selected_option_index: int,
) -> QuickCheckQuestionGradedResult:
    """Grades a quick check question server-side without exposing correct_option_index in advance."""
    return grade_quick_check_answer_with_retry(
        db=db,
        user_id=user_id,
        question_id=question_id,
        selected_option_index=selected_option_index,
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
    task = get_published_task_for_student(db, task_id)
    if not task:
        raise ValueError(f"Task with ID {task_id} not found.")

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
    """Submits a student's solution or drill attempt.

    SECURITY (M-SEC-03, Batch F): a text submission is recorded as submitted
    (practice evidence) but is NOT a graded pass — self_check_passed is never
    fabricated here. The reference solution is revealed only after a genuine
    graded pass exists on this attempt, or for spreadsheet/guided tasks whose
    existing design is compare-against-reference after saving a draft.
    Previously graded values (auto_grade_score / self_check_passed) are
    preserved across later text edits and never downgraded by this path.
    """
    task = get_published_task_for_student(db, task_id)
    if not task:
        raise ValueError(f"Task with ID {task_id} not found.")

    attempt = db.execute(
        select(StudentTaskAttempt).where(
            StudentTaskAttempt.user_id == user_id,
            StudentTaskAttempt.task_id == task_id,
        )
    ).scalar_one_or_none()

    now = datetime.now(timezone.utc)
    prior_graded_pass = bool(attempt and attempt.self_check_passed)
    is_guided_spreadsheet = (task.task_type or "") == "spreadsheet_analysis"
    if not attempt:
        attempt = StudentTaskAttempt(
            user_id=user_id,
            task_id=task_id,
            attempt_text=attempt_text,
            unlocked_hint_level=0,
            is_submitted=True,
            submitted_at=now,
            self_check_passed=False,
        )
        db.add(attempt)
    else:
        attempt.attempt_text = attempt_text
        attempt.is_submitted = True
        attempt.submitted_at = now
        # Deliberately do NOT overwrite self_check_passed/auto_grade_score:
        # only the graded submission path may set them.

    db.commit()
    db.refresh(attempt)

    reveal_reference = prior_graded_pass or is_guided_spreadsheet
    return TaskAttemptResponse(
        task_id=task.id,
        attempt_text=attempt.attempt_text,
        unlocked_hint_level=attempt.unlocked_hint_level,
        is_submitted=True,
        reference_solution=task.reference_solution if reveal_reference else None,
        auto_grade_score=attempt.auto_grade_score,
        self_check_passed=attempt.self_check_passed,
    )


def _is_spreadsheet_task_or_language(task: DayTask, language: str | None) -> bool:
    """Returns True when a task or requested runtime represents a spreadsheet formula task."""
    return getattr(task, "task_type", None) == "spreadsheet_analysis" or (language or "").strip().lower() in (
        "spreadsheet",
        "excel",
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
    task = get_published_task_for_student(db, task_id)
    if not task:
        raise ValueError(f"Task with ID {task_id} not found.")

    if _is_spreadsheet_task_or_language(task, language):
        return CodeRunResult(
            status="unsupported",
            stdout="",
            stderr=(
                "Automated Excel/spreadsheet formula execution is not available in the code sandbox. "
                "Use Guided Formula Submission to save your formulas and compare them against the reference solution."
            ),
            exit_code=0,
            execution_time_ms=0.0,
            error_detail="Spreadsheet formula execution is unsupported; guided formula comparison mode is active.",
        )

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
    confidence: float | None = None,
) -> TaskGradeResult:
    """Grades student code in sandbox, records attempt metrics, and reveals reference solution if passed/submitted."""
    task = get_published_task_for_student(db, task_id)
    if not task:
        raise ValueError(f"Task with ID {task_id} not found.")

    if _is_spreadsheet_task_or_language(task, language):
        grade_res = {
            "status": "unsupported",
            "passed": False,
            "score": 0.0,
            "stdout": "",
            "stderr": "Automated Excel/spreadsheet formula grading is not available in the code sandbox.",
            "expected_output": task.expected_output,
            "actual_output": None,
            "feedback": (
                "Spreadsheet/Excel formula tasks are non-executable guided exercises because no Excel evaluator is installed. "
                "Save your formula draft via Guided Submission to inspect and compare against the reference formulas."
            ),
            "execution_time_ms": 0.0,
        }
    else:
        grade_res = grade_task_submission(task, code, language=language)

    attempt = db.execute(
        select(StudentTaskAttempt).where(
            StudentTaskAttempt.user_id == user_id,
            StudentTaskAttempt.task_id == task_id,
        )
    ).scalar_one_or_none()

    now = datetime.now(timezone.utc)
    is_infrastructure_failure = grade_res.get("status") in (
        "environment_unavailable",
        "timeout",
        "error",
        "unsupported",
    )

    if not attempt:
        attempt = StudentTaskAttempt(
            user_id=user_id,
            task_id=task_id,
            attempt_text=code,
            unlocked_hint_level=0,
            is_submitted=(not is_infrastructure_failure),
            auto_grade_score=grade_res["score"] if not is_infrastructure_failure else None,
            self_check_passed=grade_res["passed"] if not is_infrastructure_failure else False,
            submitted_at=now if not is_infrastructure_failure else None,
        )
        db.add(attempt)
    else:
        # Preserve student typed code so learning work is never lost
        attempt.attempt_text = code
        # Only update submission flag and auto-grade score if evaluation was genuine pedagogic grading
        if not is_infrastructure_failure:
            attempt.is_submitted = True
            attempt.auto_grade_score = grade_res["score"]
            attempt.self_check_passed = grade_res["passed"]
            attempt.submitted_at = now

    raw_score = float(grade_res.get("score", 100.0 if grade_res.get("passed") else 0.0))
    norm_score = raw_score / 100.0 if raw_score > 1.0 else max(0.0, min(1.0, raw_score))

    calib = None
    if confidence is not None:
        from app.services.understanding_service import compute_single_attempt_calibration
        calib = compute_single_attempt_calibration(confidence, norm_score)

    # Emit genuine CUI understanding evidence based on task type and performance
    if not is_infrastructure_failure and task.requires_concepts:
        from app.services.understanding_service import record_understanding_evidence
        for cid in task.requires_concepts:
            if task.task_type in (
                "write_code",
                "mini_build",
                "sql_query",
                "data_analysis",
                "spreadsheet_analysis",
                "dashboard_design",
                "systems_integration",
                "full_stack_build",
            ):
                if grade_res["passed"] and len(code.strip()) >= 5:
                    if code.strip() != (task.starter_code or "").strip():
                        hint_lvl = attempt.unlocked_hint_level or 0
                        transfer_score = None
                        if hint_lvl in (0, 1):
                            transfer_score = norm_score
                        elif hint_lvl == 2:
                            transfer_score = round(norm_score * 0.90, 4)
                        # hint_lvl >= 3: strictly disqualifying

                        if transfer_score is not None:
                            sub_payload = {"task_id": task.id, "hint_level": hint_lvl}
                            if calib:
                                sub_payload["calibration"] = calib
                            record_understanding_evidence(
                                db=db,
                                user_id=user_id,
                                concept_id=cid,
                                attempt_type="transfer",
                                score=transfer_score,
                                passed=True,
                                submission_payload=sub_payload,
                                feedback_details=grade_res,
                            )
            elif task.task_type == "debug":
                if grade_res["passed"]:
                    hint_lvl = attempt.unlocked_hint_level or 0
                    debug_score = None
                    if hint_lvl in (0, 1):
                        debug_score = norm_score
                    elif hint_lvl == 2:
                        debug_score = round(norm_score * 0.90, 4)
                    # hint_lvl >= 3: strictly disqualifying

                    if debug_score is not None:
                        sub_payload = {"task_id": task.id, "hint_level": hint_lvl}
                        if calib:
                            sub_payload["calibration"] = calib
                        record_understanding_evidence(
                            db=db,
                            user_id=user_id,
                            concept_id=cid,
                            attempt_type="debug",
                            score=debug_score,
                            passed=True,
                            submission_payload=sub_payload,
                            feedback_details=grade_res,
                        )
            elif task.task_type == "predict_output":
                pred_passed = grade_res["passed"]
                sub_payload = {"task_id": task.id, "prediction": code}
                if calib:
                    sub_payload["calibration"] = calib
                record_understanding_evidence(
                    db=db,
                    user_id=user_id,
                    concept_id=cid,
                    attempt_type="prediction",
                    score=1.0 if pred_passed else 0.0,
                    passed=pred_passed,
                    submission_payload=sub_payload,
                    feedback_details=grade_res,
                )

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
        calibration=calib,
    )


def save_student_reflection(
    db: Session,
    user_id: int,
    day_id: int,
    what_learned: str,
    what_confused: str,
) -> StudentReflectionResponse:
    """Saves student daily reflection and updates StudentDayProgress status."""
    day = get_published_day_for_student(db, day_id)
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

    # Update or create StudentDayProgress.
    # SECURITY (M-SEC-03, Batch F): saving a reflection records the reflection
    # only — it must not fabricate day completion. Day completion is derived
    # from server-recorded evidence (all published day concepts completed +
    # a submitted task attempt for the day). An already-completed historical
    # day is never downgraded (immutable completed rule).
    day_concept_ids = db.execute(
        select(Concept.id).where(Concept.day_id == day_id, Concept.status == "published")
    ).scalars().all()
    concepts_done = bool(day_concept_ids) and all(
        (p := db.execute(
            select(StudentConceptProgress).where(
                StudentConceptProgress.user_id == user_id,
                StudentConceptProgress.concept_id == cid,
            )
        ).scalar_one_or_none()) is not None and p.status == "completed"
        for cid in day_concept_ids
    )
    day_task_ids = db.execute(
        select(DayTask.id).where(DayTask.day_id == day_id)
    ).scalars().all()
    tasks_done = bool(day_task_ids) and db.execute(
        select(StudentTaskAttempt).where(
            StudentTaskAttempt.user_id == user_id,
            StudentTaskAttempt.task_id.in_(day_task_ids),
            StudentTaskAttempt.is_submitted == True,  # noqa: E712
        )
    ).scalars().first() is not None
    derived_complete = concepts_done and tasks_done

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
            status="completed" if derived_complete else "in_progress",
            prep_completed=True,
            concepts_completed=concepts_done,
            tasks_completed=tasks_done,
            completed_at=now if derived_complete else None,
        )
        db.add(day_prog)
    elif day_prog.status != "completed":
        day_prog.status = "completed" if derived_complete else "in_progress"
        day_prog.prep_completed = True
        day_prog.concepts_completed = concepts_done
        day_prog.tasks_completed = tasks_done
        day_prog.completed_at = now if derived_complete else None

    db.commit()
    db.refresh(reflection)

    return StudentReflectionResponse(
        day_id=reflection.day_id,
        what_learned=reflection.what_learned,
        what_confused=reflection.what_confused,
        created_at=reflection.created_at,
    )


def save_student_pilot_feedback(
    db: Session,
    user_id: int,
    day_id: int,
    payload: StudentPilotFeedbackCreate,
) -> StudentPilotFeedbackResponse:
    """Saves or updates daily pilot feedback across the 9 dimensions for a student and day."""
    day = get_published_day_for_student(db, day_id)
    if not day:
        raise ValueError(f"Day with ID {day_id} not found.")

    week = db.execute(select(CurriculumWeek).where(CurriculumWeek.id == day.week_id)).scalar_one_or_none()
    domain_id = week.domain_id if week else 1

    feedback = db.execute(
        select(StudentPilotFeedback).where(
            StudentPilotFeedback.user_id == user_id,
            StudentPilotFeedback.day_id == day_id,
        )
    ).scalar_one_or_none()

    now = datetime.now(timezone.utc)
    if not feedback:
        feedback = StudentPilotFeedback(
            user_id=user_id,
            domain_id=domain_id,
            day_id=day_id,
            lesson_clarity=payload.lesson_clarity,
            topic_difficulty=payload.topic_difficulty,
            practical_usefulness=payload.practical_usefulness,
            task_difficulty=payload.task_difficulty,
            hints_quality=payload.hints_quality,
            evaluation_feedback_quality=payload.evaluation_feedback_quality,
            concept_confidence=payload.concept_confidence,
            technical_problems=payload.technical_problems,
            suggestions=payload.suggestions,
            created_at=now,
            updated_at=now,
        )
        db.add(feedback)
    else:
        feedback.domain_id = domain_id
        feedback.lesson_clarity = payload.lesson_clarity
        feedback.topic_difficulty = payload.topic_difficulty
        feedback.practical_usefulness = payload.practical_usefulness
        feedback.task_difficulty = payload.task_difficulty
        feedback.hints_quality = payload.hints_quality
        feedback.evaluation_feedback_quality = payload.evaluation_feedback_quality
        feedback.concept_confidence = payload.concept_confidence
        feedback.technical_problems = payload.technical_problems
        feedback.suggestions = payload.suggestions
        feedback.updated_at = now

    db.commit()
    db.refresh(feedback)
    return StudentPilotFeedbackResponse.model_validate(feedback)


def get_student_pilot_feedback(
    db: Session,
    user_id: int,
    day_id: int,
) -> StudentPilotFeedbackResponse | None:
    """Retrieves student pilot feedback for a specific day, preserving strict student data isolation."""
    day = get_published_day_for_student(db, day_id)
    if not day:
        return None
    feedback = db.execute(
        select(StudentPilotFeedback).where(
            StudentPilotFeedback.user_id == user_id,
            StudentPilotFeedback.day_id == day_id,
        )
    ).scalar_one_or_none()
    if not feedback:
        return None
    return StudentPilotFeedbackResponse.model_validate(feedback)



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

    allow_draft = _resolve_allow_draft(None)
    if not allow_draft and not _is_domain_student_accessible(db, domain_id):
        return 0
    day_stmt = (
        select(CurriculumDay)
        .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
        .where(CurriculumWeek.domain_id == domain_id)
    )
    if not allow_draft:
        day_stmt = day_stmt.where(
            CurriculumWeek.status == "published",
            CurriculumDay.status == "published",
        )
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
    allow_draft = _resolve_allow_draft(None)

    if domain_id and not allow_draft and not _is_domain_student_accessible(db, domain_id):
        return TodaysDrillResponse(
            has_active_plan=True,
            plan_id=latest_plan.id,
            target_role=latest_plan.target_role,
            status="on_track",
        )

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
        day_stmt = day_stmt.where(
            CurriculumWeek.status == "published",
            CurriculumDay.status == "published",
        )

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
    active_concepts = [
        c
        for c in current_day.concepts
        if (allow_draft and getattr(c, "status", None) != "archived")
        or (not allow_draft and getattr(c, "status", None) == "published")
    ]
    concept_ids = [c.id for c in active_concepts]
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
        concepts_count=len(active_concepts),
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

    # Sort path sets and overlay college-level release states
    from app.services import admission_service

    owner_user = db.get(User, user_id)
    owner_college_id = owner_user.college_id if owner_user else None

    sets_sorted = sorted(path.path_sets, key=lambda s: s.set_number)
    current_set_number = 1
    sets_data = []
    first_unlocked_found = False

    for s in sets_sorted:
        effective_status = s.status
        if owner_user and owner_user.role == "student":
            college_st = admission_service.get_effective_set_status_for_college(
                db, owner_college_id, path.domain_id, s.set_number
            )
            if college_st["has_explicit_override"]:
                if s.status == "completed" and college_st["effective_unlocked"]:
                    effective_status = "completed"
                elif college_st["effective_unlocked"]:
                    effective_status = "unlocked"
                else:
                    effective_status = college_st["status"]
        if effective_status == "unlocked" and not first_unlocked_found:
            current_set_number = s.set_number
            first_unlocked_found = True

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
            "status": effective_status,
            "unit_ids": s.unit_ids,
            "units": unit_list,
        })

    from app.services.profile_service import (
        compute_semester_planning_metrics,
        get_profile_academic_context,
    )

    acad_ctx = get_profile_academic_context(db, user_id)
    sem_metrics = compute_semester_planning_metrics(
        course=profile.course,
        degree_duration_years=profile.degree_duration_years,
        current_semester=profile.current_semester,
        hours_per_week=profile.hours_per_week,
        usable_weeks_per_semester=acad_ctx["usable_weeks_per_semester"],
    )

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
        "current_semester": profile.current_semester,
        "degree_duration_years": sem_metrics["degree_duration_years"],
        "total_semesters": sem_metrics["total_semesters"],
        "remaining_semesters": sem_metrics["remaining_semesters"],
        "weekly_study_hours": profile.hours_per_week,
        "usable_weeks_per_semester": sem_metrics["usable_weeks_per_semester"],
        "available_study_hours_per_semester": sem_metrics["available_study_hours_per_semester"],
        "calendar_months_per_semester": sem_metrics["calendar_months_per_semester"],
        "calendar_weeks_per_semester": sem_metrics["calendar_weeks_per_semester"],
        "starting_knowledge": acad_ctx["starting_knowledge"],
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


