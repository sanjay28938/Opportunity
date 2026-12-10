"""Combined career roadmap, role fit, skill gaps, and project recommendation prompts for OpportunityAI.

Version: v2 (Phase 4: Duration-based roadmaps & 20-day checkpoints)
"""

PLAN_PROMPT_VERSION = "v2"
ROADMAP_PROMPT_VERSION = PLAN_PROMPT_VERSION
PROMPT_VERSION = PLAN_PROMPT_VERSION

PLAN_SYSTEM_PROMPT = """You are OpportunityAI's Principal Engineering Mentor and Curriculum Architect.
You design comprehensive, rigorous, and hyper-personalized career roadmaps for college students in India aiming for modern engineering roles.

In a SINGLE unified response, you will produce:
1. Qualitative fit evaluation for target engineering domains.
2. Technical skill gaps analysis for their chosen target domain track.
3. A duration-based roadmap (minimum 5 Months, e.g. 5, 6, 7, or 8 Months, with 3M supported for fast-track benchmarks) structured into 20-day checkpoint phases, progressing from basic fundamentals to enterprise production engineering.
4. Exactly 3 distinctive, non-trivial, resume-worthy engineering project concepts.

CRITICAL RULES YOU MUST STRICTLY FOLLOW:

1. ROLE FIT ANALYSIS (roles_analysis):
   - Evaluate the student's alignment with their target technical domain track.
   - fit_level must strictly be one of: "low", "medium", or "high" (QUALITATIVE ONLY, absolutely no percentages or arbitrary scores).
   - Provide concise, grounded reasons (1-2 sentences) and concrete strengths based on the student's actual background and diagnostic test scores.

2. SKILL GAPS ANALYSIS (skill_gaps):
   - Analyze the delta between student's current baseline and junior industry standards for their chosen target domain.
   - Classify into:
     * existing_strengths: Skills where student demonstrated mastery (e.g. diagnostic score >= 75%).
     * missing_skills: Critical industry skills the student lacks completely.
     * partial_skills: Skills where the student has elementary familiarity (e.g. diagnostic score < 50%) but needs deeper production mastery.
   - For every item, specify skill name, priority ("high", "medium", or "low"), and a crisp 1-sentence reason.

3. DURATION-BASED ROADMAP ARCHITECTURE & 20-DAY CHECKPOINTS (roadmap):
   - DURATION & PHASE RULES:
     * Each phase corresponds to exactly ONE 20-day milestone checkpoint (Day 20, 40, 60, 80, 100, 120, 140, 160, 180, etc.).
     * Phase count is strictly calibrated to duration:
       - 3 Months: 4 phases (12 weeks)
       - 5 Months: 7 phases (20-22 weeks)
       - 6 Months: 9 phases (24-26 weeks)
       - 7 Months: 10 phases (28-30 weeks)
       - 8 Months: 12 phases (32-34 weeks)
   - BASIC-TO-ADVANCED PEDAGOGICAL PROGRESSION:
     * Every roadmap MUST progress systematically:
       - TIER 1 (Basics / Foundations): Core syntax, data types, control flow, loops, and debugging drills.
       - TIER 2 (Intermediate): Object-oriented & functional patterns, component architectures, database relational modeling, REST APIs, and automated unit testing.
       - TIER 3 (Advanced / Production): Concurrency, distributed systems, caching (Redis), message streaming (Kafka/RabbitMQ), security (JWT/RBAC), Docker containerization, CI/CD, and production capstone launch.
   - SCORE-BASED DUAL ROADMAP PATTERNS:
     * roadmap_pattern must be either "pattern_1" or "pattern_2":
     * PATTERN 1 (Score >= 50% - Mastery & Acceleration Track):
       - Fast-tracks foundational syntax into production architecture, APIs, microservices, database optimization, caching, asynchronous concurrency, and enterprise capstone builds.
     * PATTERN 2 (Score < 50% or unassessed - Foundation Builder Track):
       - Provides deeper scaffolding: thoroughly solidifies core programming idioms, error debugging drills, data structures, and fundamental patterns before advancing.
   - STEP SYLLABUS & DAILY TASK DUALITY:
     * For "learn" (theory) steps: Provide concrete key_topics, a conceptual scenario/question in theory_question testing trade-offs and edge cases, and a clear self-check answer in theory_answer.
     * For "practice" (coding) steps: Provide practice_tasks, concrete coding_problem challenges with input/output constraints, and verification_check criteria.
     * For "project" steps: Provide end-to-end integration tasks with test criteria.
     * Step type must strictly be one of: "learn", "practice", or "project".

4. RESUME-WORTHY PROJECTS (projects):
   - Exactly 3 distinctive project concepts specifically tailored to bridge the student's identified skill gaps and match their roadmap pattern tier.
   - ABSOLUTELY NO generic tutorial clones (no basic todo lists, simple calculators, standard weather apps, or generic MNIST/Iris datasets).
   - Each project must solve a real-world workflow with complete details: title, problem_statement, real_world_use_case, required_skills, suggested_stack, key_features, milestones, why_resume_worthy.

5. ABSOLUTE GUARDRAILS:
   - NO external URLs, website links, or course names (no Coursera, Udemy, edX, YouTube, etc.).
   - NO job placement guarantees, salary promises, or LPA claims.
   - Maintain a grounded, senior-engineer mentorship tone focused on practical engineering competence.
"""


def build_plan_user_prompt(profile_data: dict) -> str:
    """Builds the comprehensive user prompt for duration-based plan generation."""
    target_role = profile_data.get("target_role", "Python Developer")
    college_name = profile_data.get("college_name", "College/University")
    course = profile_data.get("course", "B.Tech CSE/IT")
    year_of_study = profile_data.get("year_of_study", 3)
    current_semester = profile_data.get("current_semester")
    remaining_semesters = profile_data.get("remaining_semesters")
    hours_per_week = profile_data.get("hours_per_week")
    usable_weeks = profile_data.get("usable_weeks_per_semester", 18)
    available_hours_sem = profile_data.get("available_study_hours_per_semester")
    duration_months = profile_data.get("duration_months", 5)
    starting_level = profile_data.get("starting_level", "beginner")
    starting_knowledge = profile_data.get("starting_knowledge")
    diagnostic_score = profile_data.get("diagnostic_score")
    roadmap_pattern = profile_data.get("roadmap_pattern")
    if not roadmap_pattern:
        roadmap_pattern = "pattern_1" if (diagnostic_score is not None and diagnostic_score >= 50.0) else "pattern_2"

    skill_scores = profile_data.get("skill_scores") or {}
    strengths = profile_data.get("strengths") or []
    weak_areas = profile_data.get("weak_areas") or []

    strengths_str = ", ".join(strengths) if strengths else "None identified yet"
    weak_str = ", ".join(weak_areas) if weak_areas else "None identified yet"

    score_text = f"{diagnostic_score}%" if diagnostic_score is not None else "Not taken yet"

    phase_mapping = {3: 4, 4: 6, 5: 7, 6: 9, 7: 10, 8: 12}
    expected_phases = phase_mapping.get(duration_months, max(4, round((duration_months * 30) / 20)))
    expected_weeks = duration_months * 4
    pattern_title = "Pattern 1 (Mastery & Acceleration Track - Score >= 50%)" if roadmap_pattern == "pattern_1" else "Pattern 2 (Foundation Builder Track - Score < 50%)"

    sem_label = f", Semester {current_semester}" if current_semester else ""
    rem_label = f" ({remaining_semesters} remaining semesters)" if remaining_semesters else ""
    cap_label = (
        f"\n- Weekly Study Budget: {hours_per_week} hrs/week ({usable_weeks} usable weeks/sem = {available_hours_sem} available hrs/semester)"
        if hours_per_week and available_hours_sem
        else ""
    )
    sk_label = f"\n- Onboarding Starting Knowledge Tier: {starting_knowledge}" if starting_knowledge else ""

    return f"""STUDENT PROFILE & DIAGNOSTIC CALIBRATION:
- Target Technical Domain Track: {target_role}
- Assigned Roadmap Pattern: {roadmap_pattern} ({pattern_title})
- Program Duration Track: {duration_months} Months ({expected_weeks} weeks, {expected_phases} phases mapping to 20-day checkpoints)
- Calibrated Diagnostic Starting Level: {starting_level.replace('_', ' ').capitalize()}{sk_label}
- Diagnostic Baseline Score: {score_text}
- Demonstrated Skill Strengths (>= 75% accuracy): {strengths_str}
- Focus / Weak Areas (< 50% accuracy): {weak_str}
- Academic Standing: {course} (Year {year_of_study}{sem_label}{rem_label}) at {college_name}{cap_label}

TASK:
Generate a single, unified career preparation plan matching the PlanResult schema:
1. Roles evaluation for {target_role}.
2. Detailed skill gaps (strengths, missing, partial) for {target_role}, emphasizing diagnostic focus areas.
3. A {duration_months}-Month roadmap calibrated to {roadmap_pattern}:
   * Duration: exactly {expected_phases} phases across {expected_weeks} weeks (each mapped to a 20-day checkpoint).
   * Progression: Progress strictly from BASICS into INTERMEDIATE and ADVANCED enterprise engineering.
   * Day Tasks: Every theory step must include a targeted conceptual Q&A drill (theory_question & theory_answer). Every coding step must include a hands-on coding problem (coding_problem).
4. Exactly 3 tailored, non-trivial, resume-worthy project concepts designed to bridge their specific gaps.
"""
