"""Manual quality evaluation script for AI roadmap generation.

Runs sample student profiles through OpportunityAI's Gemini roadmap generator.
Supports running all profiles with pacing or selecting a single profile via CLI.
"""
import os
import sys
import time

# Ensure backend root is on Python module path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.config import settings
from app.services.plan_service import generate_roadmap

SAMPLE_PROFILES = [
    {
        "id": "1_first_year_no_skills",
        "index": 1,
        "name": "Profile 1: First-Year Student (Zero Baseline)",
        "profile": {
            "college_name": "Delhi Technological University",
            "course": "B.Tech Information Technology",
            "year_of_study": 1,
            "target_role": "Web Developer",
            "skills": [],
            "interests": ["Web Basics", "Problem Solving"],
            "hours_per_week": 10,
            "short_goal": "Start from scratch, learn programming fundamentals, and build my first websites.",
        },
    },
    {
        "id": "2_third_year_basic_python",
        "index": 2,
        "name": "Profile 2: Third-Year Student (Knows Basic Python)",
        "profile": {
            "college_name": "Anna University",
            "course": "B.Tech Computer Science",
            "year_of_study": 3,
            "target_role": "Data/AI Beginner",
            "skills": ["Python", "Basic SQL", "Git"],
            "interests": ["Data Analysis", "Predictive Modeling"],
            "hours_per_week": 15,
            "short_goal": "Turn basic Python knowledge into practical data science and build machine learning projects.",
        },
    },
    {
        "id": "3_final_year_knows_react",
        "index": 3,
        "name": "Profile 3: Final-Year Student (Frontend Specialist, Knows React)",
        "profile": {
            "college_name": "VIT Vellore",
            "course": "B.Tech Computer Science",
            "year_of_study": 4,
            "target_role": "Web Developer",
            "skills": ["HTML", "CSS", "JavaScript", "TypeScript", "React", "Tailwind CSS", "Git"],
            "interests": ["Full Stack Engineering", "System Design"],
            "hours_per_week": 20,
            "short_goal": "Fill backend and database gaps (APIs, PostgreSQL, ORM, Auth) to become full-stack ready for placement drives in 3 months.",
        },
    },
    {
        "id": "4_busy_student_5_hours",
        "index": 4,
        "name": "Profile 4: Busy Student with Semester Exams (5 Hours/Week)",
        "profile": {
            "college_name": "Mumbai University",
            "course": "BCA",
            "year_of_study": 2,
            "target_role": "Web Developer",
            "skills": ["C++", "Basic HTML"],
            "interests": ["Web APIs"],
            "hours_per_week": 5,
            "short_goal": "Very limited time due to academic schedule. Need a low-intensity, sustainable roadmap.",
        },
    },
    {
        "id": "5_dedicated_student_25_hours",
        "index": 5,
        "name": "Profile 5: Dedicated Student on Break (25 Hours/Week)",
        "profile": {
            "college_name": "IIT Kharagpur",
            "course": "B.Tech Electrical Engineering",
            "year_of_study": 2,
            "target_role": "Data/AI Beginner",
            "skills": ["Python", "Linear Algebra", "Calculus"],
            "interests": ["Deep Learning", "Generative AI"],
            "hours_per_week": 25,
            "short_goal": "Dedicated summer break. Intensive pace to master data manipulation, ML models, and build 2 portfolio projects.",
        },
    },
    {
        "id": "6_unrealistic_goal",
        "index": 6,
        "name": "Profile 6: Student with Unrealistic Expectations",
        "profile": {
            "college_name": "Local Engineering College",
            "course": "B.Tech Mechanical Engineering",
            "year_of_study": 1,
            "target_role": "Data/AI Beginner",
            "skills": [],
            "interests": ["Artificial Intelligence"],
            "hours_per_week": 5,
            "short_goal": "Become a Principal AI Engineer at Google in 4 weeks and get a 50 LPA package without prior coding experience.",
        },
    },
]


def print_roadmap(profile_info: dict, roadmap) -> None:
    print("\n" + "=" * 80)
    print(f"  {profile_info['name']}")
    print("=" * 80)
    p = profile_info["profile"]
    print(f"Target Role:       {p['target_role']}")
    print(f"Degree & Year:     {p['course']} (Year {p['year_of_study']}) - {p['college_name']}")
    print(f"Starting Skills:   {', '.join(p['skills']) if p['skills'] else 'None'}")
    print(f"Weekly Commitment: {p['hours_per_week']} hrs/week")
    print(f"Stated Goal:       \"{p['short_goal']}\"")
    print("-" * 80)
    print(f"\n[AI SUMMARY & ASSESSMENT]\n{roadmap.summary}\n")
    print(f"Total Weeks: {roadmap.total_weeks}\n")

    for i, phase in enumerate(roadmap.phases, 1):
        weeks_str = ", ".join(str(w) for w in phase.weeks)
        print(f"  Phase {i}: {phase.name} (Weeks {weeks_str})")
        print(f"  Goal: {phase.goal}")
        print("  Steps:")
        for step in phase.steps:
            type_tag = f"[{step.type.upper()}]".ljust(11)
            print(f"    {type_tag} {step.title} (~{step.estimated_hours}h)")
            print(f"                {step.description}")
        print()


def get_target_profiles() -> list[dict]:
    """Parses optional CLI argument to run a single profile or all."""
    if len(sys.argv) <= 1:
        return SAMPLE_PROFILES

    raw_arg = sys.argv[1].strip()

    # Check if number 1 to 6
    if raw_arg.isdigit():
        target_num = int(raw_arg)
        matched = [p for p in SAMPLE_PROFILES if p["index"] == target_num]
        if matched:
            return matched
        print(f"\n[ERROR] Invalid profile number '{raw_arg}'. Choose between 1 and {len(SAMPLE_PROFILES)}.")
        sys.exit(1)

    # Match by text identifier
    matched = [
        p for p in SAMPLE_PROFILES
        if raw_arg.lower() in p["id"].lower() or raw_arg.lower() in p["name"].lower()
    ]
    if matched:
        return matched

    print(f"\n[ERROR] No profile matched argument '{raw_arg}'.")
    print(f"Usage: python scripts/test_roadmap.py [1-{len(SAMPLE_PROFILES)}]")
    sys.exit(1)


def main():
    print("=" * 80)
    print(" OpportunityAI — Manual AI Quality Evaluation Script")
    print(f" Active Model: {settings.GEMINI_MODEL}")
    print("=" * 80)

    if not settings.GEMINI_API_KEY or not settings.GEMINI_API_KEY.strip():
        print("\n[ERROR] GEMINI_API_KEY is not set in backend/.env!")
        print("Please add your key to backend/.env:")
        print("    GEMINI_API_KEY=AIzaSy...")
        print("    GEMINI_MODEL=gemini-2.5-flash")
        sys.exit(1)

    profiles_to_run = get_target_profiles()
    total_to_run = len(profiles_to_run)

    if total_to_run == 1:
        print(f"\nRunning Single Profile Mode: {profiles_to_run[0]['name']}")
    else:
        print(f"\nRunning All {total_to_run} Profiles (with 15s rate-limit pacing between each)...")

    for idx, item in enumerate(profiles_to_run, 1):
        print(f"\n>>> [{idx}/{total_to_run}] Generating roadmap for: {item['name']}...")
        try:
            roadmap = generate_roadmap(item["profile"])
            print_roadmap(item, roadmap)
        except Exception as exc:
            print(f"\n[FAILED] Error generating roadmap for {item['name']}: {exc}\n")

        # Wait 15 seconds between profiles (only if there are subsequent profiles remaining)
        if idx < total_to_run:
            print(f"⏳ Waiting 15 seconds to respect Gemini free-tier RPM limits before next profile...")
            time.sleep(15)

    print("\n" + "=" * 80)
    print(" Quality evaluation complete.")
    print("=" * 80)


if __name__ == "__main__":
    main()
