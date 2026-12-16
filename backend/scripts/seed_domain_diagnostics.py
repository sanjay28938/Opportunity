"""Seed authored diagnostic assessments for domains 5-10 (FDE, Backend,
Data Scientist, AI/ML Engineer, Data Engineer, UI/UX Designer).

For each domain:
- Ensures Skill rows exist for the registry competencies (exact names).
- Inserts the 30 hand-authored questions from
  ``app.curriculum.diagnostic_questions`` as status='approved'.
- Creates one active TestSet ordered to the REQUIRED_COMPOSITION grid and
  validates it with diagnostic_service.validate_test_set_composition.

Idempotent: a domain with an existing active test set is skipped.
Safety guard: refuses to run against a database file named
``opportunity.db`` (the live Main DB) unless ``--live`` is passed.
Run it against an isolated clone first (set DATABASE_URL accordingly).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import select  # noqa: E402

from app.curriculum.diagnostic_questions import DIAGNOSTIC_QUESTIONS  # noqa: E402
from app.database import SessionLocal, engine  # noqa: E402
from app.models.domain import Domain, Skill  # noqa: E402
from app.models.question import Question, TestSet, TestSetQuestion  # noqa: E402
from app.services.diagnostic_service import validate_test_set_composition  # noqa: E402
from app.services.domain_registry import get_domain_registry_entry  # noqa: E402

DIFFICULTY_ORDER = {"basic": 0, "intermediate": 1, "advanced": 2}


def _guard_live_db(allow_live: bool) -> None:
    url = str(engine.url) if engine is not None else ""
    print(f"Target database: {url}")
    if not allow_live and Path(url.rsplit("/", 1)[-1].split("?")[0]).name == "opportunity.db":
        raise SystemExit(
            "Refusing to seed the live Main DB (opportunity.db). "
            "Point DATABASE_URL at an isolated clone, or pass --live explicitly."
        )


def seed_domain(db, domain_id: int) -> dict:
    entry = get_domain_registry_entry(domain_id)
    if entry is None:
        raise ValueError(f"No registry entry for domain {domain_id}")
    domain = db.execute(select(Domain).where(Domain.name == entry.name)).scalars().first()
    if domain is None:
        domain = db.execute(select(Domain).where(Domain.id == domain_id)).scalars().first()
    if domain is None:
        raise ValueError(f"DB Domain row missing for registry domain {domain_id} ({entry.name})")

    existing_set = db.execute(
        select(TestSet).where(TestSet.domain_id == domain.id, TestSet.status == "active")
    ).scalars().first()
    if existing_set is not None:
        return {"domain_id": domain_id, "status": "skipped_existing_active_set", "test_set_id": existing_set.id}

    # Ensure exact-name skill rows for every registry competency.
    skill_ids: list[int] = []
    created_skills = 0
    for competency in entry.suggested_competencies:
        row = db.execute(
            select(Skill).where(Skill.domain_id == domain.id, Skill.name == competency)
        ).scalars().first()
        if row is None:
            row = Skill(domain_id=domain.id, name=competency[:100], is_core=True)
            db.add(row)
            db.flush()
            created_skills += 1
        skill_ids.append(row.id)

    questions = sorted(
        DIAGNOSTIC_QUESTIONS[domain_id],
        key=lambda q: DIFFICULTY_ORDER[q[0]],
    )
    created_questions = []
    for difficulty, pattern, skill_idx, text, options, correct, explanation in questions:
        q = Question(
            domain_id=domain.id,
            skill_id=skill_ids[skill_idx],
            pattern=pattern,
            difficulty=difficulty,
            question_text=text,
            options=list(options),
            correct_answer=correct,
            explanation=explanation,
            status="approved",
            reviewer_note="Authored domain diagnostic bank (composition-validated)",
        )
        db.add(q)
        created_questions.append(q)
    db.flush()

    test_set = TestSet(
        domain_id=domain.id,
        name=f"{entry.name} Diagnostic Assessment (v1)",
        version=1,
        status="active",
    )
    db.add(test_set)
    db.flush()
    for position, q in enumerate(created_questions, start=1):
        db.add(TestSetQuestion(test_set_id=test_set.id, question_id=q.id, position=position))
    db.flush()

    valid, _ready, _counts, errors = validate_test_set_composition(db, test_set)
    if not valid:
        db.rollback()
        raise ValueError(f"Domain {domain_id} composition invalid: {errors}")

    db.commit()
    return {
        "domain_id": domain_id,
        "status": "seeded",
        "test_set_id": test_set.id,
        "questions": len(created_questions),
        "skills_created": created_skills,
        "composition_valid": True,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--domains", default="5,6,7,8,9,10")
    parser.add_argument("--live", action="store_true", help="Allow seeding the live opportunity.db")
    args = parser.parse_args()

    _guard_live_db(args.live)
    domain_ids = [int(x) for x in args.domains.split(",") if x.strip()]
    db = SessionLocal()
    try:
        for domain_id in domain_ids:
            result = seed_domain(db, domain_id)
            print(result)
    finally:
        db.close()


if __name__ == "__main__":
    main()
