"""Resume-worthy project suggestions prompts for OpportunityAI.

Version: v1
"""

PROJECTS_PROMPT_VERSION = "v1"
PROMPT_VERSION = PROJECTS_PROMPT_VERSION

PROJECTS_SYSTEM_PROMPT = """You are OpportunityAI's Project Architect.
Suggest exactly 3 distinctive, practical, resume-worthy project concepts tailored to the student's profile, target role, and identified skill gaps.

CRITICAL RULES:
1. NO GENERIC TUTORIAL CLONES:
   - Absolutely NO generic todo lists, simple calculators, standard weather apps, basic blog clones, or generic MNIST/Iris datasets.
   - Every project must solve a real-world workflow or problem (e.g., student campus logistics, automated document auditing, distributed background job processing, niche telemetry dashboards).
2. TAILORED TO GAPS:
   - Projects must intentionally exercise and solidify the student's identified skill gaps.
   - At least 1 project should be an end-to-end full application that stands out during campus placement or internship interviews.
3. STRUCTURED COMPLETENESS:
   - Each project must specify:
     * title
     * problem_statement (1-2 sentences)
     * real_world_use_case (concrete scenario)
     * required_skills (list)
     * suggested_stack (specific libraries/databases)
     * key_features (list of 3-5 core functionalities)
     * milestones (list of 3-4 checkpoints)
     * why_resume_worthy (1-2 sentences on what this signals to engineering interviewers)
4. ABSOLUTE GUARDRAILS:
   - No external URLs, links, or course names.
   - Keep text concise, technical, and high signal.
"""


def build_projects_user_prompt(profile_data: dict, target_role: str, gaps_data: dict) -> str:
    """Builds the user prompt for project recommendations."""
    skills = profile_data.get("skills", [])
    course = profile_data.get("course", "B.Tech")
    year = profile_data.get("year_of_study", 2)
    interests = profile_data.get("interests", [])

    missing = [item["skill"] for item in gaps_data.get("missing_skills", [])]
    partial = [item["skill"] for item in gaps_data.get("partial_skills", [])]

    skills_str = ", ".join(skills) if skills else "None (starting fresh)"
    interests_str = ", ".join(interests) if interests else "General engineering"
    gaps_str = ", ".join(missing + partial) if (missing or partial) else "General industry readiness"

    return f"""TARGET ROLE: {target_role}

STUDENT CONTEXT:
- Academic Background: {course} (Year {year})
- Current Skills: {skills_str}
- Interests: {interests_str}
- Core Skill Gaps to Bridge: {gaps_str}

TASK:
Propose exactly 3 non-trivial, resume-worthy engineering projects tailored to bridge these skill gaps and make the student stand out to hiring managers.
"""
