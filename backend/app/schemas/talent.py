from datetime import datetime
from typing import Any, Literal, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.safe_url import validate_safe_http_url


class CompanyBase(BaseModel):
    name: str
    slug: str
    website: str
    industry: str
    description: str
    logo_url: Optional[str] = None

    @field_validator("website")
    @classmethod
    def validate_website(cls, v: str) -> str:
        validated = validate_safe_http_url(v, field_name="website", allow_empty=False)
        assert validated is not None
        return validated

    @field_validator("logo_url")
    @classmethod
    def validate_logo_url(cls, v: Optional[str]) -> Optional[str]:
        return validate_safe_http_url(v, field_name="logo_url", allow_empty=True)


class CompanyCreate(CompanyBase):
    pass


class CompanyResponse(CompanyBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_verified: bool
    created_at: datetime


class JobPostingCreate(BaseModel):
    title: str
    slug: str
    domain_id: Optional[int] = None
    description: str
    required_skills: list[str] = Field(default_factory=list)
    minimum_cui: float = Field(default=0.75, ge=0.0, le=1.0)
    minimum_completed_projects: int = Field(default=1, ge=0)
    requires_verified_credentials: bool = True
    location: str = "Remote / Hybrid"
    employment_type: str = "full_time"


class JobPostingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company_id: int
    title: str
    slug: str
    domain_id: Optional[int]
    description: str
    required_skills: list[str]
    minimum_cui: float
    minimum_completed_projects: int
    requires_verified_credentials: bool
    status: str
    location: str
    employment_type: str
    created_at: datetime


class DiscoveredCandidateItem(BaseModel):
    user_id: int
    full_name: str
    email: str
    college_name: Optional[str] = None
    overall_cui: Optional[float] = None
    completed_projects_count: int
    credentials_count: int
    verified_mastered_concepts_count: int
    readiness_score: float
    top_domain_name: Optional[str] = None
    badges_count: int


class CandidateSearchResponse(BaseModel):
    total_matches: int
    candidates: list[DiscoveredCandidateItem]


class JobApplicationCreate(BaseModel):
    cover_note: Optional[str] = None


class JobApplicationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    job_posting_id: int
    user_id: int
    status: str
    cover_note: Optional[str] = None
    student_cui_snapshot: Optional[float] = None
    verified_credentials_count_snapshot: int
    applied_at: datetime


class CandidateInvitationCreate(BaseModel):
    company_id: int
    job_posting_id: Optional[int] = None
    student_id: int
    message: str


class CandidateInvitationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company_id: int
    company_name: str
    job_posting_id: Optional[int]
    job_title: Optional[str]
    student_id: int
    status: str
    invitation_message: str
    created_at: datetime
