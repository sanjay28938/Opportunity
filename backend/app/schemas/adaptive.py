from datetime import datetime
from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field

MasteryTier = Literal["beginner", "intermediate", "advanced", "master"]
MasteryStatus = Literal["NOT_STARTED", "STRUGGLING", "PROVISIONAL_COMPETENT", "VERIFIED_MASTERED"]
AdjustmentDirection = Literal["promoted", "demoted", "maintained"]
GapSeverity = Literal["critical", "moderate", "minor"]
PathStatus = Literal["mastered", "proficient", "in_progress", "struggling", "ready_to_learn", "locked"]


class TierAdjustmentRequest(BaseModel):
    user_id: int
    concept_id: str
    # SECURITY (M-SEC-03, Batch F): deprecated and IGNORED. The pedagogy tier
    # is derived exclusively from server-recorded attempt history; clients
    # can no longer forge a score to promote themselves. The field is kept
    # optional so older clients do not break at the schema layer.
    latest_score: float | None = Field(default=None, ge=0.0, le=1.0)
    detected_misconceptions: list[str] = Field(default_factory=list)


class TierAdjustmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    concept_id: str
    user_id: int
    previous_tier: MasteryTier
    active_tier: MasteryTier
    direction: AdjustmentDirection
    reason: str
    scaffolding_needed: bool
    recommended_action: str


class PrerequisiteGapItem(BaseModel):
    prerequisite_concept_id: str
    prerequisite_title: str
    current_status: MasteryStatus
    current_cui: float | None
    gap_severity: GapSeverity
    gap_reason: str
    refresher_action: str


class PrerequisiteDiagnosisResponse(BaseModel):
    target_concept_id: str
    target_concept_title: str
    has_unresolved_gaps: bool
    critical_gap_count: int
    gaps: list[PrerequisiteGapItem]
    readiness_status: Literal["ready", "caution", "blocked"]
    recommended_learning_order: list[str]


class SpacedReviewScheduleRequest(BaseModel):
    user_id: int
    concept_id: str
    recall_score: float = Field(ge=0.0, le=1.0)


class SpacedReviewItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    concept_id: str
    due_date: datetime
    interval_days: int
    repetition_number: int
    status: str
    last_score: float | None
    estimated_retention: float | None = None


class SpacedReviewSubmitRequest(BaseModel):
    recall_score: float = Field(ge=0.0, le=1.0)


class RemediationTaskItem(BaseModel):
    task_id: str
    task_type: Literal["misconception_repair", "weak_vector_drill", "spaced_retrieval", "prerequisite_refresher"]
    concept_id: str
    concept_title: str
    priority: Literal["urgent", "high", "medium"]
    headline: str
    action_instructions: str
    pedagogy_tier: MasteryTier


class RemediationQueueResponse(BaseModel):
    user_id: int
    total_remediations: int
    urgent_count: int
    items: list[RemediationTaskItem]


class AdaptiveConceptNode(BaseModel):
    concept_id: str
    title: str
    order_index: int
    day_number: int
    week_number: int
    status: PathStatus
    cui: float | None
    mastery_status: MasteryStatus
    active_tier: MasteryTier
    prerequisites_met: bool


class AdaptiveLearningPathResponse(BaseModel):
    user_id: int
    domain_id: int
    domain_name: str
    total_concepts: int
    mastered_count: int
    in_progress_count: int
    struggling_count: int
    ready_count: int
    locked_count: int
    progress_percentage: float
    next_recommended_concept: str | None
    nodes: list[AdaptiveConceptNode]
