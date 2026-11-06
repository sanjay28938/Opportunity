"""Offline Mock AI Plan Generator for OpportunityAI development mode.

Generates realistic, tailored career plans using the student's real profile
(target_role, duration_months, starting_level, skills, course, year) without calling the Gemini API.
"""
from typing import Any
from app.ai.template_generator import generate_template_plan
from app.schemas.plan import PlanResult


def generate_mock_plan(profile_data: dict[str, Any]) -> PlanResult:
    """Constructs a realistic, customized PlanResult from the student's profile."""
    return generate_template_plan(profile_data)
