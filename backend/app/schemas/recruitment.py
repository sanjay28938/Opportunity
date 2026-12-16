from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field, ValidationInfo, field_validator, model_validator

from app.schemas.auth import validate_password_policy
from app.schemas.safe_url import validate_meeting_link_or_location, validate_safe_http_url


# ----------------------------------------------------
# 1. HR Registration & Admin Approvals
# ----------------------------------------------------

class HRRegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)
    company_name: str = Field(..., min_length=2, max_length=150)
    contact_phone: Optional[str] = None
    company_website: Optional[str] = None
    industry: Optional[str] = None
    # SECURITY REMEDIATION (M-SEC-16): HR PII (name/email/company/phone) may
    # only be collected with explicit, server-recorded consent — same rule as
    # student signup. Missing/false consent is rejected at the schema layer.
    consent_given: bool = Field(...)

    @field_validator("consent_given")
    @classmethod
    def _require_consent(cls, v: bool) -> bool:
        if v is not True:
            raise ValueError("Privacy consent is required to register as HR.")
        return v

    @field_validator("password")
    @classmethod
    def validate_hr_password(cls, v: str) -> str:
        return validate_password_policy(v)

    @field_validator("company_website")
    @classmethod
    def validate_company_website(cls, v: Optional[str]) -> Optional[str]:
        return validate_safe_http_url(v, field_name="company_website", allow_empty=True)


class HRAccessRequestResponse(BaseModel):
    id: int
    user_id: int
    company_name: str
    hr_name: str
    official_email: str
    contact_phone: Optional[str] = None
    company_website: Optional[str] = None
    industry: Optional[str] = None
    status: str
    admin_notes: Optional[str] = None
    created_at: datetime
    reviewed_at: Optional[datetime] = None
    reviewed_by_admin_id: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)


class HRApprovalActionRequest(BaseModel):
    admin_notes: Optional[str] = None


# ----------------------------------------------------
# 2. AI JD Parser & Analysis
# ----------------------------------------------------

class JDAnalysisRequest(BaseModel):
    job_title: Optional[str] = None
    jd_text: str = Field(..., min_length=20)


class JDAnalysisResponse(BaseModel):
    title: str
    required_skills: list[str]
    optional_skills: list[str]
    tools_technologies: list[str]
    responsibilities: list[str]
    experience_requirements: str
    education_requirements: str
    keywords: list[str]
    suggested_domain_id: Optional[int] = None


# ----------------------------------------------------
# 3. Recruitment Request (Job Posting)
# ----------------------------------------------------

class RecruitmentRequestCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    description: str = Field(..., min_length=20)
    location: str = "Remote / Hybrid"
    employment_type: str = "full_time"
    deadline: Optional[str] = None
    college_scope: str = "all"  # "specific" | "all"
    target_college_id: Optional[int] = None
    domain_id: Optional[int] = None
    required_skills: list[str] = Field(default_factory=list)
    optional_skills: list[str] = Field(default_factory=list)
    tools_technologies: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)
    experience_requirements: str = "Entry-Level / Fresher"
    education_requirements: str = "Bachelor's in CS / IT / Related"
    keywords: list[str] = Field(default_factory=list)
    matching_threshold: float = 50.0


class RecruitmentRequestResponse(BaseModel):
    id: int
    company_id: int
    company_name: str
    company_website: Optional[str] = None
    hr_user_id: int
    hr_name: str
    title: str
    description: str
    location: str
    employment_type: str
    deadline: Optional[str] = None
    college_scope: str
    target_college_id: Optional[int] = None
    target_college_name: Optional[str] = None
    domain_id: Optional[int] = None
    domain_name: Optional[str] = None
    required_skills: list[str]
    optional_skills: list[str]
    tools_technologies: list[str]
    responsibilities: list[str]
    experience_requirements: str
    education_requirements: str
    keywords: list[str]
    matching_threshold: float
    status: str
    created_at: datetime
    updated_at: datetime
    candidate_matches_count: Optional[int] = 0
    shortlists_count: Optional[int] = 0

    model_config = ConfigDict(from_attributes=True)


# ----------------------------------------------------
# 4. Explainable Candidate Matching
# ----------------------------------------------------

class CandidateMatchResult(BaseModel):
    student_id: int
    student_name: str
    student_email: str
    college_id: Optional[int] = None
    college_name: Optional[str] = None
    college_code: Optional[str] = None
    domain_id: Optional[int] = None
    domain_name: Optional[str] = None
    target_role: Optional[str] = None
    match_score: float  # 0 to 100
    overall_cui: float  # 0.0 to 1.0
    matched_skills: list[str]
    missing_skills: list[str]
    curriculum_progress_pct: float
    completed_topics_count: int
    relevant_projects: list[dict[str, Any]]
    verified_credentials_count: int
    match_reasons: list[str]
    already_shortlisted: bool = False
    shortlist_status: Optional[str] = None


# ----------------------------------------------------
# 5. Shortlists & Admin Review
# ----------------------------------------------------

class ShortlistSubmitRequest(BaseModel):
    student_ids: list[int]
    notes: Optional[str] = None


class ShortlistCandidateResponse(BaseModel):
    id: int
    shortlist_id: int
    student_id: int
    student_name: str
    student_email: str
    college_name: Optional[str] = None
    domain_name: Optional[str] = None
    match_score: float
    matched_skills: list[str]
    missing_skills: list[str]
    relevant_projects: list[dict[str, Any]]
    match_reasons: list[str]
    added_by: str
    status: str
    student_consent: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RecruitmentShortlistResponse(BaseModel):
    id: int
    recruitment_request_id: int
    job_title: str
    company_id: int
    company_name: str
    college_scope: str
    target_college_name: Optional[str] = None
    submitted_by_hr_id: int
    submitted_by_hr_name: str
    status: str
    admin_notes: Optional[str] = None
    submitted_at: datetime
    reviewed_at: Optional[datetime] = None
    reviewed_by_admin_id: Optional[int] = None
    candidates: list[ShortlistCandidateResponse] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


class AdminShortlistReviewRequest(BaseModel):
    action: str = Field(..., pattern="^(approve|reject)$")
    admin_notes: Optional[str] = None


class AdminCandidateModifyRequest(BaseModel):
    student_id: int


# ----------------------------------------------------
# 6. Assessments
# ----------------------------------------------------

class AssessmentCreateRequest(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    description: Optional[str] = None
    external_url: str = Field(..., min_length=5, max_length=500)
    instructions: str = Field(..., min_length=10)
    deadline: str
    candidate_ids: list[int] = Field(default_factory=list)

    @field_validator("external_url")
    @classmethod
    def validate_external_url(cls, v: str) -> str:
        validated = validate_safe_http_url(v, field_name="external_url", allow_empty=False)
        assert validated is not None
        return validated


class CandidateAssessmentInviteResponse(BaseModel):
    id: int
    student_id: int
    student_name: str
    student_email: str
    status: str
    invited_at: datetime
    completed_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class AssessmentResponse(BaseModel):
    id: int
    recruitment_request_id: int
    job_title: str
    company_name: str
    title: str
    description: Optional[str] = None
    external_url: str
    instructions: str
    deadline: str
    created_at: datetime
    invites: list[CandidateAssessmentInviteResponse] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


# ----------------------------------------------------
# 7. Interviews
# ----------------------------------------------------

class InterviewCreateRequest(BaseModel):
    student_id: int
    round_title: str = Field(..., min_length=2, max_length=150)
    interview_date: str
    interview_time: str
    mode: str = "online"  # online | offline
    meeting_link_or_location: str = Field(..., min_length=3, max_length=500)
    instructions: Optional[str] = None

    @model_validator(mode="after")
    def validate_meeting_target(self) -> "InterviewCreateRequest":
        self.meeting_link_or_location = (
            validate_meeting_link_or_location(self.meeting_link_or_location, self.mode) or ""
        )
        return self


class InterviewUpdateRequest(BaseModel):
    round_title: Optional[str] = None
    interview_date: Optional[str] = None
    interview_time: Optional[str] = None
    mode: Optional[str] = None
    meeting_link_or_location: Optional[str] = None
    instructions: Optional[str] = None
    status: Optional[str] = None  # scheduled, rescheduled, cancelled, completed

    @model_validator(mode="after")
    def validate_meeting_target(self) -> "InterviewUpdateRequest":
        if self.meeting_link_or_location is not None:
            # When mode isn't sent in patch, still reject unsafe schemes / validate URL-like inputs
            effective_mode = self.mode if self.mode is not None else "offline"
            self.meeting_link_or_location = validate_meeting_link_or_location(
                self.meeting_link_or_location, effective_mode
            )
        return self


class InterviewResponse(BaseModel):
    id: int
    recruitment_request_id: int
    job_title: str
    company_id: int
    company_name: str
    student_id: int
    student_name: str
    student_email: str
    scheduled_by_hr_id: int
    round_title: str
    interview_date: str
    interview_time: str
    mode: str
    meeting_link_or_location: str
    instructions: Optional[str] = None
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ----------------------------------------------------
# 8. Student Recruitment Dashboard, Roadmap & Tailored Resume
# ----------------------------------------------------

class StudentShortlistedJobCard(BaseModel):
    recruitment_request_id: int
    shortlist_id: int
    job_title: str
    company_name: str
    company_website: Optional[str] = None
    location: str
    employment_type: str
    shortlist_status: str
    match_score: float
    matched_skills: list[str]
    missing_skills: list[str]
    assessments_count: int = 0
    interviews_count: int = 0
    resume_approved: bool = False
    created_at: datetime


class StudentRecruitmentDashboardResponse(BaseModel):
    shortlisted_jobs: list[StudentShortlistedJobCard] = Field(default_factory=list)
    upcoming_assessments: list[dict[str, Any]] = Field(default_factory=list)
    upcoming_interviews: list[InterviewResponse] = Field(default_factory=list)


class ChecklistUpdateRequest(BaseModel):
    checklist_state: dict[str, bool]


# ----------------------------------------------------
# P0: Resume Data Models
# ----------------------------------------------------

class ResumeExternalItem(BaseModel):
    type: str = "project"  # project, experience, skill, certification
    title: str
    subtitle: Optional[str] = None
    description: Optional[str] = None
    technologies: list[str] = Field(default_factory=list)
    bullets: list[str] = Field(default_factory=list)
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    verified: bool = False


class ResumeEducationItem(BaseModel):
    institution: str
    degree: str
    status: str
    year_of_study: Optional[int] = None
    grade_or_cgpa: Optional[str] = None


class ResumeProjectItem(BaseModel):
    id: Optional[int] = None
    title: str
    description: str
    technologies: list[str] = Field(default_factory=list)
    bullets: list[str] = Field(default_factory=list)
    verified: bool = True
    has_credential: bool = False
    credential_id: Optional[str] = None
    github_url: Optional[str] = None

    @field_validator("github_url")
    @classmethod
    def validate_github_url(cls, v: Optional[str]) -> Optional[str]:
        return validate_safe_http_url(v, field_name="github_url", allow_empty=True)


class ResumeSkillItem(BaseModel):
    name: str
    level: Optional[str] = None
    verified: bool = False
    relevance: str = "high"  # high, medium, related


class StudentTailoredResumeResponse(BaseModel):
    student_id: int
    recruitment_request_id: int
    student_name: str
    email: str
    phone: Optional[str] = None
    college_name: Optional[str] = None
    location: Optional[str] = None
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    target_role: str
    job_title: str
    company_name: str
    match_score: float
    professional_summary: str
    technical_skills: dict[str, list[str]] = Field(default_factory=dict)
    skills_breakdown: list[ResumeSkillItem] = Field(default_factory=list)
    highlighted_skills: list[str] = Field(default_factory=list)
    projects: list[ResumeProjectItem] = Field(default_factory=list)
    education: ResumeEducationItem
    certifications: list[dict[str, Any]] = Field(default_factory=list)
    verified_credentials: list[dict[str, Any]] = Field(default_factory=list)
    achievements: list[str] = Field(default_factory=list)
    external_experience: list[ResumeExternalItem] = Field(default_factory=list)
    approved_by_student: bool = False
    last_edited_at: Optional[Any] = None
    version: int = 1
    is_fallback: bool = False


class ResumeUpdateRequest(BaseModel):
    student_name: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    target_role: Optional[str] = None
    professional_summary: Optional[str] = None
    technical_skills: Optional[dict[str, list[str]]] = None
    projects: Optional[list[ResumeProjectItem]] = None
    education: Optional[ResumeEducationItem] = None
    achievements: Optional[list[str]] = None
    external_experience: Optional[list[ResumeExternalItem]] = None

    @field_validator("github_url", "linkedin_url", "portfolio_url")
    @classmethod
    def validate_profile_urls(cls, v: Optional[str], info: ValidationInfo) -> Optional[str]:
        return validate_safe_http_url(v, field_name=info.field_name or "url", allow_empty=True)


class ResumeRegenerateSectionRequest(BaseModel):
    section: str = Field(..., pattern="^(summary|projects|skills|achievements)$")
    custom_instruction: Optional[str] = None


# ----------------------------------------------------
# P0: Roadmap Data Models
# ----------------------------------------------------

class SkillGapItem(BaseModel):
    skill: str
    tier: str  # "learn" | "strengthen" | "revision"
    priority: str  # "High Priority — Learn" | "Medium Priority — Strengthen" | "Revision — Interview Ready"
    reason: str
    current_evidence: str
    target_goal: str
    suggested_resources: list[str] = Field(default_factory=list)


class PreparationModuleItem(BaseModel):
    id: str
    title: str
    focus: str
    priority: str
    estimated_hours: int
    days_to_complete: int
    topics: list[str] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    learning_objectives: list[str] = Field(default_factory=list)
    practice_types: list[str] = Field(default_factory=list)
    milestones: list[str] = Field(default_factory=list)


class StudentPreparationRoadmapResponse(BaseModel):
    recruitment_request_id: int
    job_title: str
    company_name: str
    match_score: float
    deadline: Optional[str] = None
    is_deadline_flexible: bool = True
    overall_strategy: str
    skill_gaps: dict[str, list[SkillGapItem]]  # {"learn": [...], "strengthen": [...], "revision": [...]}
    modules: list[PreparationModuleItem]
    roadmap: dict[str, Any] = Field(default_factory=dict)
    checklist_state: dict[str, bool]
    resume_approved_by_student: bool


# ----------------------------------------------------
# P1: Learn & Practice + Project Defense Data Models
# ----------------------------------------------------

class TopicPracticeQuestion(BaseModel):
    id: str
    type: str  # "coding" | "sql" | "scenario" | "analytical"
    title: str
    prompt: str
    difficulty: str
    starter_code: Optional[str] = None
    hint: Optional[str] = None


class TopicInterviewQuestion(BaseModel):
    question: str
    difficulty: str  # "basic" | "intermediate" | "advanced" | "scenario"
    expected_points: list[str]
    sample_answer: str
    follow_up: Optional[str] = None


class TopicLearningModuleResponse(BaseModel):
    topic_key: str
    title: str
    domain_name: str
    skill_tier: str  # "learn" | "strengthen" | "revision"
    why_it_matters: str
    concept_explanation: str
    examples: list[dict[str, str]]
    visual_diagram: Optional[dict[str, Any]] = None  # {"mermaid_chart": "...", "title": "...", "description": "..."}
    practice_questions: list[TopicPracticeQuestion]
    interview_questions: list[TopicInterviewQuestion]
    user_progress: Optional[dict[str, Any]] = None


class PracticeSubmissionRequest(BaseModel):
    topic_key: str
    question_id: str
    submission: str = Field(..., min_length=2)


class PracticeEvaluationResponse(BaseModel):
    passed: bool
    score: float  # 0 to 100
    feedback: str
    explanation: str
    mistake_analysis: Optional[str] = None
    ideal_solution: str
    follow_up_advice: str


class ProjectDefenseGuide(BaseModel):
    project_id: int
    project_title: str
    problem_statement: str
    architecture_summary: str
    tech_stack_justification: list[dict[str, str]]
    candidate_contribution: str
    implementation_challenges: list[dict[str, str]]
    limitations_and_future_improvements: list[str]
    defense_questions: list[dict[str, Any]]


class StudentProjectDefenseListResponse(BaseModel):
    projects: list[ProjectDefenseGuide]


# ----------------------------------------------------
# P2: Mock Interview Data Models
# ----------------------------------------------------

class MockInterviewQuestionItem(BaseModel):
    index: int
    round_type: str  # "technical" | "scenario" | "project_defense" | "hr"
    question: str
    context: Optional[str] = None
    evaluation_criteria: list[str]


class MockInterviewSubmitRequest(BaseModel):
    session_id: int
    question_index: int
    answer: str = Field(..., min_length=5)


class MockInterviewAnswerEvaluation(BaseModel):
    question_index: int
    accuracy_score: float  # 0 to 100
    reasoning_score: float
    practical_score: float
    communication_score: float
    overall_score: float
    feedback: str
    correct_explanation: str
    areas_for_improvement: list[str]
    follow_up_recommendation: Optional[str] = None


class MockInterviewSessionResponse(BaseModel):
    session_id: int
    recruitment_request_id: int
    round_type: str
    status: str  # "in_progress" | "completed"
    questions: list[MockInterviewQuestionItem]
    answers: list[dict[str, Any]]
    evaluations: list[dict[str, Any]]
    total_score: float = 0.0
    overall_feedback: Optional[str] = None
    created_at: datetime


# ----------------------------------------------------
# 9. HR Candidate Protected Portfolio
# ----------------------------------------------------

class CandidatePortfolioResponse(BaseModel):
    student_id: int
    full_name: str
    email: str
    college_name: Optional[str] = None
    college_code: Optional[str] = None
    domain_name: Optional[str] = None
    target_role: Optional[str] = None
    cui_score: float
    curriculum_progress: dict[str, Any]
    skills: list[dict[str, Any]]
    verified_credentials: list[dict[str, Any]]
    projects: list[dict[str, Any]]
    diagnostic_summary: Optional[dict[str, Any]] = None


# ----------------------------------------------------
# 10. HR Dashboard Metrics
# ----------------------------------------------------

class HRDashboardMetricsResponse(BaseModel):
    active_requests_count: int
    total_shortlisted_candidates: int
    assessments_conducted: int
    interviews_scheduled: int
    recent_requests: list[RecruitmentRequestResponse]
    pending_shortlists: list[RecruitmentShortlistResponse]
