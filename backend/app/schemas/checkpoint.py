from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field


class CheckpointQuestion(BaseModel):
    id: str = Field(..., description="Unique question identifier")
    question_text: str = Field(..., description="Question statement")
    options: list[str] = Field(..., description="List of 4 multiple-choice options")
    concept: str = Field(..., description="Target architectural or programming concept")


class CheckpointExamResponse(BaseModel):
    checkpoint_index: int
    phase_name: str
    day_number: int
    target_concepts: list[str]
    total_questions: int = 10
    time_limit_minutes: int = 15
    questions: list[CheckpointQuestion]


class CheckpointSubmitPayload(BaseModel):
    answers: dict[str, str] = Field(
        ...,
        description="Map of question_id to selected answer string",
    )
    session_code: str | None = Field(
        None,
        description="Optional session code for supervised/invigilated exams",
    )


class CheckpointResultResponse(BaseModel):
    checkpoint_index: int
    phase_name: str
    score: int
    total_questions: int
    percentage: float
    passed: bool
    weak_concepts: list[str] = Field(default_factory=list)
    badge_unlocked: str | None = None
    remediation_advice: list[str] = Field(default_factory=list)
    completed_at: datetime


class CheckpointStatusItem(BaseModel):
    checkpoint_index: int
    phase_name: str
    day_number: int
    scheduled_date: str
    target_concepts: list[str]
    status: str  # 'passed', 'failed', 'ready', 'locked'
    last_score: float | None = None
    passed_at: datetime | None = None
    badge: str | None = None


class CheckpointSummaryResponse(BaseModel):
    plan_id: int
    total_checkpoints: int
    total_passed: int
    overall_milestone_badge: str | None = None
    checkpoints: list[CheckpointStatusItem]


class CheckpointLockStatusResponse(BaseModel):
    checkpoint_index: int
    phase_name: str
    approval_status: str
    is_approved: bool
    is_scheduled: bool
    scheduled_date: datetime | None = None
    can_start: bool
    mode: str = "open_window"
    time_limit_minutes: int = 30
    total_questions: int = 10
    reason_locked: str | None = None

