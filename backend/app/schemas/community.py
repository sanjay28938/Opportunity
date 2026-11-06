from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class AuthorInfo(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: str
    role: str


class ProblemSolutionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    problem_id: int
    user_id: int
    author: AuthorInfo
    solution_text: str
    code_snippet: str | None = None
    is_accepted: bool = False
    created_at: datetime


class ProblemSolutionCreate(BaseModel):
    solution_text: str = Field(..., min_length=5, description="Explanation or solution response")
    code_snippet: str | None = Field(default=None, description="Optional solution code snippet")


class CommunityProblemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    college_id: int
    user_id: int
    author: AuthorInfo
    title: str
    description: str
    code_snippet: str | None = None
    domain: str
    status: str
    solution_count: int
    has_accepted_solution: bool
    created_at: datetime


class CommunityProblemDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    college_id: int
    user_id: int
    author: AuthorInfo
    title: str
    description: str
    code_snippet: str | None = None
    domain: str
    status: str
    has_accepted_solution: bool
    created_at: datetime
    solutions: list[ProblemSolutionResponse]


class CommunityProblemCreate(BaseModel):
    title: str = Field(..., min_length=5, max_length=200, description="Brief title of the technical issue or concept question")
    description: str = Field(..., min_length=10, description="Detailed problem statement, error log, or question")
    code_snippet: str | None = Field(default=None, description="Optional buggy code or reproducible snippet")
    domain: str = Field(default="General", description="Target domain, e.g., Full Stack Web, Python, Java, Data Analytics")
