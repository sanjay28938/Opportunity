"""Roadmap-derived 26-week curriculum specification.

The data in ``data/roadmap_curriculum.json`` was generated from the
``OpportunityAI_BCA_MCA_All_Domain_Set_Roadmaps.zip`` set of 70 PDFs. Each of
the 10 domains has one canonical 26-week track (182 days). Every entry variant
(BCA/MCA, 6/4/2/1 sets) shares the same ordered stages; only pacing differs.

This module is read-only. Seeding is handled by ``seed_roadmap_topics.py`` and
is additive: no existing week, day, task or hint is modified or deleted.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

SPEC_PATH = Path(__file__).resolve().parent / "data" / "roadmap_curriculum.json"


@lru_cache(maxsize=1)
def load_spec() -> dict[str, Any]:
    """Load and cache the roadmap curriculum specification."""
    return json.loads(SPEC_PATH.read_text(encoding="utf-8"))


def domain_keys() -> list[str]:
    """Return all domain keys present in the roadmap specification."""
    return sorted(load_spec()["domains"])


def domain_spec(domain_key: str) -> dict[str, Any]:
    """Return one domain's specification, or raise KeyError."""
    return load_spec()["domains"][domain_key]


def day_records(domain_key: str) -> list[dict[str, Any]]:
    """Return the 182 ordered day records for a domain."""
    return domain_spec(domain_key)["days"]


def record_for(domain_key: str, week: int, day: int) -> dict[str, Any]:
    """Return the roadmap record for a specific week and day."""
    records = day_records(domain_key)
    index = (week - 1) * 7 + (day - 1)
    if index < 0 or index >= len(records):
        raise ValueError(f"Invalid roadmap day {domain_key} week={week} day={day}")
    return records[index]


def concept_id(domain_key: str, week: int, day: int) -> str:
    """Stable, unique Concept primary key for a roadmap day."""
    return f"roadmap_{domain_key}_w{week}d{day}"


def content_blocks(record: dict[str, Any]) -> list[dict[str, Any]]:
    """Build frontend-compatible content blocks for a roadmap day."""
    sources = "; ".join(
        f"[{s['title']}]({s['url']})" for s in record.get("sources", [])
    )
    return [
        {
            "type": "theory_deep_dive",
            "title": f"Roadmap concept: {record['topic']}",
            "paragraphs": [
                f"Stage {record['stage']} — {record['stage_title']}: {record['topic']}.",
                f"Authoritative sources: {sources}.",
                f"Tools & technologies: {record['tools'] or 'See the stage tools listed in the source roadmap.'}",
            ],
            "key_principles": [
                f"Stage checkpoint: {record['checkpoint']}",
                f"Today's phase ({record['phase_no']} of {record['phases']}): {record['instruction']}",
            ],
        },
        {
            "type": "takeaway",
            "title": "Evidence to keep",
            "items": [
                f"{record['phase']}: {record['instruction']}",
                f"Explain how {record['topic']} fits into {record['stage_title']}.",
            ],
        },
        {
            "type": "common_mistakes",
            "title": "Review focus",
            "items": [
                "Do not rely on memory alone; keep the authoritative source open while working.",
                "Revisit the stage checkpoint before marking the day complete.",
            ],
        },
    ]
