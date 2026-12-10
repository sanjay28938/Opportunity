from datetime import datetime
from pydantic import BaseModel, ConfigDict


class SkillResponse(BaseModel):
    id: int
    name: str
    is_core: bool

    model_config = ConfigDict(from_attributes=True)


class DomainResponse(BaseModel):
    id: int
    name: str
    description: str
    skills: list[SkillResponse] = []
    status: str = "ACTIVE"
    category: str = "software_engineering"
    is_enrollable: bool = True
    curriculum_ready: bool = True
    suggested_competencies: list[str] = []
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)

