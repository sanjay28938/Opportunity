from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, ConfigDict, Field


class SubscriptionTierResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    description: str
    price_inr: int
    billing_cycle: str
    accessible_domains: list[int]
    can_run_practical_projects: bool
    can_issue_credentials: bool
    monthly_runner_hours: int


class UserSubscriptionStatusResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    tier_code: str
    tier_name: str
    status: str
    is_active: bool
    accessible_domains: list[int]
    can_run_practical_projects: bool
    can_issue_credentials: bool
    monthly_runner_hours: int
    expires_at: Optional[datetime] = None
    institutional_package_name: Optional[str] = None


class AssignSubscriptionRequest(BaseModel):
    user_id: int
    tier_code: str
    duration_days: Optional[int] = None


class CollegePackageCreate(BaseModel):
    college_id: int
    package_code: str = Field(min_length=8, max_length=64)
    name: str
    max_student_seats: int = Field(default=100, ge=1)
    max_faculty_seats: int = Field(default=5, ge=1)
    valid_duration_days: int = Field(default=365, ge=1)


class CollegePackageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    college_id: int
    package_code: str
    name: str
    max_student_seats: int
    used_student_seats: int
    available_student_seats: int
    status: str
    valid_from: datetime
    valid_until: datetime


class ClaimSeatRequest(BaseModel):
    package_code: str = Field(min_length=8, max_length=64)
