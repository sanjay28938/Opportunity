from datetime import datetime
from typing import Any, Literal, Optional
from pydantic import BaseModel, ConfigDict, Field


class EvidenceSubmitRequest(BaseModel):
    concept_id: str = Field(..., min_length=2, max_length=100)
    attempt_type: Literal["transfer", "debug", "prediction", "retention"]
    score: float = Field(..., ge=0.0, le=1.0)
    passed: bool
    submission_payload: dict[str, Any] = Field(default_factory=dict)
    feedback_details: dict[str, Any] = Field(default_factory=dict)


class UnderstandingRecordResponse(BaseModel):
    concept_id: str
    transfer_score: Optional[float] = None
    debug_score: Optional[float] = None
    prediction_score: Optional[float] = None
    retention_score: Optional[float] = None
    cui: Optional[float] = None
    mastery_status: str
    active_pedagogy_tier: str
    last_evaluated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class MisconceptionItem(BaseModel):
    misconception_code: str
    certainty: str
    likely_incorrect_mental_model: str
    correct_mental_model: str
    targeted_corrective_example: str
    remediation_pedagogy_tier: str


class MisconceptionCheckRequest(BaseModel):
    concept_id: str = Field(..., min_length=2, max_length=100)
    language: Literal["python", "javascript", "sql"]
    code: str = Field(..., max_length=10000)


class MisconceptionCheckResponse(BaseModel):
    has_misconception: bool
    detections: list[MisconceptionItem]


class StudentFeedbackRequest(BaseModel):
    concept_id: str = Field(..., min_length=2, max_length=100)
    clarity_rating: int = Field(..., ge=1, le=5)
    feedback_choice: Literal[
        "helped_understand",
        "still_confused",
        "need_simpler_explanation",
        "need_visual_example",
        "need_practical_example",
    ]
    preferred_tier: Literal["beginner", "intermediate", "advanced", "master"] = "intermediate"
    open_comment: Optional[str] = Field(default=None, max_length=1000)


class StudentFeedbackResponse(BaseModel):
    status: str
    recorded_at: datetime
    suggested_tier_switch: Optional[str] = None


class SpacedReviewItemResponse(BaseModel):
    id: int
    concept_id: str
    due_date: datetime
    interval_days: int
    repetition_number: int
    status: str
    last_score: Optional[float] = None

    model_config = ConfigDict(from_attributes=True)


class SpacedReviewChallengeQuestion(BaseModel):
    id: int
    question: str
    options: list[str]
    order_index: int


class SpacedReviewChallengeResponse(BaseModel):
    review_id: int
    concept_id: str
    challenge_token: Optional[str] = None
    expires_at: Optional[datetime] = None
    can_take: bool
    reason: Optional[str] = None
    message: Optional[str] = None
    questions: list[SpacedReviewChallengeQuestion] = Field(default_factory=list)


class SpacedReviewAnswerItem(BaseModel):
    question_id: int
    selected_option_index: int


class SpacedReviewSubmitRequest(BaseModel):
    challenge_token: Optional[str] = Field(default=None, description="Cryptographic challenge token issued for this review")
    answers: Optional[list[SpacedReviewAnswerItem]] = Field(default=None, description="Student answers to objective recall questions")
    confidence_rating: Optional[float] = Field(default=None, ge=0.0, le=1.0, description="Subjective confidence rating, stored as feedback only")
    submission_payload: Optional[dict[str, Any]] = None
    feedback_notes: Optional[str] = None
    score: Optional[float] = Field(default=None, ge=0.0, le=1.0, description="Legacy score field; cannot award retention evidence without objective verification")


class SpacedReviewSubmitResponse(BaseModel):
    review_id: int
    concept_id: str
    status: str
    score: float
    passed: bool
    repetition_number: int
    next_review_id: Optional[int] = None
    next_due_date: Optional[datetime] = None
    next_interval_days: Optional[int] = None
    message: str

