from datetime import datetime
from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field


# ============================================================================
# 1. CONTENT BLOCKS (Validated Concept Blocks)
# ============================================================================

class PointsSubItem(BaseModel):
    text: str = Field(..., min_length=2)
    subpoints: list[str] = Field(default_factory=list)


class PointsBlock(BaseModel):
    type: Literal["points"] = "points"
    items: list[PointsSubItem] = Field(..., min_length=1)


class ExampleBlock(BaseModel):
    type: Literal["example"] = "example"
    title: str = Field(..., min_length=2)
    explanation: str = Field(..., min_length=5)
    code: str | None = None
    output: str | None = None


class ProgramStep(BaseModel):
    line: int = Field(..., ge=1)
    explanation: str = Field(..., min_length=3)


class ProgramBlock(BaseModel):
    type: Literal["program"] = "program"
    title: str = Field(..., min_length=2)
    goal: str = Field(..., min_length=5)
    code: str = Field(..., min_length=5)
    expected_output: str = Field(..., min_length=1)
    steps: list[ProgramStep] = Field(..., min_length=1)


class VisualStep(BaseModel):
    caption: str = Field(..., min_length=3)
    op: str | None = None
    value: Any = None


class VisualBlock(BaseModel):
    type: Literal["visual"] = "visual"
    visualizer: str = Field(..., min_length=2)
    params: dict[str, Any] = Field(default_factory=dict)
    steps: list[VisualStep] = Field(default_factory=list)
    alt_text: str = Field(..., min_length=5)


class WorkingExampleBlock(BaseModel):
    type: Literal["working_example"] = "working_example"
    kind: Literal["playground", "api_simulator", "calculation"]
    starter: str = Field(..., min_length=5)
    title: str | None = None
    description: str | None = None
    params: dict[str, Any] = Field(default_factory=dict)
    checks: list[Any] = Field(default_factory=list)
    expected_result: Any = None


class CommonMistakeItem(BaseModel):
    mistake: str = Field(..., min_length=3)
    why: str = Field(..., min_length=5)
    correction: str = Field(..., min_length=3)


class CommonMistakesBlock(BaseModel):
    type: Literal["common_mistakes"] = "common_mistakes"
    items: list[CommonMistakeItem] = Field(..., min_length=1)


class KeyTermItem(BaseModel):
    term: str = Field(..., min_length=1)
    definition: str = Field(..., min_length=5)


class KeyTermsBlock(BaseModel):
    type: Literal["key_terms"] = "key_terms"
    items: list[KeyTermItem] = Field(..., min_length=1)


class SummaryBlock(BaseModel):
    type: Literal["summary"] = "summary"
    items: list[str] = Field(..., min_length=1)


# ============================================================================
# 2. QUICK CHECK QUESTIONS (Server-side graded)
# ============================================================================

class QuickCheckQuestionResponse(BaseModel):
    """Client-facing schema: NEVER includes correct_option_index!"""
    id: int
    concept_id: str
    question: str
    options: list[str]
    order_index: int

    model_config = ConfigDict(from_attributes=True)


class QuickCheckSubmitAnswer(BaseModel):
    question_id: int
    selected_option_index: int = Field(..., ge=0, le=3)


class QuickCheckGradeRequest(BaseModel):
    answers: list[QuickCheckSubmitAnswer] = Field(..., min_length=1)


class QuickCheckQuestionGradedResult(BaseModel):
    question_id: int
    selected_option_index: int
    correct_option_index: int
    is_correct: bool
    explanation: str
    distinct_score: int = 0
    legacy_score: int = 0
    is_completed: bool = False


class QuickCheckGradeResponse(BaseModel):
    score: int
    total: int
    passed: bool  # >= 2 out of 3 correct
    needs_revision: bool  # >= 2 failed attempts
    details: list[QuickCheckQuestionGradedResult]


# ============================================================================
# 3. TASKS & HINTS
# ============================================================================

class TaskHintResponse(BaseModel):
    hint_level: int
    content: str

    model_config = ConfigDict(from_attributes=True)


class DayTaskResponse(BaseModel):
    id: int
    task_key: str
    task_type: Literal[
        "predict_output",
        "debug",
        "write_code",
        "sql_query",
        "spreadsheet_analysis",
        "data_analysis",
        "dashboard_design",
        "systems_integration",
        "full_stack_build",
        "short_explanation",
        "notepad",
        "written",
        "mini_build",
    ]
    title: str
    statement: str
    requires_concepts: list[str]
    verification_criteria: str
    starter_code: str | None = None
    expected_output: str | None = None
    order_index: int
    domain_id: int | None = None
    language: Literal["python", "javascript", "sql", "java", "spreadsheet"] | None = None
    unlocked_hints: list[TaskHintResponse] = Field(default_factory=list)
    reference_solution: str | None = None  # None until attempt submitted

    model_config = ConfigDict(from_attributes=True)


class TaskAttemptSubmitRequest(BaseModel):
    attempt_text: str = Field(..., min_length=1, description="Student's work or solution attempt")


class TaskUnlockHintRequest(BaseModel):
    target_hint_level: int = Field(default=1, ge=1, le=3)
    attempt_text: str | None = None


class TaskAttemptResponse(BaseModel):
    task_id: int
    attempt_text: str
    unlocked_hint_level: int
    is_submitted: bool
    reference_solution: str | None = None
    auto_grade_score: float | None = None
    self_check_passed: bool = False
    feedback: str | None = None

    model_config = ConfigDict(from_attributes=True)


class CodeRunRequest(BaseModel):
    code: str = Field(..., min_length=1, description="Source code to execute in sandbox")
    language: str = Field(default="python", description="Programming language")
    stdin_input: str | None = Field(default=None, description="Optional input stream to feed into stdin")


class CodeRunResult(BaseModel):
    status: str = Field(..., description="'success', 'error', 'timeout', or 'security_violation'")
    stdout: str = Field(default="")
    stderr: str = Field(default="")
    exit_code: int = Field(default=0)
    execution_time_ms: float = Field(default=0.0)
    error_detail: str | None = None


class TaskGradeRequest(BaseModel):
    code: str = Field(..., min_length=1, description="Student solution code to grade")
    language: str = Field(default="python", description="Programming language")
    confidence: float | None = Field(default=None, ge=0.0, le=1.0, description="Optional self-reported confidence before execution")


class TaskGradeResult(BaseModel):
    status: str = Field(..., description="'passed', 'failed', 'error', 'timeout', or 'security_violation'")
    passed: bool = Field(default=False)
    score: float = Field(default=0.0)
    stdout: str = Field(default="")
    stderr: str = Field(default="")
    expected_output: str | None = None
    actual_output: str | None = None
    feedback: str = Field(default="")
    execution_time_ms: float = Field(default=0.0)
    reference_solution: str | None = None
    calibration: dict[str, Any] | None = Field(default=None, description="Optional single-attempt calibration reflection")


# ============================================================================
# 3.5 SHORT LESSON & GO DEEPER SCHEMAS
# ============================================================================

class ShortLessonExample(BaseModel):
    title: str
    code: str
    explanation: str | None = None
    expected_output: str | None = None


class ShortLessonVisualizer(BaseModel):
    visualizer: str
    alt_text: str
    params: dict[str, Any] = Field(default_factory=dict)
    steps: list[dict[str, Any]] = Field(default_factory=list)


class ShortLessonResponse(BaseModel):
    definition: str
    mental_model: str | None = None
    working_example: ShortLessonExample | None = None
    visualizer: ShortLessonVisualizer | None = None
    takeaways: list[str] = Field(default_factory=list)


class CornerCaseItem(BaseModel):
    case_or_mistake: str
    why_it_happens: str
    defensive_solution: str


class InterviewQAItem(BaseModel):
    question: str
    answer: str


class GoDeeperResponse(BaseModel):
    runtime_internals: list[str] = Field(default_factory=list)
    memory_or_engine_layout: str | None = None
    corner_cases_and_mistakes: list[CornerCaseItem] = Field(default_factory=list)
    defensive_coding_rules: list[str] = Field(default_factory=list)
    architectural_problem_solved: str | None = None
    tradeoffs_matrix: dict[str, Any] = Field(default_factory=dict)
    interview_qa: list[InterviewQAItem] = Field(default_factory=list)
    key_terms: list[dict[str, str]] = Field(default_factory=list)


# ============================================================================
# 4. CONCEPTS, DAYS, WEEKS
# ============================================================================

class ConceptResponse(BaseModel):
    id: str
    day_id: int
    order_index: int
    title: str
    estimated_minutes: int
    is_core: bool
    difficulty: str
    prerequisites: list[str] = Field(default_factory=list)
    visual_waived: bool = False
    visual_waived_reason: str | None = None
    content_blocks: list[dict[str, Any]]
    quick_checks: list[QuickCheckQuestionResponse] = Field(default_factory=list)
    user_status: str | None = None  # not_started, in_progress, completed, needs_revision
    short_lesson: ShortLessonResponse | None = None
    go_deeper: GoDeeperResponse | None = None

    model_config = ConfigDict(from_attributes=True)



class CurriculumDayResponse(BaseModel):
    id: int
    week_id: int
    day_number: int
    title: str
    goal: str
    estimated_minutes: int
    prepare_items: list[str]
    recap_questions: list[dict[str, Any] | str] = Field(default_factory=list)
    concepts: list[ConceptResponse] = Field(default_factory=list)
    tasks: list[DayTaskResponse] = Field(default_factory=list)
    user_status: str = "locked"  # locked, available, in_progress, completed

    model_config = ConfigDict(from_attributes=True)


class CurriculumWeekResponse(BaseModel):
    id: int
    domain_id: int
    week_number: int
    title: str
    goal: str
    status: str
    days: list[CurriculumDayResponse] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


# ============================================================================
# 5. STUDENT PROGRESS & REFLECTIONS
# ============================================================================

class StudentDayProgressResponse(BaseModel):
    day_id: int
    status: str
    prep_completed: bool
    recap_score: int
    concepts_completed: bool
    tasks_completed: bool
    completed_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class StudentConceptProgressResponse(BaseModel):
    concept_id: str
    status: str
    blocks_viewed: bool
    quick_check_attempts: int
    quick_check_score: int
    completed_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class StudentReflectionCreate(BaseModel):
    what_learned: str = Field(..., min_length=3, description="What the student learned today")
    what_confused: str = Field(default="", description="What concepts or problems confused the student")


class StudentReflectionResponse(BaseModel):
    day_id: int
    what_learned: str
    what_confused: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class StudentPilotFeedbackCreate(BaseModel):
    lesson_clarity: int = Field(..., ge=1, le=5, description="1-5 rating of lesson explanation clarity")
    topic_difficulty: int = Field(..., ge=1, le=5, description="1-5 rating of topic difficulty")
    practical_usefulness: int = Field(..., ge=1, le=5, description="1-5 rating of practical career usefulness")
    task_difficulty: int = Field(..., ge=1, le=5, description="1-5 rating of daily coding task difficulty")
    hints_quality: int = Field(..., ge=1, le=5, description="1-5 rating of progressive hints helpfulness")
    evaluation_feedback_quality: int = Field(..., ge=1, le=5, description="1-5 rating of auto-grader error feedback")
    concept_confidence: int = Field(..., ge=1, le=5, description="1-5 rating of overall concept mastery confidence")
    technical_problems: str | None = Field(default=None, description="Any platform or runtime technical problems encountered")
    suggestions: str | None = Field(default=None, description="Actionable suggestions for improving this day's curriculum")


class StudentPilotFeedbackResponse(BaseModel):
    id: int
    user_id: int
    domain_id: int
    day_id: int
    lesson_clarity: int
    topic_difficulty: int
    practical_usefulness: int
    task_difficulty: int
    hints_quality: int
    evaluation_feedback_quality: int
    concept_confidence: int
    technical_problems: str | None = None
    suggestions: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ============================================================================
# 6. TODAY'S DRILL SUMMARY SCHEMA (Dashboard Widget)
# ============================================================================

class TodaysDrillResponse(BaseModel):
    has_active_plan: bool
    plan_id: int | None = None
    target_role: str | None = None
    week_number: int | None = None
    day_number: int | None = None
    day_title: str | None = None
    day_goal: str | None = None
    estimated_minutes: int | None = None
    status: str = "on_track"  # "on_track" | "behind"
    days_behind: int = 0
    day_status: str = "available"  # "available" | "in_progress" | "completed"
    concepts_count: int = 0
    completed_concepts_count: int = 0
    tasks_count: int = 0
    completed_tasks_count: int = 0


# ============================================================================
# 7. MULTI-SEMESTER ENGINE SCHEMAS (BCA / MCA Sets)
# ============================================================================

class CurriculumUnitSummaryResponse(BaseModel):
    id: int
    code: str
    title: str
    hours: float
    tier: str
    order_index: int
    week_number: int
    is_project: bool
    summary: str
    visuals: str | None = None

    model_config = ConfigDict(from_attributes=True)


class StudentPathSetResponse(BaseModel):
    id: int
    set_number: int
    hours: float
    weekly_hours: float
    status: str  # "unlocked", "locked", "completed"
    unit_ids: list[int]
    units: list[CurriculumUnitSummaryResponse] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


class StudentPathResponse(BaseModel):
    id: int
    student_id: int
    domain_id: int
    domain_name: str
    program_code: str
    year_at_start: int
    set_count: int
    tiers: list[str]
    status: str
    current_set_number: int
    sets: list[StudentPathSetResponse]
    current_semester: int | None = None
    degree_duration_years: int | None = None
    total_semesters: int | None = None
    remaining_semesters: int | None = None
    weekly_study_hours: int | None = None
    usable_weeks_per_semester: int = 18
    available_study_hours_per_semester: int | None = None
    calendar_months_per_semester: int = 6
    calendar_weeks_per_semester: int = 26
    starting_knowledge: str | None = None

    model_config = ConfigDict(from_attributes=True)


class SemesterRolloverResponse(BaseModel):
    path_id: int | None = None
    rolled_over: bool
    current_set_number: int | None = None
    completed_set_number: int | None = None
    unlocked_set_number: int | None = None
    completed_units_count: int | None = None
    total_set_units_count: int | None = None
    pending_units_count: int | None = None
    path_completed: bool = False
    message: str


