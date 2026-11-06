from pydantic import BaseModel, Field


class ProjectPortfolioItem(BaseModel):
    title: str
    problem_statement: str
    real_world_use_case: str
    required_skills: list[str]
    suggested_stack: list[str]
    key_features: list[str]
    milestones: list[str]
    why_resume_worthy: str
    readme_markdown: str = Field(..., description="Complete GitHub-ready README.md string")
    resume_bullet_points: list[str] = Field(..., description="Action-oriented ATS resume bullet points in Google XYZ format")


class SkillCategoryGroup(BaseModel):
    category: str
    skills: list[str]


class PortfolioResponse(BaseModel):
    plan_id: int
    target_role: str
    summary_pitch: str
    projects: list[ProjectPortfolioItem]
    skill_matrix: list[SkillCategoryGroup]
