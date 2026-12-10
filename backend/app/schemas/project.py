from typing import Any
from datetime import datetime
from pydantic import BaseModel, ConfigDict

class ProjectTemplateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    domain_id: int
    title: str
    difficulty_level: int
    tier: str
    summary: str
    problem_statement: str
    prerequisites: list[str]
    milestones: list[dict[str, Any]]
    rubrics: dict[str, Any]
    defense_questions: list[dict[str, Any]]
    version: int
    test_suite_version: str

class StudentProjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    template_id: int
    status: str
    current_milestone_index: int
    workspace_version: int
    workspace_manifest: dict[str, Any]
    rubric_scores: dict[str, Any]
    defense_submission: dict[str, Any]
    submitted_at: datetime | None = None
    completed_at: datetime | None = None
    created_at: datetime

class FileSaveRequest(BaseModel):
    path: str
    content: str
    expected_workspace_version: int

class FileSaveResponse(BaseModel):
    success: bool
    workspace_version: int
    content_hash: str

class DefenseSubmitRequest(BaseModel):
    answers: dict[str, str]

class ProjectReviewRequest(BaseModel):
    review_type: str = "PEER"  # PEER, FACULTY, ADMIN
    rubric_evaluation: dict[str, float]
    comments: str = ""
    decision: str  # APPROVED, CHANGES_REQUESTED

class MilestoneAttemptResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    student_project_id: int
    milestone_index: int
    milestone_version: int
    test_suite_version: str
    milestone_type: str
    passed: bool
    functional_score: float
    rubric_score: float
    hint_level_unlocked: int
    is_infrastructure_failure: bool
    hidden_tests_passed: int
    hidden_tests_total: int
    test_output: dict[str, Any]

class CredentialVerifyResponse(BaseModel):
    credential_id: str
    exists: bool
    historical_authenticity: bool
    is_valid: bool
    status: str
    verification_tier: str | None = None
    issued_at: str | None = None
    expires_at: str | None = None
    latest_event_type: str | None = None
    latest_event_reason: str | None = None
