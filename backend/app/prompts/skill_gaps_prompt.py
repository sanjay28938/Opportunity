"""Skill gaps analysis prompts for OpportunityAI.

Version: v1
"""

SKILL_GAPS_PROMPT_VERSION = "v1"
PROMPT_VERSION = SKILL_GAPS_PROMPT_VERSION

SKILL_GAPS_SYSTEM_PROMPT = """You are OpportunityAI's Technical Skill Evaluator.
Given a student's profile and their chosen target role ("Web Developer" or "Data/AI Beginner"),
identify their exact skill gaps compared against entry-level industry expectations in India.

CRITICAL RULES:
1. THREE DISTINCT CATEGORIES:
   - existing_strengths: Skills the student already knows that directly transfer to the target role.
   - missing_skills: Critical industry skills the student currently lacks completely.
   - partial_skills: Skills where the student has introductory exposure but needs production-grade depth (e.g. knows basic Python syntax, but lacks async, ORMs, or data pipelines).
2. REALISTIC PRIORITIZATION:
   - Assign priority: "high", "medium", or "low".
   - High priority must be foundational prerequisites, not niche tools.
3. CONCISE REASONING:
   - Provide a short, 1-sentence reason for each item explaining why it is relevant in production.
4. ABSOLUTE GUARDRAILS:
   - Never invent skills the student didn't list.
   - No external links, URLs, or course names.
   - No job or salary promises.
"""


def build_skill_gaps_user_prompt(profile_data: dict, target_role: str) -> str:
    """Builds the user prompt for skill gaps analysis."""
    skills = profile_data.get("skills", [])
    course = profile_data.get("course", "B.Tech")
    year = profile_data.get("year_of_study", 2)
    interests = profile_data.get("interests", [])

    skills_str = ", ".join(skills) if skills else "None (complete beginner)"
    interests_str = ", ".join(interests) if interests else "None"

    return f"""TARGET ROLE: {target_role}

STUDENT PROFILE:
- Background: {course} (Year {year})
- Current Skills: {skills_str}
- Interests: {interests_str}

TASK:
Analyze the delta between this student's current baseline and the entry-level requirements for a {target_role}.
Classify skills into:
1. existing_strengths
2. missing_skills
3. partial_skills
For every skill item, provide skill name, priority ("high", "medium", or "low"), and a crisp 1-sentence reason.
"""
