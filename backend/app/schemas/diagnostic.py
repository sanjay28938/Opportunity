from datetime import datetime
from typing import Literal, Any
from pydantic import BaseModel, ConfigDict, Field

DifficultyLevel = Literal["basic", "intermediate", "advanced"]
QuestionPattern = Literal["concept_mcq", "output_prediction", "spot_the_error", "complete_the_code"]
StartingLevel = Literal["beginner", "beginner_plus", "intermediate", "advanced"]
SkillLabel = Literal["strong", "mixed", "weak"]


class QuestionPublicResponse(BaseModel):
    """Public representation of a diagnostic question during an active test.

    SECURITY RULE: NEVER exposes correct_answer or explanation to the browser!
    """
    id: int
    question_text: str
    pattern: QuestionPattern
    difficulty: DifficultyLevel
    options: list[str]
    position: int
    total_questions: int

    model_config = ConfigDict(from_attributes=True)


class DiagnosticStartResponse(BaseModel):
    test_id: int
    domain_id: int
    domain_name: str
    current_question_index: int
    total_questions: int
    time_limit_minutes: int
    time_remaining_seconds: int
    question: QuestionPublicResponse


class AnswerSubmitRequest(BaseModel):
    question_id: int
    selected_answer: str | None = None
    time_spent_seconds: int = 0


class AnswerSubmitResponse(BaseModel):
    completed: bool
    test_id: int
    next_question_index: int | None = None
    question: QuestionPublicResponse | None = None
    time_remaining_seconds: int


class TabSwitchRequest(BaseModel):
    count: int = 1


class SkillScoreItem(BaseModel):
    skill_name: str
    total_questions: int
    correct_count: int
    percentage: float
    label: SkillLabel | None = None  # Populated only if total_questions >= 3


class DiagnosticResultResponse(BaseModel):
    """Full scorecard displayed after diagnostic completion.

    SECURITY RULE: No answer key or explanations are provided to students!
    """
    test_id: int
    domain_id: int
    domain_name: str
    score: int
    total_questions: int
    percentage: float
    score_basic: int
    score_intermediate: int
    score_advanced: int
    starting_level: StartingLevel
    self_rated_level: str | None = None
    conflict_note: str | None = None
    tab_switch_count: int
    skill_scores: list[SkillScoreItem]
    strengths: list[str]
    weak_areas: list[str]
    advisory_note: str = (
        "This level is an indicator of domain readiness to calibrate your "
        "personalized roadmap, not a certification."
    )
    completed_at: datetime | None = None


# -------------------------------------------------------------
# Admin & Review Schemas
# -------------------------------------------------------------
class TestSetQuestionAdminResponse(BaseModel):
    id: int
    position: int
    question_id: int
    pattern: str
    difficulty: str
    question_text: str
    options: list[str]
    correct_answer: str
    explanation: str | None
    status: str
    reviewer_note: str | None


class TestSetResponse(BaseModel):
    id: int
    domain_id: int
    domain_name: str
    name: str
    version: int
    status: str
    total_questions: int
    is_valid_composition: bool
    all_approved: bool
    can_activate: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TestSetDetailResponse(TestSetResponse):
    questions: list[TestSetQuestionAdminResponse]
    composition_grid: dict[str, dict[str, int]]


class QuestionUpdateRequest(BaseModel):
    question_text: str | None = None
    options: list[str] | None = None
    correct_answer: str | None = None
    explanation: str | None = None
    status: Literal["draft", "approved"] | None = None
    reviewer_note: str | None = None
