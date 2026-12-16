from datetime import datetime
from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class StudentAdmissionStatusResponse(BaseModel):
    user_id: int
    email: EmailStr
    full_name: str
    university_registration_number: str | None = None
    submitted_college_code: str | None = None
    admission_status: str
    college_id: int | None = None
    college_name: str | None = None
    decision_reason: str | None = None
    reviewed_at: datetime | None = None
    created_at: datetime | None = None
    message: str


class StudentApplicationItem(BaseModel):
    id: int
    user_id: int
    full_name: str
    email: EmailStr
    university_registration_number: str
    submitted_college_code: str
    status: str
    campus_code_status: str  # matched_active | inactive_college | unmapped | ambiguous
    matched_college_id: int | None = None
    matched_college_name: str | None = None
    validation_message: str
    assigned_college_id: int | None = None
    assigned_college_name: str | None = None
    reviewed_by_user_id: int | None = None
    reviewed_by_email: str | None = None
    reviewed_at: datetime | None = None
    decision_reason: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PaginatedStudentApplicationsResponse(BaseModel):
    items: list[StudentApplicationItem]
    total: int
    page: int
    page_size: int
    pending_count: int = 0
    approved_count: int = 0
    rejected_count: int = 0
    suspended_count: int = 0


class AdmissionApproveRequest(BaseModel):
    note: str | None = Field(default=None, max_length=500)


class AdmissionReasonRequest(BaseModel):
    reason: str | None = Field(default=None, max_length=500)


class StudentCollegeTransferRequest(BaseModel):
    target_college_id: int | None = Field(default=None, ge=1)
    college_code: str | None = Field(default=None, min_length=2, max_length=30)
    reason: str = Field(..., min_length=3, max_length=500)


class CollegeDomainAccessItem(BaseModel):
    domain_id: int
    domain_name: str
    description: str
    registry_status: str
    is_enrollable: bool
    college_enabled: bool
    has_override: bool
    updated_at: datetime | None = None


class CollegeLearningSetItem(BaseModel):
    domain_id: int
    domain_name: str
    set_number: int
    status: str  # unlocked | locked | scheduled
    effective_unlocked: bool
    scheduled_release_at: datetime | None = None
    released_at: datetime | None = None
    has_explicit_override: bool = False


class CollegeAccessAuditItem(BaseModel):
    id: int
    action: str
    actor_email: str | None = None
    target_user_id: int | None = None
    details_json: dict[str, Any] = {}
    created_at: datetime


class CollegeAccessOverviewResponse(BaseModel):
    college_id: int
    college_name: str
    college_code: str
    college_status: str
    domains: list[CollegeDomainAccessItem]
    sets: list[CollegeLearningSetItem]
    history: list[CollegeAccessAuditItem]


class CollegeDomainToggleRequest(BaseModel):
    is_enabled: bool


class CollegeSetReleaseUpdateRequest(BaseModel):
    status: Literal["unlocked", "locked", "scheduled"]
    scheduled_release_at: datetime | None = None


class StudentAllowedDomainItem(BaseModel):
    domain_id: int
    domain_name: str
    description: str
    is_enabled_for_college: bool
    unlocked_sets: list[int]
    locked_sets: list[int]


class StudentCollegeAccessResponse(BaseModel):
    college_id: int | None = None
    college_name: str | None = None
    admission_status: str
    domains: list[StudentAllowedDomainItem]


class RankingMethodologyInfo(BaseModel):
    principle: str
    cui_weights: dict[str, float]
    provisional_policy: str
    tie_breaking: str


class RankingStudentRow(BaseModel):
    rank: int
    is_tied: bool = False
    user_id: int
    full_name: str
    university_registration_number: str | None = None
    college_id: int
    college_name: str
    domain_id: int | None = None
    domain_name: str | None = None
    evidence_status: str  # ESTABLISHED | PROVISIONAL | INSUFFICIENT_EVIDENCE
    is_provisional: bool
    avg_cui: float | None = None
    cui_percentage: float | None = None
    transfer_avg: float | None = None
    debug_avg: float | None = None
    prediction_avg: float | None = None
    retention_avg: float | None = None
    evaluated_concepts_count: int = 0
    verified_mastered_count: int = 0
    provisional_competent_count: int = 0
    struggling_count: int = 0
    diagnostic_score: float | None = None
    checkpoint_avg_score: float | None = None
    completed_days_count: int = 0
    completed_concepts_count: int = 0
    progress_percentage: float = 0.0
    assessment_scope: str


class CollegeComparisonRow(BaseModel):
    rank: int
    college_id: int
    college_name: str
    college_code: str
    approved_students_count: int
    evidenced_students_count: int
    insufficient_evidence_students_count: int
    avg_cui: float | None = None
    cui_percentage: float | None = None
    verified_mastered_concepts_total: int = 0
    avg_diagnostic_score: float | None = None
    avg_progress_percentage: float = 0.0


class StudentRankingsResponse(BaseModel):
    scope: str  # college | head_admin
    college_id: int | None = None
    college_name: str | None = None
    domain_id: int | None = None
    domain_name: str | None = None
    total_students: int
    evidenced_students: int
    provisional_students: int
    insufficient_evidence_students: int
    methodology: RankingMethodologyInfo
    rankings: list[RankingStudentRow]


class CrossCollegeRankingsResponse(BaseModel):
    domain_id: int | None = None
    domain_name: str | None = None
    total_colleges: int
    methodology: RankingMethodologyInfo
    college_comparisons: list[CollegeComparisonRow]
    student_rankings: list[RankingStudentRow]
