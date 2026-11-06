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
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
