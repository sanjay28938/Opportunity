"""Tests for the roadmap-derived 6-month curriculum specification and seeder."""

from __future__ import annotations

from sqlalchemy import select, func

from app.curriculum.roadmap_curriculum import (
    concept_id,
    content_blocks,
    domain_keys,
    domain_spec,
    load_spec,
    record_for,
)
from app.curriculum.seed_roadmap_topics import seed_roadmap_topics
from app.models.curriculum import Concept


def test_roadmap_spec_integrity():
    spec = load_spec()
    keys = domain_keys()
    assert len(keys) == 11
    assert "data_engineer" in keys
    seen_ids = set()
    for key in keys:
        domain = spec["domains"][key]
        days = domain["days"]
        assert len(days) == 182
        assert {(d["week"], d["day"]) for d in days} == {
            (w, d) for w in range(1, 27) for d in range(1, 8)
        }
        for day in days:
            cid = concept_id(key, day["week"], day["day"])
            assert cid not in seen_ids
            seen_ids.add(cid)
            assert day["topic"]
            assert day["checkpoint"]
            assert day["sources"]
            assert all(s["url"].startswith("https://") for s in day["sources"])
    assert len(seen_ids) == 2002


def test_record_for_and_content_blocks():
    record = record_for("full_stack_developer", 1, 1)
    assert record["week"] == 1 and record["day"] == 1
    assert record["stage"] == 1
    blocks = content_blocks(record)
    assert blocks[0]["type"] == "theory_deep_dive"
    joined = str(blocks)
    assert record["topic"] in joined
    assert record["checkpoint"] in joined
    assert record["sources"][0]["url"] in joined


def test_seed_roadmap_topics_is_additive_and_idempotent(db_session):
    first = seed_roadmap_topics(db_session, keys=["python_developer", "ai_engineer"])
    assert first["domains"] == 2
    assert first["concepts_created"] == 364
    assert first["concepts_skipped"] == 0

    python_count = db_session.execute(
        select(func.count(Concept.id)).where(Concept.id.like("roadmap_python_developer_%"))
    ).scalar()
    ai_count = db_session.execute(
        select(func.count(Concept.id)).where(Concept.id.like("roadmap_ai_engineer_%"))
    ).scalar()
    assert python_count == 182 and ai_count == 182

    second = seed_roadmap_topics(db_session, keys=["python_developer", "ai_engineer"])
    assert second["concepts_created"] == 0
    assert second["concepts_skipped"] == 364

    sample = db_session.get(Concept, concept_id("python_developer", 26, 7))
    assert sample is not None
    assert sample.status == "published"
    assert sample.content_blocks
