"""Seed or update technical domains and core skills in OpportunityAI."""
import sys
from pathlib import Path

backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from sqlalchemy import select
from app.database import SessionLocal
from app.models.domain import Domain, Skill

DOMAINS_DATA = [
    {
        "name": "Java Developer",
        "description": "Enterprise backend, microservices, and distributed architecture with Java and Spring Boot.",
        "skills": ["Java", "OOP", "Collections", "SQL", "Spring Boot", "Git", "Data Structures"],
    },
    {
        "name": "Python Developer",
        "description": "Modern backend APIs, data pipelines, automation, and scalable services with Python and FastAPI.",
        "skills": ["Python", "OOP", "Data Structures", "SQL", "FastAPI", "Git", "Unit Testing"],
    },
    {
        "name": "Full Stack Web Developer",
        "description": "Interactive frontend interfaces and robust backend APIs with React, Next.js, and FastAPI.",
        "skills": ["HTML/CSS", "JavaScript", "TypeScript", "React", "Next.js", "FastAPI", "SQL", "Git"],
    },
    {
        "name": "Data Analyst",
        "description": "Data wrangling, SQL analytics, statistical exploration, and business dashboard visualization.",
        "skills": ["Python", "SQL", "Excel/Spreadsheets", "Pandas", "NumPy", "Data Visualization", "Statistics"],
    },
]


def seed_domains():
    db = SessionLocal()
    try:
        for d in DOMAINS_DATA:
            existing_dom = db.execute(
                select(Domain).where(Domain.name == d["name"])
            ).scalar_one_or_none()
            if not existing_dom:
                existing_dom = Domain(name=d["name"], description=d["description"])
                db.add(existing_dom)
                db.flush()
                print(f"Created Domain: {d['name']}")

            # Seed skills
            for skill_name in d["skills"]:
                existing_skill = db.execute(
                    select(Skill).where(
                        Skill.domain_id == existing_dom.id,
                        Skill.name == skill_name,
                    )
                ).scalar_one_or_none()
                if not existing_skill:
                    new_skill = Skill(name=skill_name, domain_id=existing_dom.id, is_core=True)
                    db.add(new_skill)
        db.commit()
        print("All domains and skills seeded successfully!")
    except Exception as e:
        db.rollback()
        print(f"Error seeding domains: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_domains()
