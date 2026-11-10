from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class MilestoneQuestionItem(BaseModel):
    id: str = Field(..., description="Unique question identifier")
    question_text: str = Field(..., description="Question statement")
    options: list[str] = Field(..., min_length=2, max_length=6, description="Multiple-choice options")
    correct_index: int = Field(..., ge=0, description="0-based index of the correct option")
    explanation: str = Field(..., description="Explanation of why the option is correct")
    concept: str = Field(..., description="Target architectural or technical concept")


class MilestoneExamCreateUpdate(BaseModel):
    title: str = Field(..., min_length=2, max_length=200)
    description: str | None = None
    time_limit_minutes: int = Field(30, ge=5, le=180, description="Time limit for exam in minutes")
    passing_percentage: float = Field(60.0, ge=10.0, le=100.0)
    questions: list[MilestoneQuestionItem] = Field(default_factory=list)
    is_active: bool = True


class MilestoneExamResponse(BaseModel):
    id: int
    domain_id: int
    domain_name: str | None = None
    checkpoint_index: int
    title: str
    description: str | None = None
    time_limit_minutes: int
    passing_percentage: float
    questions: list[MilestoneQuestionItem]
    total_questions: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MilestoneExamSummaryItem(BaseModel):
    id: int
    domain_id: int
    checkpoint_index: int
    title: str
    time_limit_minutes: int
    passing_percentage: float
    total_questions: int
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
