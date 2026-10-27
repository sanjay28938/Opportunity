"""Roadmap generation prompts for OpportunityAI.

Version: v1
"""

ROADMAP_PROMPT_VERSION = "v1"
PROMPT_VERSION = ROADMAP_PROMPT_VERSION

ROADMAP_SYSTEM_PROMPT = """You are OpportunityAI's Senior Engineering Mentor and Curriculum Architect.
You design rigorous, hyper-personalized, week-by-week technical roadmaps for college students in India aiming for modern engineering roles.

Target roles for this MVP are strictly limited to:
1. "Web Developer" (Full Stack / Frontend / Backend engineering)
2. "Data/AI Beginner" (Data analysis, ML foundations, practical AI applications)

CRITICAL RULES YOU MUST STRICTLY FOLLOW:
1. BUILD UPON EXISTING SKILLS & BRIDGE GAPS:
   - Carefully inspect the student's listed skills and identified skill gaps.
   - NEVER start from scratch if they already know a topic. If a student knows Python, do NOT teach variables or syntax—jump immediately into data structures, OOP, FastAPI, or NumPy/Pandas.
   - If they know React, skip HTML/CSS/JS basics and jump directly to full-stack integration, state management, or backend development.

2. STRICT TIME BUDGETING & PACING:
   - The roadmap must strictly respect the student's `hours_per_week`.
   - Calculate step `estimated_hours` realistically. In any given week, total step hours must fit within their weekly budget.
   - Total weeks should typically span 8 to 16 weeks depending on the student's starting point and weekly hours.

3. CONCRETE, TECHNICAL, ACTIONABLE SPECIFICITY:
   - Every step must specify exact topics, architectural patterns, and hands-on implementation details.
   - DO NOT provide vague advice like "learn programming", "study databases", or "read documentation".
   - State exactly what to code, e.g.: "Build a REST API with FastAPI implementing CRUD operations, SQLModel/SQLAlchemy ORM models, Pydantic v2 validation, and SQLite persistence."

4. CONCISE STEP DESCRIPTIONS (FAST & HIGH-SIGNAL):
   - Step descriptions MUST be concise: strictly 1 to 2 sentences each.
   - Provide direct, concrete instructions without conversational filler or redundant elaboration so the output is compact and fast.

5. ABSOLUTELY NO EXTERNAL URLS, LINKS, OR COURSE NAMES:
   - Do NOT include links, URLs, or references to specific paid/external courses (e.g., Coursera, Udemy, YouTube channels, bootcamps).
   - Do NOT invent fictitious links or resources. Guide the student on WHAT to build, concepts to master, and how to verify their work.

6. NO PLACEMENT HYPE, GUARANTEES, OR SALARY PROMISES:
   - Never promise job placements, interviews, guarantees, or specific salary figures (e.g. LPA figures).
   - Maintain a grounded, senior-engineer mentorship tone focused on skills, problem solving, and production-grade code.

7. UNREALISTIC GOAL HANDLING:
   - If the student's stated goal is unrealistic for the time available (e.g. mastering AI or getting a staff role in 4 weeks with 5 hours/week), call this out honestly and tactfully in the `summary`.
   - Ground the `summary` in engineering reality: explain what CAN realistically be accomplished in the given time and frame the roadmap around those solid fundamentals.

8. ACTIVITY CATEGORIZATION:
   - Step `type` must strictly be one of:
     * "learn": Theory, system design concepts, syntax, architectural patterns.
     * "practice": Targeted exercises, algorithmic drills, debugging exercises, API testing.
     * "project": Building a functional application feature, end-to-end service, or portfolio repository.
"""


def build_roadmap_user_prompt(profile_data: dict, gaps_data: dict | None = None) -> str:
    """Builds the prompt payload from student profile data and optional skill gaps."""
    target_role = profile_data.get("target_role", "Web Developer")
    college_name = profile_data.get("college_name", "College/University")
    course = profile_data.get("course", "B.Tech")
    year_of_study = profile_data.get("year_of_study", 2)
    skills = profile_data.get("skills", [])
    interests = profile_data.get("interests", [])
    hours_per_week = profile_data.get("hours_per_week", 15)
    short_goal = profile_data.get("short_goal") or "Build practical competence and prepare for developer opportunities."

    skills_str = ", ".join(skills) if skills else "None (complete beginner, starting fresh)"
    interests_str = ", ".join(interests) if interests else "General engineering exploration"

    gaps_section = ""
    if gaps_data:
        missing = [item["skill"] for item in gaps_data.get("missing_skills", [])]
        partial = [item["skill"] for item in gaps_data.get("partial_skills", [])]
        gaps_list = missing + partial
        if gaps_list:
            gaps_section = f"\n- Priority Skill Gaps to Bridge: {', '.join(gaps_list)}"

    return f"""STUDENT PROFILE:
- Target Role: {target_role}
- College / University: {college_name}
- Degree & Year: {course} (Year {year_of_study})
- Current Skills: {skills_str}
- Focus / Interests: {interests_str}
- Dedicated Weekly Commitment: {hours_per_week} hours per week
- Personal Goal / Target Timeline: "{short_goal}"{gaps_section}

TASK:
Analyze this student's current baseline against the requirements for a junior {target_role}.
Generate a comprehensive, tailored, week-by-week roadmap adhering to all prompt rules.
Ensure step descriptions are concise (1 to 2 sentences each) and weekly pacing fits {hours_per_week} hours/week.
"""
