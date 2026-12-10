from datetime import datetime
from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field

RiskLevel = Literal["HIGH", "MEDIUM", "LOW"]


class CohortHealthSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    college_id: int
    college_name: str
    total_students: int
    active_students_7d: int
    average_cui: float | None
    mastery_rate_pct: float
    completed_projects_count: int
    credentials_issued_count: int


class ConceptBottleneckItem(BaseModel):
    concept_id: str
    concept_title: str
    domain_name: str
    struggling_students_count: int
    struggling_percentage: float
    top_misconceptions: list[str]
    recommended_pedagogical_action: str


class ConceptBottlenecksResponse(BaseModel):
    college_id: int
    total_bottlenecks: int
    items: list[ConceptBottleneckItem]


class AtRiskStudentItem(BaseModel):
    user_id: int
    full_name: str
    email: str
    risk_level: RiskLevel
    overall_cui: float | None
    struggling_concepts_count: int
    unresolved_misconceptions_count: int
    days_inactive: int
    primary_risk_factor: str
    recommended_intervention: str


class AtRiskStudentsResponse(BaseModel):
    college_id: int
    high_risk_count: int
    medium_risk_count: int
    low_risk_count: int
    students: list[AtRiskStudentItem]


class PlacementCandidateItem(BaseModel):
    user_id: int
    full_name: str
    email: str
    readiness_score: float
    overall_cui: float | None
    projects_completed: int
    credentials_issued: int
    verified_mastered_concepts: int


class PlacementReadinessResponse(BaseModel):
    college_id: int
    average_readiness_score: float
    ready_count: int
    progressing_count: int
    needs_support_count: int
    candidates: list[PlacementCandidateItem]
