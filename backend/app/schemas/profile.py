from datetime import datetime
from typing import Literal, Any
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

TargetRoleType = str
SkillLevel = Literal["Basic", "Intermediate", "Advanced"]
StartingKnowledgeLevel = Literal["Beginner", "Intermediate", "Advanced", "Master"]

_STARTING_KNOWLEDGE_CANONICAL: dict[str, StartingKnowledgeLevel] = {
    "beginner": "Beginner",
    "intermediate": "Intermediate",
    "advanced": "Advanced",
    "master": "Master",
}


class SelfRatedSkill(BaseModel):
    skill: str = Field(..., min_length=1, max_length=100)
    level: SkillLevel = "Basic"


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
        description="Degree/Course (e.g., B.Tech CSE/IT, BCA, MCA, Other)",
    )
    year_of_study: int = Field(
        ...,
        ge=1,
        le=6,
        description="Current year of college (1 to 6)",
    )
    skills: list[str] = Field(
        default_factory=list,
        max_length=50,
        description="List of skills (1 to 50 items, max 50 chars each)",
    )
    self_rated_skills: list[SelfRatedSkill] = Field(
        default_factory=list,
        description="List of domain core skills with self-rated proficiency levels",
    )
    duration_months: int = Field(
        default=5,
        ge=3,
        le=12,
        description="Program duration in months (min 5 for new curricula, supports 3-12)",
    )
    degree_duration_years: int | None = Field(
        default=None,
        ge=1,
        le=6,
        description="Total duration of the academic degree in years (e.g., 3 for BCA, 2 for MCA)",
    )
    current_semester: int | None = Field(
        default=None,
        ge=1,
        le=12,
        description="Current semester of study (1-6 for BCA, 1-4 for MCA)",
    )
    onboarding_completed: bool = Field(
        default=True,
        description="Whether student has completed onboarding flow",
    )
    interests: list[str] = Field(
        default_factory=list,
        max_length=15,
        description="List of career or technical interests (max 15 items)",
    )
    target_role: TargetRoleType = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Target domain or career track",
    )
    domain_id: int | None = Field(
        default=None,
        description="Optional foreign key to domains table",
    )
    hours_per_week: int = Field(
        default=15,
        ge=5,
        le=30,
        description="Dedicated hours per week available for learning (5 to 30)",
    )
    usable_weeks_per_semester: int | None = Field(
        default=None,
        ge=16,
        le=20,
        description="Usable study weeks per semester (16 to 20; defaults to 18)",
    )
    starting_knowledge: StartingKnowledgeLevel | None = Field(
        default=None,
        description="Starting knowledge level: Beginner, Intermediate, Advanced, or Master",
    )
    short_goal: str | None = Field(
        default=None,
        max_length=300,
        description="Brief personal goal or target timeline (max 300 characters)",
    )

    @field_validator("starting_knowledge", mode="before")
    @classmethod
    def normalize_starting_knowledge(cls, value: Any) -> StartingKnowledgeLevel | None:
        if value is None:
            return None
        if isinstance(value, str):
            cleaned = value.strip().lower()
            if not cleaned:
                return None
            canonical = _STARTING_KNOWLEDGE_CANONICAL.get(cleaned)
            if canonical:
                return canonical
        raise ValueError("starting_knowledge must be one of: Beginner, Intermediate, Advanced, Master")

    @field_validator("skills")
    @classmethod
    def clean_skills(cls, values: list[str]) -> list[str]:
        cleaned = [item.strip() for item in values if item and item.strip()]
        for item in cleaned:
            if len(item) > 50:
                raise ValueError(f"List item '{item[:20]}...' exceeds maximum allowed length of 50 characters")
        return cleaned

    @field_validator("interests")
    @classmethod
    def clean_interests(cls, values: list[str]) -> list[str]:
        cleaned = [item.strip() for item in values if item and item.strip()]
        for item in cleaned:
            if len(item) > 50:
                raise ValueError(f"List item '{item[:20]}...' exceeds maximum allowed length of 50 characters")
        return cleaned

    @field_validator("college_name", "course")
    @classmethod
    def strip_whitespace(cls, value: str) -> str:
        return value.strip()

    @model_validator(mode="after")
    def populate_or_validate_skills(self) -> "ProfileUpsertRequest":
        if not self.skills:
            if self.self_rated_skills:
                self.skills = [s.skill for s in self.self_rated_skills]
            else:
                raise ValueError("At least one skill or self-rated skill must be provided")
        return self

    @model_validator(mode="after")
    def validate_program_and_semester_consistency(self) -> "ProfileUpsertRequest":
        clean_course = (self.course or "").strip().lower()
        is_bca = clean_course == "bca" or clean_course.startswith("bca ") or "bachelor of computer applications" in clean_course
        is_mca = clean_course == "mca" or clean_course.startswith("mca ") or "master of computer applications" in clean_course

        if is_bca:
            if self.current_semester is not None and not (1 <= self.current_semester <= 6):
                raise ValueError(f"Current semester for BCA must be between 1 and 6. Received: {self.current_semester}.")
            if self.degree_duration_years is not None and self.degree_duration_years != 3:
                raise ValueError(f"Degree duration for BCA must be 3 years. Received: {self.degree_duration_years}.")
            if self.current_semester is not None:
                self.year_of_study = (self.current_semester + 1) // 2
        elif is_mca:
            if self.current_semester is not None and not (1 <= self.current_semester <= 4):
                raise ValueError(f"Current semester for MCA must be between 1 and 4. Received: {self.current_semester}.")
            if self.degree_duration_years is not None and self.degree_duration_years != 2:
                raise ValueError(f"Degree duration for MCA must be 2 years. Received: {self.degree_duration_years}.")
            if self.current_semester is not None:
                self.year_of_study = (self.current_semester + 1) // 2

        return self



class ProfileResponse(BaseModel):
    id: int
    user_id: int
    college_name: str
    course: str
    year_of_study: int
    skills: list[str]
    self_rated_skills: list[dict[str, Any]] = Field(default_factory=list)
    duration_months: int = 3
    degree_duration_years: int | None = None
    current_semester: int | None = None
    onboarding_completed: bool = False
    interests: list[str]
    target_role: TargetRoleType
    domain_id: int | None = None
    hours_per_week: int
    usable_weeks_per_semester: int = 18
    starting_knowledge: StartingKnowledgeLevel | None = None
    total_semesters: int | None = None
    remaining_semesters: int | None = None
    available_study_hours_per_semester: int | None = None
    total_available_study_hours: int | None = None
    calendar_months_per_semester: int = 6
    calendar_weeks_per_semester: int = 26
    short_goal: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ChangeDomainRequest(BaseModel):
    domain_id: int = Field(..., description="ID of the target technical domain to switch to")


class OnboardingStatusResponse(BaseModel):
    onboarding_completed: bool
    domain_id: int | None = None
    target_role: str | None = None
    duration_months: int | None = None
    current_semester: int | None = None
    degree_duration_years: int | None = None
    hours_per_week: int | None = None
    usable_weeks_per_semester: int = 18
    remaining_semesters: int | None = None
    starting_knowledge: StartingKnowledgeLevel | None = None
