from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class CollegeCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=150, description="Full name of the college or university")
    city: str = Field(..., min_length=2, max_length=100, description="City where the campus is located")
    college_code: str = Field(..., min_length=2, max_length=30, description="Unique uppercase invite code (e.g. IITB-2026)")


class CollegeResponse(BaseModel):
    id: int
    name: str
    city: str
    college_code: str
    status: str
    created_at: datetime
    student_count: int = 0
    admin_count: int = 0

    model_config = ConfigDict(from_attributes=True)


class CollegeUpdate(BaseModel):
    name: str | None = Field(None, min_length=2, max_length=150)
    city: str | None = Field(None, min_length=2, max_length=100)


class CollegeStatusUpdate(BaseModel):
    status: str = Field(..., pattern="^(active|inactive)$")


class CollegeCodeRegenerateResponse(BaseModel):
    college_id: int
    college_code: str
    message: str


class PaginatedCollegeResponse(BaseModel):
    items: list[CollegeResponse]
    total: int
    page: int
    page_size: int


class CollegeAdminCreate(BaseModel):
    email: EmailStr = Field(..., max_length=255, description="Official college administrator email")
    full_name: str = Field(..., min_length=2, max_length=100, description="Administrator's full name")


class CollegeAdminItem(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    college_id: int | None = None
    college_name: str | None = None
    role: str
    is_active: bool = True
    must_change_password: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PaginatedCollegeAdminResponse(BaseModel):
    items: list[CollegeAdminItem]
    total: int
    page: int
    page_size: int


class CollegeAdminResetPasswordResponse(BaseModel):
    admin_id: int
    email: str
    temporary_password: str
    must_change_password: bool = True
    message: str


class CollegeAdminStatusUpdate(BaseModel):
    is_active: bool


class AuditLogResponse(BaseModel):
    id: int
    actor_user_id: int | None = None
    actor_email: str | None = None
    actor_role: str
    action: str
    target_user_id: int | None = None
    target_college_id: int | None = None
    details_json: dict = {}
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PaginatedAuditLogResponse(BaseModel):
    items: list[AuditLogResponse]
    total: int
    page: int
    page_size: int


class CollegeAdminResponse(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    college_id: int
    role: str
    is_active: bool = True
    temporary_password: str | None = None
    must_change_password: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class StudentPlacementItem(BaseModel):
    id: int
    full_name: str
    email: str
    course: str | None = None
    year_of_study: int | None = None
    target_role: str | None = None
    duration_months: int | None = 6
    starting_level: str | None = "beginner"
    latest_checkpoint_score: float | None = None
    status: str = "on_track"  # 'on_track', 'behind', 'needs_support'
    roadmap_progress: float = 0.0
    completed_steps: int = 0
    total_steps: int = 0
    diagnostic_score: float | None = None
    checkpoints_passed: int = 0
    total_checkpoints: int = 0
    placement_readiness_index: float = 0.0
    readiness_tier: str = "Needs Guidance"  # 'Campus Ready', 'In Progress', 'Needs Guidance'
    last_active: datetime | None = None
    current_week: int | None = 1
    current_day: int | None = 1
    days_completed: int = 0
    on_track_status: str = "on_track"  # 'on_track', 'behind'


class DomainBreakdownItem(BaseModel):
    domain_name: str
    count: int
    percentage: float


class StartingLevelBreakdownItem(BaseModel):
    level: str  # 'beginner', 'intermediate', 'advanced'
    count: int
    percentage: float


class CheckpointFunnelItem(BaseModel):
    checkpoint_index: int
    label: str
    passed_count: int
    pass_rate_percentage: float


class CollegeAnalyticsResponse(BaseModel):
    college_id: int
    college_name: str
    college_code: str
    total_students: int
    profiles_completed_count: int = 0
    starting_tests_taken_count: int = 0
    active_cohorts_count: int = 0
    campus_ready_count: int
    in_progress_count: int
    needs_guidance_count: int
    average_pri: float
    average_progress: float
    domain_breakdown: list[DomainBreakdownItem]
    level_breakdown: list[StartingLevelBreakdownItem] = []
    checkpoint_funnel: list[CheckpointFunnelItem]
    students: list[StudentPlacementItem]


class WeakConceptItem(BaseModel):
    domain_name: str
    concept: str
    struggling_students_count: int
    failure_rate: float


class CollegeWeakConceptsResponse(BaseModel):
    college_id: int
    college_name: str
    weak_concepts: list[WeakConceptItem]


class StudentScoreHistoryItem(BaseModel):
    assessment_type: str  # 'diagnostic' | 'checkpoint'
    title: str
    score: int
    total_questions: int
    percentage: float
    passed: bool | None = None
    completed_at: datetime | None = None


class StudentRoadmapProgress(BaseModel):
    plan_id: int | None = None
    target_role: str | None = None
    completed_steps: int = 0
    total_steps: int = 0
    progress_percentage: float = 0.0


class StudentNotificationItem(BaseModel):
    id: int
    title: str
    message: str
    type: str
    created_at: datetime


class StudentEnrichedDetailResponse(BaseModel):
    student: dict
    profile: dict | None = None
    status: str = "on_track"  # 'on_track', 'behind', 'needs_support'
    latest_checkpoint_score: float | None = None
    score_history: list[StudentScoreHistoryItem] = []
    roadmap_progress: StudentRoadmapProgress | None = None
    notification_history: list[StudentNotificationItem] = []
    recent_checkpoint_attempts: list[dict] = []
    plans_count: int = 0
    checkpoint_attempts_count: int = 0


class HeadAdminOverviewCollegeItem(BaseModel):
    id: int
    name: str
    city: str
    college_code: str
    status: str
    student_count: int
    active_cohorts_count: int
    average_score: float
    pending_requests_count: int


class HeadAdminOverviewResponse(BaseModel):
    total_colleges: int
    total_students: int
    total_active_cohorts: int
    total_pending_requests: int
    colleges: list[HeadAdminOverviewCollegeItem]


class QuestionBankHealthItem(BaseModel):
    domain_id: int
    domain_name: str
    beginner_count: int
    intermediate_count: int
    advanced_count: int
    total_approved: int
    active_test_sets_count: int


class AITelemetryHealth(BaseModel):
    total_plans_generated: int
    gemini_generated_count: int
    template_fallback_count: int
    fallback_percentage: float


class HeadAdminHealthResponse(BaseModel):
    pending_requests_count: int
    question_bank_health: list[QuestionBankHealthItem]
    ai_telemetry: AITelemetryHealth
    recent_audit_logs: list[AuditLogResponse]


# =====================================================================
# COLLEGE MULTI-SEMESTER PROGRAM SETTINGS (BCA / MCA)
# =====================================================================

class CollegeProgramSettingResponse(BaseModel):
    id: int | None = None
    college_id: int
    program_id: int
    program_code: str
    program_name: str
    total_years: int
    years_to_sets: dict[str, int]
    tiers_by_year: dict[str, list[str]]
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class CollegeProgramSettingUpdate(BaseModel):
    years_to_sets: dict[str, int]
    tiers_by_year: dict[str, list[str]]


