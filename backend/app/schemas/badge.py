from datetime import datetime
from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field

BadgeCategory = Literal[
    "ACADEMIC_EXCELLENCE",
    "DOMAIN_MASTERY",
    "PROJECT_BUILDER",
    "ENGAGEMENT_STREAK",
    "HEAD_ADMIN_HONOR",
]
BadgeTier = Literal["bronze", "silver", "gold", "platinum"]


class BadgeBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    slug: str
    name: str
    description: str
    category: str
    tier: str
    icon: str
    is_cryptographic: bool = False
    criteria_type: str
    criteria_threshold: int


class BadgeResponse(BadgeBase):
    id: int
    created_at: datetime


class UserBadgeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    badge: BadgeResponse
    awarded_at: datetime
    award_reason: str | None = None
    extra_metadata: dict[str, Any] = Field(default_factory=dict)


class AwardAdminBadgeRequest(BaseModel):
    user_id: int
    badge_slug: str
    reason: str


class DomainCompetencySummary(BaseModel):
    domain_id: int
    domain_name: str
    average_cui: float | None
    mastered_count: int
    provisional_count: int
    struggling_count: int


class VectorAverageScores(BaseModel):
    transfer: float | None
    debug: float | None
    prediction: float | None
    retention: float | None


class StudentCompetencyProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    full_name: str
    email: str
    college_name: str | None = None
    overall_cui: float | None
    vector_averages: VectorAverageScores
    domains: list[DomainCompetencySummary]
    badges: list[UserBadgeResponse]
    verified_credentials_count: int
    completed_projects_count: int
    credentials: list[dict[str, Any]] = Field(default_factory=list)
