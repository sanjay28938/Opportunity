from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator

TargetRoleType = Literal["Web Developer", "Data/AI Beginner"]


class ProfileUpsertRequest(BaseModel):
    college_name: str = Field(
        ...,
        min_length=2,
        max_length=200,
        description="Name of the university or college",
    )
    course: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Degree/Course (e.g., B.Tech CSE, BCA, MCA)",
    )
    year_of_study: int = Field(
        ...,
        ge=1,
        le=6,
        description="Current year of college (1 to 6)",
    )
    skills: list[str] = Field(
        ...,
        min_length=1,
        max_length=20,
        description="List of skills (1 to 20 items, max 50 chars each)",
    )
    interests: list[str] = Field(
        default_factory=list,
        max_length=15,
        description="List of career or technical interests (max 15 items)",
    )
    target_role: TargetRoleType = Field(
        ...,
        description="Target career track for MVP",
    )
    hours_per_week: int = Field(
        ...,
        ge=1,
        le=60,
        description="Dedicated hours per week available for learning",
    )
    short_goal: str | None = Field(
        default=None,
        max_length=300,
        description="Brief personal goal or target timeline (max 300 characters)",
    )

    @field_validator("skills", "interests")
    @classmethod
    def clean_and_validate_string_lists(cls, values: list[str]) -> list[str]:
        cleaned = [item.strip() for item in values if item and item.strip()]
        for item in cleaned:
            if len(item) > 50:
                raise ValueError(f"List item '{item[:20]}...' exceeds maximum allowed length of 50 characters")
        return cleaned

    @field_validator("college_name", "course")
    @classmethod
    def strip_whitespace(cls, value: str) -> str:
        return value.strip()


class ProfileResponse(BaseModel):
    id: int
    user_id: int
    college_name: str
    course: str
    year_of_study: int
    skills: list[str]
    interests: list[str]
    target_role: TargetRoleType
    hours_per_week: int
    short_goal: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
