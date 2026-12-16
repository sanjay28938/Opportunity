"""Additively seed roadmap-derived topics into the Main curriculum.

Safety properties:
- No existing week, day, task, hint, concept or progress row is modified or deleted.
- Existing domains receive one additional ``Concept`` per day (182 per domain).
- A domain that has no Main DB row yet (AI Engineer) is created with its own
  26 weeks and 182 days; no other domain rows are created.
- Fully idempotent: re-running skips concept IDs that already exist.
"""

from __future__ import annotations

import logging
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.curriculum.roadmap_curriculum import (
    concept_id,
    content_blocks,
    domain_keys,
    domain_spec,
)
from app.database import SessionLocal
from app.models.curriculum import CurriculumDay, CurriculumWeek
from app.models.domain import Domain
from app.models.curriculum import Concept

logger = logging.getLogger("opportunity.curriculum.roadmap_seeder")


def _difficulty(week: int) -> str:
    if week <= 4:
        return "basic"
    if week <= 16:
        return "intermediate"
    return "advanced"


def _get_or_create_week(db: Session, domain_id: int, record: dict[str, Any]) -> tuple[CurriculumWeek, bool]:
    week = db.execute(
        select(CurriculumWeek).where(
            CurriculumWeek.domain_id == domain_id,
            CurriculumWeek.week_number == record["week"],
        )
    ).scalar_one_or_none()
    if week is None:
        week = CurriculumWeek(
            domain_id=domain_id,
            week_number=record["week"],
            title=f"Week {record['week']} — Stage {record['stage']}: {record['stage_title']}",
            goal=record["topic"],
            status="published",
            version=1,
            reviewer_note="Roadmap-derived track (2026-12-11)",
        )
        db.add(week)
        db.flush()
        return week, True
    return week, False


def _get_or_create_day(db: Session, week: CurriculumWeek, record: dict[str, Any]) -> tuple[CurriculumDay, bool]:
    day = db.execute(
        select(CurriculumDay).where(
            CurriculumDay.week_id == week.id,
            CurriculumDay.day_number == record["day"],
        )
    ).scalar_one_or_none()
    if day is None:
        day = CurriculumDay(
            week_id=week.id,
            day_number=record["day"],
            day_type="learn",
            title=record["topic"][:200],
            goal=record["instruction"],
            estimated_minutes=150,
            prepare_items=[],
            recap_questions=[],
            status="published",
            version=1,
            reviewer_note="Roadmap-derived track (2026-12-11)",
        )
        db.add(day)
        db.flush()
        return day, True
    return day, False


def seed_roadmap_topics(db: Session, keys: list[str] | None = None) -> dict[str, int]:
    """Seed roadmap concepts for every domain (or only the given domain keys)."""
    totals = {"domains": 0, "weeks_created": 0, "days_created": 0, "concepts_created": 0, "concepts_skipped": 0}
    for key in (keys or domain_keys()):
        spec = domain_spec(key)
        name = spec["db_domain_name"]
        domain = db.execute(select(Domain).where(Domain.name == name)).scalar_one_or_none()
        if domain is None:
            if name != "AI Engineer":
                logger.warning("Skipping unknown Main DB domain %r for %s", name, key)
                continue
            domain = Domain(
                name=name,
                description="Local, role-aware AI engineering track derived from the OpportunityAI roadmap PDFs.",
                version_tag="roadmap-2026-12",
            )
            db.add(domain)
            db.flush()
        created_weeks = created_days = created_concepts = skipped = 0
        for record in spec["days"]:
            week, week_created = _get_or_create_week(db, domain.id, record)
            created_weeks += int(week_created)
            day, day_created = _get_or_create_day(db, week, record)
            created_days += int(day_created)
            cid = concept_id(key, record["week"], record["day"])
            existing = db.get(Concept, cid)
            if existing is not None:
                skipped += 1
                continue
            concept = Concept(
                id=cid,
                day_id=day.id,
                order_index=100 + (record["day"] - 1),
                title=record["topic"][:200],
                estimated_minutes=10,
                is_core=True,
                difficulty=_difficulty(record["week"]),
                tier="essential",
                visual_needed=False,
                prerequisites=[],
                visual_waived=True,
                visual_waived_reason="Roadmap topic uses authoritative text sources; no 3D visualizer in source material.",
                content_blocks=content_blocks(record),
                status="published",
                version=1,
                reviewer_note=f"Roadmap {key} · stage {record['stage']} · {record['phase']}",
            )
            db.add(concept)
            created_concepts += 1
        db.commit()
        totals["domains"] += 1
        totals["weeks_created"] += created_weeks
        totals["days_created"] += created_days
        totals["concepts_created"] += created_concepts
        totals["concepts_skipped"] += skipped
        logger.info("Roadmap seed %s: weeks=%d days=%d concepts=%d skipped=%d",
                    key, created_weeks, created_days, created_concepts, skipped)
    return totals


if __name__ == "__main__":
    db = SessionLocal()
    try:
        print(seed_roadmap_topics(db))
    finally:
        db.close()
