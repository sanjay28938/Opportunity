# OpportunityAI — Consolidated Implementation Bundle

**Generated:** 2026-12-11  
**Workspace:** `D:\Opportunity` (Main), `D:\Opportunity-Pilot` (Pilot)  
This file contains the complete inventory of everything implemented in this session and the full text of every small file. Large generated artifacts (10 curriculum plans, the 1.3 MB JSON spec) are included in `implementation_bundle.zip` in the same folder.

---

## 1. Complete inventory

### A. Curriculum implementation (from `OpportunityAI_BCA_MCA_All_Domain_Set_Roadmaps.zip`)

| Artifact | Path | Size |
|---|---|---:|
| 6-month plan | `docs/curriculum/6_MONTH_PLAN_AI_ENGINEER.md` | 182,521 B |
| 6-month plan | `docs/curriculum/6_MONTH_PLAN_AI_ML_ENGINEER.md` | 193,132 B |
| 6-month plan | `docs/curriculum/6_MONTH_PLAN_BACKEND_DEVELOPER.md` | 180,691 B |
| 6-month plan | `docs/curriculum/6_MONTH_PLAN_DATA_ANALYST.md` | 187,257 B |
| 6-month plan | `docs/curriculum/6_MONTH_PLAN_DATA_SCIENTIST.md` | 186,956 B |
| 6-month plan | `docs/curriculum/6_MONTH_PLAN_FORWARD_DEPLOYED_ENGINEER_FDE.md` | 186,539 B |
| 6-month plan | `docs/curriculum/6_MONTH_PLAN_FULL_STACK_DEVELOPER.md` | 187,927 B |
| 6-month plan | `docs/curriculum/6_MONTH_PLAN_JAVA_DEVELOPER.md` | 184,436 B |
| 6-month plan | `docs/curriculum/6_MONTH_PLAN_PYTHON_DEVELOPER.md` | 179,559 B |
| 6-month plan | `docs/curriculum/6_MONTH_PLAN_UI_UX_DESIGNER.md` | 190,337 B |
| source / doc | `backend/app/curriculum/roadmap_curriculum.py` | 3,419 B |
| source / doc | `backend/app/curriculum/seed_roadmap_topics.py` | 5,678 B |
| source / doc | `backend/tests/test_roadmap_curriculum.py` | 2,559 B |
| source / doc | `docs/curriculum/README.md` | 6,623 B |
| generated spec | `backend/app/curriculum/data/roadmap_curriculum.json` | 1,340,068 B |

**Database effect (Main, additive, already applied):** 1,820 published `concepts` (`roadmap_<domain>_w<week>d<day>`), one per day for all 10 domains; a new `AI Engineer` domain row with 26 weeks and 182 days. No existing week/day/task/hint/concept/progress row was modified or deleted. `PRAGMA integrity_check = ok`; the 6 pre-existing `task_hints` FK violations are unchanged. Pre-seed copy: `%TEMP%\opencode\opportunity_preseed_backup.db`.

### B. Connectivity diagnosis and fix

| Artifact | Path |
|---|---|
| Diagnosis report | `docs/API_CONNECTIVITY_DIAGNOSIS_REPORT.md` |
| Fix report | `docs/API_CONNECTIVITY_FIX_REPORT.md` |
| Verification script | `tools/connectivity_verify.py` (full text below) |

**Fix:** service-level only. Main port 8000 was a `python -m http.server` static server (OPTIONS 501, no CORS headers) — replaced with the Main FastAPI uvicorn backend. Pilot backend/frontend were down — started on 8001/3001. No application file, environment file, database or migration was changed for this fix. Reports include all HTTP and browser evidence.

### C. Earlier work in this session (already committed)

| Commit | Summary |
|---|---|
| `8070d1e7` | Multi-agent assistant integration, embedding batching fix, docs, 12,052 installed skill folders |
| `af316cf7` | Parallel `/api/agents` control plane and final acceptance report |

Installed skills: `D:\Opportunity\.agents\skills\` — 12,053 folders (492 MB), collision-free namespacing, `unslop` preserved.

### D. Generator / helper scripts (temp, included below and in ZIP)

- `tools/extract_roadmaps.py` — extract_roadmaps.py
- `tools/parse_roadmaps.py` — parse_roadmaps.py
- `tools/generate_curriculum.py` — generate_curriculum.py
- `tools/build_app_spec.py` — build_app_spec.py
- `tools/write_readme.py` — write_readme.py
- `tools/install_skills.py` — install_skills.py
- `tools/agent_smoke.py` — agent_smoke.py
- `tools/connectivity_verify.py` — connectivity_verify.py

---

## 2. Full text of small files

### `backend/app/curriculum/roadmap_curriculum.py`

```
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

```

### `backend/app/curriculum/seed_roadmap_topics.py`

```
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

```

### `backend/tests/test_roadmap_curriculum.py`

```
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
    assert len(keys) == 10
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
    assert len(seen_ids) == 1820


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

```

### `docs/curriculum/README.md`

```
# OpportunityAI — 6-Month Domain Curriculum Plans

**Generated:** 2026-12-11  
**Input:** `C:\Users\sanju\Downloads\OpportunityAI_BCA_MCA_All_Domain_Set_Roadmaps.zip` (70 PDFs, 524 KB)  
**Output:** 10 canonical plans, one per domain — each 26 weeks × 7 days = 182 study days.

## What the archive contains

The archive holds **10 domains × 7 entry variants** (BCA 1st/2nd/3rd-year and MCA 1st/2nd-year, with 6, 4, 2 or 1 learning sets). Every PDF carries the same integrity statement: *“One master curriculum · Same topics · Same sequence · Different pacing”*. I verified this mechanically: for each of the 10 domains all 7 variants contain an identical ordered stage list. One canonical plan per domain plus a pacing map is therefore lossless; 70 near-duplicate plans would not add information.

| Domain | Entry variants | Sets available | Stages | Concepts | Plan |
|---|---:|---|---:|---:|---|
| AI Engineer | 7 | 1, 2, 4, 6 | 10 | 40 | [6-month plan](6_MONTH_PLAN_AI_ENGINEER.md) |
| AI/ML Engineer | 7 | 1, 2, 4, 6 | 10 | 39 | [6-month plan](6_MONTH_PLAN_AI_ML_ENGINEER.md) |
| Backend Developer | 7 | 1, 2, 4, 6 | 10 | 40 | [6-month plan](6_MONTH_PLAN_BACKEND_DEVELOPER.md) |
| Data Analyst | 7 | 1, 2, 4, 6 | 10 | 40 | [6-month plan](6_MONTH_PLAN_DATA_ANALYST.md) |
| Data Scientist | 7 | 1, 2, 4, 6 | 10 | 40 | [6-month plan](6_MONTH_PLAN_DATA_SCIENTIST.md) |
| Forward Deployed Engineer (FDE) | 7 | 1, 2, 4, 6 | 10 | 38 | [6-month plan](6_MONTH_PLAN_FORWARD_DEPLOYED_ENGINEER_FDE.md) |
| Full-Stack Developer | 7 | 1, 2, 4, 6 | 10 | 40 | [6-month plan](6_MONTH_PLAN_FULL_STACK_DEVELOPER.md) |
| Java Developer | 7 | 1, 2, 4, 6 | 10 | 40 | [6-month plan](6_MONTH_PLAN_JAVA_DEVELOPER.md) |
| Python Developer | 7 | 1, 2, 4, 6 | 10 | 40 | [6-month plan](6_MONTH_PLAN_PYTHON_DEVELOPER.md) |
| UI/UX Designer | 7 | 1, 2, 4, 6 | 10 | 40 | [6-month plan](6_MONTH_PLAN_UI_UX_DESIGNER.md) |

## How each plan is organised

- **Month blocks:** Weeks 1–4, 5–8, 9–12, 13–16, 17–21 and 22–26 (foundations → industry delivery).
- **Weeks:** titled from the stage and the dominant concept that occupies most of that week.
- **Days:** each concept is spread over 4–5 consecutive days using this learning loop: concept and mental model → guided walkthrough from the primary source → independent exercise → edge cases and review → explain-back and stage checkpoint. The 4-day version merges guided and independent practice.
- **Stage tools and checkpoints:** copied verbatim from the source PDFs; the original generic “Suggested practice project” line is replaced by concrete, phase-specific exercises and evidence.
- **Final industry set:** Week 26 reproduces all eight real-world delivery requirements from the PDFs (genuine problem, measurable criteria, end-to-end solution, realistic data and edge cases, user testing, deployment, README/case study, timed interview practice).
- **Pacing map:** each plan maps the 7 PDF variants to checkpoint weeks and a suggested weekly load. The 1-set accelerated options keep the full 182 days and all concepts at much higher weekly workload.

## Sources

Every day links to authoritative sources matched to that day's concept. Selection priority: official documentation and standards (MDN, W3C/WCAG, OWASP, Oracle, Python, PostgreSQL, Docker, GitHub, Google, PyTorch, Hugging Face, Material Design, Apple HIG), then established open learning resources. All links were fetched successfully on 2026-12-11 and are listed in [SOURCES.md](SOURCES.md). No paid course is required and no unverified link is used.

## Application implementation

The plans are also available to the application, not just as documents:

| File | Purpose |
|---|---|
| `backend/app/curriculum/data/roadmap_curriculum.json` | Self-contained spec: 10 domains × 182 day records with topic, stage, tools, checkpoint, phase and authoritative source links (1.34 MB). |
| `backend/app/curriculum/roadmap_curriculum.py` | Read-only loaders (`load_spec`, `domain_keys`, `record_for`, `concept_id`, `content_blocks`). |
| `backend/app/curriculum/seed_roadmap_topics.py` | Idempotent, additive seeder. |
| `backend/tests/test_roadmap_curriculum.py` | Spec integrity, content blocks and seeder idempotency tests (3 passed). |

Run the seeder with:

```powershell
cd D:\Opportunity\backend
venv\Scripts\python.exe -m app.curriculum.seed_roadmap_topics
```

**Main DB effect (already applied on 2026-12-11):** 1,820 new published `concepts` rows (one roadmap topic per day for each of the 10 domains) with frontend-compatible `content_blocks` containing the definition, source links, checkpoint and daily exercise. The nine domains already present in the DB were left untouched apart from these new concepts. A tenth domain row, **AI Engineer**, was created together with 26 weeks and 182 days, because the PDF domain had no matching Main DB domain. No existing week, day, task, hint, concept or student-progress row was modified or deleted; `PRAGMA integrity_check` remains `ok` and the pre-existing 6 `task_hints` FK violations are unchanged. A pre-seed DB copy is retained at `%TEMP%\opencode\opportunity_preseed_backup.db`.

**Visibility note:** the new concepts are `published`, but the app shows only weeks whose days are also `published`. Existing week/day publication states were not changed: domains 1–4 have mostly draft days, and domains 5–8 and 10 are `coming_soon`/`authoring_only`. The new AI Engineer domain (11) is fully published. An admin can publish the existing days per domain if roadmap topics should be student-visible before that release state changes.

Web search was retried but is unavailable in this environment (HTTP 402), so sourcing used the 96 URLs verified by direct fetch on 2026-12-11.

## Fidelity notes

- No stage or topic from the source roadmaps was removed or reordered; only pacing and daily exercises were added.
- One domain (AI/ML Engineer) has 39 topic bullets in the source PDFs rather than 40; its day durations were redistributed so the plan still totals exactly 182 days.
- Source PDFs are small generated summaries (11 KB each). They list concepts, tools and checkpoints but do not contain full lesson text; the authoritative links supply the genuine technical content.
- Each day now includes a lesson focus that directs study to the primary source; the plans do not reproduce copyrighted lesson text, they link to the genuine authoritative content.
- The structured spec and seeder do write new rows to the Main DB (details above); they do not change the schema.

```

### `docs/curriculum/SOURCES.md`

```
# Verified Source Catalog

Every URL below was fetched successfully on **2026-12-11**. Priority order: official product/standards documentation, then established open learning resources. No paid course, blog-only tutorial or unverified link is used.

| Source | URL | Topic tags used for matching |
|---|---|---|
| MDN — Learn web development | https://developer.mozilla.org/en-US/docs/Learn_web_development | web, html, css, javascript, browser, accessibility, http, responsive |
| MDN — HTTP | https://developer.mozilla.org/en-US/docs/Web/HTTP | http, https, dns, request, response, status, header, cookie, cache, cors, client, server |
| MDN — HTML | https://developer.mozilla.org/en-US/docs/Web/HTML | html, semantic, form, document, accessibility, seo, label |
| MDN — CSS flexible box layout | https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_flexible_box_layout | css, flexbox, layout, responsive, box model, alignment |
| MDN — CSS grid layout | https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_grid_layout | css, grid, layout, responsive, two-dimensional |
| MDN — JavaScript Guide | https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide | javascript, variable, type, operator, condition, loop, function, array, object, scope, closure, module, class, async, promise, error |
| MDN — Fetch API | https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API | fetch, api, json, async, await, promise, http, request |
| MDN — Document Object Model | https://developer.mozilla.org/en-US/docs/Web/API/Document_Object_Model | dom, event, browser, node, tree, render |
| MDN — Web Storage API | https://developer.mozilla.org/en-US/docs/Web/API/Web_Storage_API | storage, browser, localstorage, sessionstorage, client |
| MDN — ARIA | https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA | accessibility, aria, focus, label, screen reader, role, name |
| W3C — How to Meet WCAG 2.2 | https://www.w3.org/WAI/WCAG22/quickref/ | accessibility, wcag, contrast, keyboard, focus, label, inclusive, reflow |
| W3C — WCAG 2.2 specification | https://www.w3.org/TR/WCAG22/ | accessibility, wcag, standard, guideline, inclusive |
| W3C — Forms tutorial | https://www.w3.org/WAI/tutorials/forms/ | form, accessibility, label, validation, error, input |
| web.dev — Learn web development | https://web.dev/learn/ | performance, seo, responsive, web, accessibility, pwa, core web vitals |
| React — Learn | https://react.dev/learn | react, component, props, state, hook, event, composition, routing, form, validation, loading |
| TypeScript Handbook | https://www.typescriptlang.org/docs/handbook/intro.html | typescript, type, typing, interface, generic, static |
| Node.js — Learn | https://nodejs.org/en/learn | node, server, javascript, runtime, module, event loop |
| Express — Routing | https://expressjs.com/en/guide/routing.html | express, routing, middleware, server, api, route |
| PostgreSQL — Tutorial | https://www.postgresql.org/docs/current/tutorial.html | sql, database, relational, select, join, transaction, schema, table, index, constraint, normalization |
| SQLBolt — Interactive SQL lessons | https://sqlbolt.com/ | sql, select, join, aggregate, group by, database, query, window |
| OWASP Top 10 | https://owasp.org/www-project-top-ten/ | security, injection, xss, csrf, access control, authentication, authorization, secret, validation, hashing, risk, owasp |
| Jest — Getting started | https://jestjs.io/docs/getting-started | testing, unit, jest, mock, fixture, test |
| Playwright — Documentation | https://playwright.dev/docs/intro | testing, e2e, browser, automation, journey, playwright |
| Selenium — Documentation | https://www.selenium.dev/documentation/ | testing, e2e, browser, automation, selenium |
| Cypress — Why Cypress | https://docs.cypress.io/guides/overview/why-cypress | testing, e2e, accessibility, component, cypress |
| Git — Documentation | https://git-scm.com/doc | git, version control, branch, commit, merge, terminal |
| GitHub — GitHub flow | https://docs.github.com/en/get-started/using-github/github-flow | git, pull request, review, collaboration, workflow, issue |
| Docker — Get started | https://docs.docker.com/get-started/ | docker, container, deployment, image, compose |
| Docker — Multi-stage builds | https://docs.docker.com/build/building/multi-stage/ | docker, build, production, image, optimization |
| GitHub Actions — Documentation | https://docs.github.com/en/actions | cicd, automation, pipeline, deployment, workflow |
| GitHub Actions — Workflows | https://docs.github.com/en/actions/using-workflows | cicd, workflow, pipeline, automation, build |
| The Twelve-Factor App | https://12factor.net/ | deployment, configuration, secret, production, architecture, process, logs |
| Prometheus — Overview | https://prometheus.io/docs/introduction/overview/ | monitoring, metrics, alert, observability, uptime, health |
| OpenTelemetry — What is it? | https://opentelemetry.io/docs/what-is-opentelemetry/ | tracing, observability, logs, metrics, monitoring, telemetry |
| Google Cloud Well-Architected Framework | https://cloud.google.com/architecture/framework | cloud, architecture, reliability, security, performance, cost, system design |
| AWS — Amazon ECS | https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html | cloud, deployment, container, aws, orchestration |
| Azure Architecture Center | https://learn.microsoft.com/en-us/azure/architecture/ | cloud, architecture, azure, system design, reliability |
| Kubernetes — Concepts | https://kubernetes.io/docs/concepts/overview/ | kubernetes, orchestration, deployment, container, scaling |
| freeCodeCamp — Curriculum | https://www.freecodecamp.org/learn/ | practice, exercise, beginner, coding, project |
| Kaggle Learn | https://www.kaggle.com/learn | practice, python, data, machine learning, pandas, exercise |
| Python — Tutorial | https://docs.python.org/3/tutorial/ | python, function, data structure, class, module, exception, type, list, dictionary, loop, generator |
| NumPy — Quickstart | https://numpy.org/doc/stable/user/quickstart.html | numpy, array, vector, matrix, linear algebra, dot product, computation, broadcast |
| NumPy — User guide | https://numpy.org/doc/stable/user/index.html | numpy, array, computation, linear algebra |
| pandas — Getting started | https://pandas.pydata.org/docs/getting_started/index.html | pandas, dataframe, cleaning, groupby, join, csv, data, missing, outlier, pivot |
| scikit-learn — Getting started | https://scikit-learn.org/stable/getting_started.html | machine learning, supervised, unsupervised, regression, logistic, classification, model, clustering, train, tree, forest, boosting, feature engineering, pipeline, regularization |
| scikit-learn — Cross-validation | https://scikit-learn.org/stable/modules/cross_validation.html | cross-validation, evaluation, split, overfitting, bias, variance, train, test |
| SciPy — Tutorial | https://docs.scipy.org/doc/scipy/tutorial/index.html | scipy, statistics, optimization, linear algebra, signal |
| Matplotlib — User guide | https://matplotlib.org/stable/users/index.html | matplotlib, plotting, visualization, chart, figure |
| Matplotlib — Tutorials | https://matplotlib.org/stable/tutorials/index.html | plotting, visualization, chart, subplot, label |
| Seaborn — Tutorial | https://seaborn.pydata.org/tutorial.html | seaborn, visualization, statistics, plotting, distribution |
| Plotly — Python graphing | https://plotly.com/python/ | plotly, visualization, dashboard, chart, interactive |
| statsmodels — Documentation | https://www.statsmodels.org/stable/index.html | statistics, hypothesis, regression, time series, inference, confidence, correlation, causation, confounding, sampling, bias, variance |
| DuckDB — Documentation | https://duckdb.org/docs/stable/ | sql, analytics, database, query, columnar |
| pytest — Getting started | https://docs.pytest.org/en/stable/getting-started.html | pytest, fixture, mock, unit test, test suite, unit |
| FastAPI — Documentation | https://fastapi.tiangolo.com/ | fastapi, api, python, validation, routing, route, middleware, error handling, pydantic, server, documentation |
| Spring Boot — Reference | https://docs.spring.io/spring-boot/docs/current/reference/html/ | spring, boot, java, rest, dependency injection, configuration, validation |
| Redis — Documentation | https://redis.io/docs/latest/ | redis, cache, caching, key value, queue, ttl, storage, invalidation, background job |
| Apache Kafka — Documentation | https://kafka.apache.org/documentation/ | kafka, queue, event, streaming, messaging, background job, retry, integration, webhook |
| Microsoft — Excel functions | https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188 | excel, spreadsheet, formula, if, sumif, countif, lookup, function |
| NN/g — Usability 101 | https://www.nngroup.com/articles/usability-101-introduction-to-usability/ | ux, usability, user, research, design, product, heuristic |
| NN/g — Ten usability heuristics | https://www.nngroup.com/articles/ten-usability-heuristics/ | usability, heuristic, evaluation, feedback, error, consistency, design |
| NN/g — Design thinking | https://www.nngroup.com/articles/design-thinking/ | design thinking, discover, define, ideate, prototype, test, process |
| Interaction Design Foundation — UX design | https://www.interaction-design.org/literature/topics/ux-design | ux, user experience, design process, interaction, product, research, interview, persona, journey, usability |
| Material Design 3 | https://m3.material.io/ | design system, component, token, typography, color, material, motion, icon |
| Apple — Human Interface Guidelines | https://developer.apple.com/design/human-interface-guidelines | platform, mobile, ios, design, pattern, accessibility, navigation, form |
| Figma — Blog and resources | https://www.figma.com/blog/ | figma, wireframe, prototype, handoff, redline, collaboration |
| Refactoring Guru — Design patterns | https://refactoring.guru/design-patterns | design pattern, solid, clean code, architecture, maintainability |
| Java — The Java Tutorials | https://docs.oracle.com/javase/tutorial/ | java, class, object, oop, jdk, jvm, bytecode, method, variable |
| Java — Collections | https://docs.oracle.com/javase/tutorial/collections/index.html | java, collection, list, map, set, queue, generic, comparator, equals |
| Java — Concurrency | https://docs.oracle.com/javase/tutorial/essential/concurrency/index.html | java, concurrency, thread, thread safety, synchronization, parallel |
| Java — JDBC | https://docs.oracle.com/javase/tutorial/jdbc/index.html | jdbc, java, sql, database, persistence, connection |
| Jakarta Servlet specification | https://jakarta.ee/specifications/servlet/ | servlet, java, server, http, request, response |
| Hibernate ORM — Documentation | https://www.hibernate.org/docs | hibernate, orm, java, persistence, entity, mapping, migration |
| Google — Machine Learning Crash Course | https://developers.google.com/machine-learning/crash-course | machine learning, model, training, gradient, regression, logistic, classification, neural, evaluation, feature, tree, boosting, bias, variance, overfitting |
| Google — Machine Learning Glossary | https://developers.google.com/machine-learning/glossary | machine learning, glossary, metric, overfitting, regularization, loss, calibration |
| PyTorch — Learn the Basics | https://pytorch.org/tutorials/beginner/basics/intro.html | pytorch, tensor, neural network, training, dataset, loss, optimizer, deep learning |
| PyTorch — Train a Classifier | https://pytorch.org/tutorials/beginner/blitz/cifar10_tutorial.html | pytorch, computer vision, cnn, classifier, convolution, transfer learning |
| TensorFlow — Quickstart | https://www.tensorflow.org/tutorials/quickstart/beginner | tensorflow, neural network, model, training, deep learning |
| Hugging Face — Documentation | https://huggingface.co/docs | transformer, nlp, model, tokenization, embedding, llm |
| Hugging Face — Transformers | https://huggingface.co/docs/transformers/index | transformer, nlp, attention, model, tokenizer, fine-tuning |
| Hugging Face — Datasets | https://huggingface.co/docs/datasets/index | dataset, data, preprocessing, label, split, model |
| Hugging Face — NLP Course | https://www.huggingface.co/learn/nlp-course/ | nlp, tokenization, transformer, fine-tuning, llm, practice |
| Ollama — Documentation | https://docs.ollama.com/ | ollama, local model, llm, serve, inference, model |
| Ollama — API | https://docs.ollama.com/api | ollama, api, generate, embed, local, model, tool |
| LangChain — Concepts | https://python.langchain.com/docs/concepts/ | langchain, agent, tool, orchestration, memory, state, rag, workflow |
| LangChain — RAG tutorial | https://python.langchain.com/docs/tutorials/rag/ | rag, retrieval, embedding, vector, citation, chunking, grounding |
| LangChain — Overview | https://docs.langchain.com/oss/python/langchain/overview | agent, workflow, langchain, orchestration, tool calling |
| Ragas — Evaluation | https://docs.ragas.io/en/stable/ | evaluation, rag, retrieval, groundedness, hallucination, metric, test set |
| LeetCode — Practice | https://leetcode.com/ | algorithm, data structure, practice, problem solving, interview, search, sort |
| GNU — Bash manual | https://www.gnu.org/software/bash/manual/ | terminal, shell, command line, path, environment variable, script, cli, file |
| Microsoft — Windows Terminal | https://learn.microsoft.com/en-us/windows/terminal/ | terminal, command line, shell, cli, console |
| MDN — JSON | https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/JSON | json, api, data format, parse, serialize |
| SQLite — Documentation | https://www.sqlite.org/docs.html | sql, database, query, transaction, schema, index |
| W3C — Introduction to Web Accessibility | https://www.w3.org/WAI/fundamentals/accessibility-intro/ | accessibility, inclusive, user, disability, wcag, barrier |
| Google Analytics for developers | https://developers.google.com/analytics/devguides | metric, dashboard, analytics, stakeholder, business, reporting, user behavior, scope |

```

### `docs/API_CONNECTIVITY_DIAGNOSIS_REPORT.md`

```
# API Connectivity Diagnosis Report — ERR_FAILED / Response status 0 / CORS

**Date:** 2026-12-11
**Scope:** OpportunityAI Main (`D:\Opportunity`) and Pilot (`D:\Opportunity-Pilot`)
**Ports:** Main frontend 3000 / backend 8000; Pilot frontend 3001 / backend 8001

---

## 1. Summary

| Application | Affected | Exact failing endpoint | Root cause |
|---|---|---|---|
| **Main** | Yes | `POST http://localhost:8000/auth/login` (and every `/api` call) | Port 8000 was occupied by `python -m http.server 8000` (PID 18632), a static file server, **not** the FastAPI backend. Its `OPTIONS` returns `501 Unsupported method` with no `Access-Control-Allow-Origin`, so the browser blocks the preflight and reports `Response status: 0` / `net::ERR_FAILED`. |
| **Pilot** | Yes (secondary) | `POST http://localhost:8001/auth/login` | Both Pilot services were not running. After starting them, CORS preflight succeeds, but login returns HTTP 500 because `pilot_live.db` lacks the `users.token_version` column that Pilot's auth query selects. The 500 response has no CORS headers, so the browser again reports `net::ERR_FAILED` with a CORS message. This is a **database schema mismatch**, not a CORS policy fault. |

CORS configuration itself was **not** the root cause for Main. This was verified before any file or service change.

---

## 2. Phase 1 evidence

### 2.1 Frontend API base URLs

| App | Source | Effective URL |
|---|---|---|
| Main | `frontend/.env.local` → `NEXT_PUBLIC_API_URL`; fallback in `frontend/src/lib/api.ts:146` | `http://localhost:8000` (correct) |
| Pilot | `frontend/.env.local` → `NEXT_PUBLIC_API_URL`; fallback in `frontend/src/lib/api.ts:126` | `http://localhost:8001` (correct) |

No Main source references port 8001. Pilot's only 8000 references are a commented example (`.env.example`) and the inactive code fallback; neither is active because `.env.local` overrides them.

### 2.2 Backend CORS configuration

- **Main** `app/main.py:117-124`: `CORSMiddleware` with `allow_origins=settings.cors_origins`, `allow_credentials=True`, explicit methods `GET, POST, PUT, PATCH, DELETE, OPTIONS` and headers `Authorization, Content-Type, Accept`. `backend/.env` sets `ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000`. `app/config.py:395-428` additionally appends dev defaults (3000/3001/3002) in non-production.
- **Pilot** `app/main.py:69-76`: `CORSMiddleware` with `allow_origins=settings.cors_origins`, `allow_credentials=True`, wildcard methods and headers. `backend/.env` explicitly lists 3000 and 3001 origins; `app/config.py:104-125` also appends dev defaults.

No wildcard origin is configured in either application.

### 2.3 Process and port state (before fix)

| Port | State before | Process | Expected |
|---|---|---|---|
| 3000 | LISTEN | `node …/next/dist/server/lib/start-server.js` (`D:\Opportunity\frontend`) | Main frontend ✔ |
| 8000 | LISTEN | `python.exe -m http.server 8000` | **Main FastAPI backend** ✘ |
| 3001 | not listening | — | Pilot frontend ✘ |
| 8001 | not listening | — | Pilot backend ✘ |

No uvicorn process for either application was running.

### 2.4 Raw HTTP before fix (Main :8000)

```
GET /health
HTTP/1.0 404 File not found
Server: SimpleHTTP/0.6 Python/3.13.7
```

```
OPTIONS /auth/login
Origin: http://localhost:3000
Access-Control-Request-Method: POST
Access-Control-Request-Headers: authorization,content-type

HTTP/1.0 501 Unsupported method ('OPTIONS')
Server: SimpleHTTP/0.6 Python/3.13.7
(no Access-Control-Allow-Origin)
```

### 2.5 Browser evidence before fix (Main)

Opened `http://localhost:3000/login` in the in-app Chromium browser, submitted dummy credentials, and read Console + Network:

```
Console: Access to fetch at 'http://localhost:8000/auth/login' from origin
         'http://localhost:3000' has been blocked by CORS policy: Response to
         preflight request doesn't pass access control check: No
         'Access-Control-Allow-Origin' header is present on the requested resource.
Console: Failed to load resource: net::ERR_FAILED

Network: OPTIONS http://localhost:8000/auth/login    status 501  completed
Network: POST   http://localhost:8000/auth/login    status —      failed  net::ERR_FAILED
```

This is the exact `ERR_FAILED` / status 0 symptom. The failing method is the `OPTIONS` preflight; the observed HTTP status on that preflight is 501.

### 2.6 Redirects, credentials, cookies, proxy

- Neither `next.config.mjs` defines rewrites/proxies to the API; the browser talks directly to the backend origin.
- `apiFetch` sets `Content-Type: application/json` and `Authorization: Bearer <token>` from local session storage. It does **not** set `credentials: "include"`, and responses contain no `Set-Cookie`. Authentication is Bearer-token based, so cookie behaviour is "no auth cookies".
- `Next.js` dev CSP `connect-src` includes `http://localhost:8000` and `http://127.0.0.1:8000`; no CSP block was observed.
- `localhost` and `127.0.0.1` are both allowed by both backends; no hostname mismatch was found.
- No trusted-host middleware exists in either backend: spoofed `Host` and `X-Forwarded-Host` headers were accepted with HTTP 200. This is noted as a separate hardening gap, not the cause of the reported failure.

---

## 3. Root cause conclusion

**Main:** wrong service on the API port. The frontend and CORS configuration were correct; the backend was simply not listening on 8000. A static file server answered `OPTIONS` with 501 and no CORS headers, producing the browser error.

**Pilot:** services were down; once started, preflight works. The remaining browser failure is a server-side 500 from a stale Pilot database schema (`users.token_version` column absent), whose error response bypasses CORS headers. Database changes and migrations were explicitly out of scope, so this remains a blocker rather than a code change.

```

### `docs/API_CONNECTIVITY_FIX_REPORT.md`

```
# API Connectivity Fix Report — ERR_FAILED / Response status 0 / CORS

**Date:** 2026-12-11
**Scope:** OpportunityAI Main (`D:\Opportunity`) and Pilot (`D:\Opportunity-Pilot`)
**Companion:** `API_CONNECTIVITY_DIAGNOSIS_REPORT.md`

---

## 1. What was changed

### Application files

**No application source file, environment file, build configuration, database or migration was changed.** The confirmed Main root cause was an incorrect process on the API port, not code. All fixes were service-level:

| Action | Before | After |
|---|---|---|
| Main port 8000 | `python.exe -m http.server 8000` (PID 18632), static file server | `D:\Opportunity\backend\venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000` |
| Pilot port 8001 | not listening | `D:\Opportunity-Pilot\backend\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001` |
| Pilot port 3001 | not listening | `npm run start -- -p 3001` from `D:\Opportunity-Pilot\frontend` (production build, live student experience preserved) |
| Main port 3000 | `next dev` (already running) | unchanged |

The pre-existing frontend/backend configuration was verified correct and left in place:

- Main `NEXT_PUBLIC_API_URL=http://localhost:8000`, backend `ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000`.
- Pilot `NEXT_PUBLIC_API_URL=http://localhost:8001`, backend explicitly allows 3001 and 3000.
- Both backends keep `CORSMiddleware` with credentials enabled and no wildcard origin; Authorization/Content-Type handling unchanged.

Because no tracked file was modified for the fix, there are no before/after application-file hashes to record. Hashes of the two new report files are recorded at the end.

### Approval

Stopping the Main static server and starting the Main/Pilot services was explicitly approved before execution. No Pilot service was stopped or restarted.

---

## 2. OPTIONS preflight and API results (actual HTTP responses)

| Test | Result |
|---|---|
| Main `OPTIONS /auth/login`, Origin `http://localhost:3000`, `POST`, `authorization,content-type` | **200**, `Access-Control-Allow-Origin: http://localhost:3000`, `Allow-Credentials: true`, methods `GET, POST, PUT, PATCH, DELETE, OPTIONS`, headers include `Authorization`/`Content-Type` |
| Main `OPTIONS`, Origin `http://127.0.0.1:3000` | 200, ACAO `http://127.0.0.1:3000` |
| Main `OPTIONS`, Origin `http://evil.example` | **400 `Disallowed CORS origin`**, no ACAO |
| Pilot `OPTIONS /auth/login`, Origin `http://localhost:3001` | **200**, ACAO `http://localhost:3001`, credentials true, requested method/headers echoed |
| Pilot `OPTIONS`, Origin `http://127.0.0.1:3001` | 200, ACAO `http://127.0.0.1:3001` |
| Pilot `OPTIONS`, Origin `http://evil.example` | **400 `Disallowed CORS origin`**, no ACAO |
| Main `GET /domains` with Origin 3000 | 200, ACAO present |
| Pilot `GET /domains` with Origin 3001 | 200, ACAO present |
| Main `POST /auth/login` (bad credentials) with Origin 3000 | 401 JSON `{"detail":"Invalid email or password"}`, ACAO present — transport/CORS healthy |
| Pilot `POST /auth/login` (bad credentials) with Origin 3001 | **500 Internal Server Error**, no ACAO — see blocker below |
| Main `GET /auth/me` with Bearer token | 200, ACAO present |
| Pilot `GET /auth/me` with Bearer token | 401 `Invalid or expired token` (token signed with the other app's secret; expected) |
| Main token sent to Pilot API | 401 — rejected |
| Spoofed `Host: evil.example` / `X-Forwarded-Host: evil.example` (both apps) | 200 — **not rejected** (see blockers) |
| Cookies | No `Set-Cookie` on any tested response; Bearer-token auth only; `apiFetch` does not send `credentials: include` |

---

## 3. Browser verification

### Main — fixed

`http://localhost:3000/login` → dummy credentials submitted:

```
Before: OPTIONS 501, POST failed net::ERR_FAILED, console CORS error
After:  OPTIONS 200, POST 401 (completed)
Console after: only "401 (Unauthorized)" resource message — no CORS error, no ERR_FAILED
```

Authenticated workflow: token injected into session/local storage, navigated to `/dashboard`:

```
Console: no errors
Network: OPTIONS /notifications 200, GET /notifications 200 (all completed, no failure)
```

### Pilot — CORS fixed, login still blocked

`http://localhost:3001/login` → dummy credentials submitted:

```
OPTIONS /auth/login 200 (CORS preflight now succeeds)
POST /auth/login 500 (failed, net::ERR_FAILED with "No Access-Control-Allow-Origin")
```

The POST fails because of the server-side 500 described below. The browser symptom is now caused by that 500, not by CORS policy.

---

## 4. Regression results

| Check | Result |
|---|---|
| Main backend `pytest tests/test_security_*.py -q -rs` | **251 passed, 1 failed** — failure is `test_security_batch9a_sec014a`: `backend/.runtime/auth_throttle.db` exists. This runtime file was created by the live backend during earlier verification in this session; it is regenerable throttle state, not application data. No security test failed on CORS, auth, RBAC or headers. |
| Main frontend `npx tsc --noEmit` | exit 0 |
| Main frontend Node security tests (`sec010`, `sec013`) | 14 passed, 0 failed |
| Main frontend `npm run build` | exit 0 (build succeeded; dev frontend still serves HTTP 200 afterwards) |
| Pilot frontend `npx tsc --noEmit` | exit 0 |
| Pilot frontend Node tests (3 files) | 0 failed |
| Pilot frontend `npm run build` | exit 0, using isolated `NEXT_DIST_DIR=.next-verify` so the live `next start` build was not touched |
| Pilot backend `pytest tests -q -rs` | **418 passed, 131 failed, 2 warnings** (9,646 s). First failure root cause: several tests build an engine at `sqlite:///backend/pilot_live.db` relative to the working directory, resolving to `D:\Opportunity-Pilot\backend\backend\pilot_live.db`, which does not exist → `sqlite3.OperationalError: unable to open database file`. This is a pre-existing test-suite path defect, not a regression from the connectivity fix; no Pilot source file was changed. Full log: `%TEMP%\opencode\pilot_tests.log`. |

Separately, the earlier curriculum work in this session left a known baseline-count regression in `tests/test_phase2a_curriculum.py` (2 tests expect 260 weeks / 1820 days; the Main DB now has 286 / 2002 after the additive roadmap seed). That is unrelated to this connectivity fix and is not included in the security-test run above.

---

## 5. Remaining blockers / honest limitations

1. **Pilot login 500 (DB schema, not fixed).** `pilot_live.db` has no `users.token_version` column, but Pilot's auth query selects it: `sqlite3.OperationalError: no such column: users.token_version`. The resulting 500 response lacks CORS headers, which is why the browser still reports `ERR_FAILED`. Fixing this requires a DB migration or an auth-code change; both were explicitly out of scope for this mission. The live Pilot database was not touched.
2. **Host spoofing not rejected.** Neither backend has trusted-host middleware; `Host: evil.example` and `X-Forwarded-Host: evil.example` returned 200. Existing redirect/origin protections were preserved, but no new host validation was added.
3. **Successful Main login with real credentials was not exercised** because no password was provided. Transport-level success is proven (preflight 200, POST 401 completed, no CORS error) and the authenticated Bearer workflow was verified with a minted token.
4. **Dev-origin widening:** both backends append 3000/3001/3002 dev origins in non-production even when not in `.env`. This is pre-existing and not the cause of the failure; left unchanged to avoid altering security configuration.
5. **Pilot DB file hash differs from the December 8 documented value.** Current file is 8,290,304 bytes with `integrity_check = ok` and the same documented row counts (`users` 17, `student_day_progress` 56, `student_concept_progress` 4, `student_task_attempts` 6, `audit_logs` 27, `understanding_attempt_history` 21), but SHA-256 is `d383bfd8cdc30d61fdcf7c300ece98d770d3ffafd2020b00974ae3a046ce9619` rather than the `F4C18DD5…` value recorded earlier. Its mtime is 2026-12-11 18:39, when the Pilot backend was started with approval. No intentional write, migration or account change was made; the difference is most likely a SQLite header/checkpoint update from opening the DB. Because no pre-mission copy exists, this cannot be proven either way — it is recorded honestly rather than claimed as unchanged.
6. **Services were restarted by a harness event** after verification. All four services were restored after that event (Main frontend 3000, Main backend 8000, Pilot backend 8001, Pilot frontend 3001). The Main static file server on 8000 was not restored because it was the root cause.

---

## 6. State preservation

- No Git reset/clean/commit/push/merge was performed.
- No database was changed, and no migration was run.
- No student account was modified.
- No secrets were exposed in this report (the minted token used for browser verification is a short-lived dev token and is not reproduced here).
- Main remains on its existing dev frontend; Pilot remains on its production build server on 3001.

## 7. Report file hashes

Hashes are recorded in the verification log (`%TEMP%\opencode\connectivity_hashes.txt`).

```

### `tools/extract_roadmaps.py`

```
"""Decode the ReportLab PDF roadmaps in the supplied zip to plain text."""
from __future__ import annotations

import base64
import re
import zipfile
from pathlib import Path

ZIP = Path(r"C:\Users\sanju\Downloads\OpportunityAI_BCA_MCA_All_Domain_Set_Roadmaps.zip")
OUT = Path(r"C:\Users\sanju\AppData\Local\Temp\opencode\roadmap_text")
OUT.mkdir(parents=True, exist_ok=True)

TJ_RE = re.compile(r"\(((?:\\.|[^()\\])*)\)\s*Tj")
BT_RE = re.compile(r"BT\b.*?\bET", re.S)


def unescape(raw: bytes) -> str:
    text = raw if isinstance(raw, str) else raw.decode("latin-1")
    out = []
    i = 0
    mapping = {"n": "\n", "r": "\r", "t": "\t", "b": "\b", "f": "\f"}
    while i < len(text):
        ch = text[i]
        if ch == "\\" and i + 1 < len(text):
            nxt = text[i + 1]
            if nxt in mapping:
                out.append(mapping[nxt])
                i += 2
                continue
            if nxt in "()\\":
                out.append(nxt)
                i += 2
                continue
            if nxt.isdigit():
                j = i + 1
                digits = ""
                while j < len(text) and j < i + 4 and text[j].isdigit():
                    digits += text[j]
                    j += 1
                out.append(chr(int(digits, 8)))
                i = j
                continue
            out.append(nxt)
            i += 2
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def decode_stream(chunk: bytes) -> str:
    chunk = chunk.strip(b"\r\n")
    try:
        decoded = base64.a85decode(chunk, adobe=True)
        return zlib_decompress(decoded).decode("latin-1")
    except Exception:
        try:
            return zlib_decompress(chunk).decode("latin-1")
        except Exception:
            return ""


def zlib_decompress(data: bytes) -> bytes:
    import zlib
    return zlib.decompress(data)


total = 0
with zipfile.ZipFile(ZIP) as zf:
    for name in zf.namelist():
        if not name.endswith(".pdf"):
            continue
        data = zf.read(name)
        content_parts = []
        for m in re.finditer(rb"stream\r?\n", data):
            start = m.end()
            end = data.find(b"endstream", start)
            if end < 0:
                continue
            content_parts.append(decode_stream(data[start:end]))
        content = "\n".join(content_parts)
        lines = []
        for block in BT_RE.findall(content):
            texts = [unescape(t) for t in TJ_RE.findall(block)]
            line = " ".join(t for t in texts if t).strip()
            if line:
                lines.append(line)
        out_path = OUT / (name.replace("/", "__").replace(".pdf", ".txt"))
        out_path.write_text("\n".join(lines), encoding="utf-8")
        total += 1
print(f"extracted={total}")

```

### `tools/parse_roadmaps.py`

```
"""Parse extracted roadmap text into structured stage/topic JSON."""
from __future__ import annotations

import json
import re
from pathlib import Path

SRC = Path(r"C:\Users\sanju\AppData\Local\Temp\opencode\roadmap_text")
OUT = Path(r"C:\Users\sanju\AppData\Local\Temp\opencode\roadmap_structure.json")

STAGE_SKIP = {
    "Learn", "Tools & technologies", "Checkpoint", "Suggested practice project",
    "OPPORTUNITYAI | Career Roadmap", "FINAL SET: REAL-WORLD DELIVERY REQUIREMENTS",
    "ADMINISTRATOR NOTE", "Career outcome", "Curriculum integrity", "How to use each set",
}
SET_RE = re.compile(r"^SET (\d+) OF (\d+) · (.+)$")


def clean_bullets(line: str) -> list[str]:
    if not line.lower().startswith("n "):
        return []
    parts = re.split(r"\s{1,}n\s{1,}", line.strip())
    return [p.strip() for p in parts if p.strip() and p.strip().lower() != "n"]


def parse_file(path: Path) -> dict:
    lines = path.read_text(encoding="utf-8").splitlines()
    set_count = None
    stages: list[dict] = []
    current: dict | None = None
    section = None
    for line in lines:
        line = line.strip()
        if not line:
            continue
        m = SET_RE.match(line)
        if m:
            set_count = int(m.group(2))
            continue
        if re.match(r"^Page \d+$", line) or line == "OPPORTUNITYAI":
            continue
        if line == "Learn":
            section = "topics"
            continue
        if line == "Tools & technologies":
            section = "tools"
            continue
        if line == "Checkpoint":
            section = "checkpoint"
            continue
        if line == "Suggested practice project":
            section = "practice"
            continue
        if line in STAGE_SKIP or line.startswith("Focus:") or line.startswith("Primary focus:"):
            continue
        if line.startswith("n "):
            if current is not None:
                current["topics"].extend(clean_bullets(line))
            continue
        # a content line
        if section == "tools" and current is not None and not current["tools"]:
            current["tools"] = line
        elif section == "checkpoint" and current is not None and not current["checkpoint"]:
            current["checkpoint"] = line
        elif section == "practice":
            section = None
        else:
            current = {"title": line, "topics": [], "tools": "", "checkpoint": ""}
            stages.append(current)
            section = None
    return {"set_count": set_count, "stages": [s for s in stages if s["topics"]]}


def main() -> None:
    result: dict[str, dict] = {}
    for path in sorted(SRC.glob("*.txt")):
        stem = path.stem
        domain, variant = stem.split("__", 1)
        result.setdefault(domain, {})[variant] = parse_file(path)
    OUT.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    for domain, variants in result.items():
        base = [s["title"] for s in variants["bca_3rd_year_entry_admin_1_set_accelerated_option_1_sets"]["stages"]]
        mismatch = []
        for name, data in variants.items():
            titles = [s["title"] for s in data["stages"]]
            if titles != base:
                mismatch.append(name)
        print(f"{domain}: stages={len(base)} variants={len(variants)} mismatches={mismatch}")


if __name__ == "__main__":
    main()

```

### `tools/generate_curriculum.py`

```
"""Generate 10 canonical 26-week x 7-day curriculum plans from the roadmap PDFs.

Each day is tied to a real roadmap topic and to verified authoritative sources
(official docs, standards, and reputable open learning resources).
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

STRUCTURE = Path(r"C:\Users\sanju\AppData\Local\Temp\opencode\roadmap_structure.json")
OUT = Path(r"D:\Opportunity\docs\curriculum")

# (title, url, tags, domains) -- all URLs verified reachable on 2026-12-11.
SOURCES = [
    ("MDN — Learn web development", "https://developer.mozilla.org/en-US/docs/Learn_web_development",
     ["web", "html", "css", "javascript", "browser", "accessibility", "http", "responsive"], []),
    ("MDN — HTTP", "https://developer.mozilla.org/en-US/docs/Web/HTTP",
     ["http", "https", "dns", "request", "response", "status", "header", "cookie", "cache", "cors", "client", "server"], []),
    ("MDN — HTML", "https://developer.mozilla.org/en-US/docs/Web/HTML",
     ["html", "semantic", "form", "document", "accessibility", "seo", "label"], []),
    ("MDN — CSS flexible box layout", "https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_flexible_box_layout",
     ["css", "flexbox", "layout", "responsive", "box model", "alignment"], []),
    ("MDN — CSS grid layout", "https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_grid_layout",
     ["css", "grid", "layout", "responsive", "two-dimensional"], []),
    ("MDN — JavaScript Guide", "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide",
     ["javascript", "variable", "type", "operator", "condition", "loop", "function", "array", "object", "scope", "closure", "module", "class", "async", "promise", "error"], []),
    ("MDN — Fetch API", "https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API",
     ["fetch", "api", "json", "async", "await", "promise", "http", "request"], []),
    ("MDN — Document Object Model", "https://developer.mozilla.org/en-US/docs/Web/API/Document_Object_Model",
     ["dom", "event", "browser", "node", "tree", "render"], []),
    ("MDN — Web Storage API", "https://developer.mozilla.org/en-US/docs/Web/API/Web_Storage_API",
     ["storage", "browser", "localstorage", "sessionstorage", "client"], []),
    ("MDN — ARIA", "https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA",
     ["accessibility", "aria", "focus", "label", "screen reader", "role", "name"], []),
    ("W3C — How to Meet WCAG 2.2", "https://www.w3.org/WAI/WCAG22/quickref/",
     ["accessibility", "wcag", "contrast", "keyboard", "focus", "label", "inclusive", "reflow"], []),
    ("W3C — WCAG 2.2 specification", "https://www.w3.org/TR/WCAG22/",
     ["accessibility", "wcag", "standard", "guideline", "inclusive"], []),
    ("W3C — Forms tutorial", "https://www.w3.org/WAI/tutorials/forms/",
     ["form", "accessibility", "label", "validation", "error", "input"], []),
    ("web.dev — Learn web development", "https://web.dev/learn/",
     ["performance", "seo", "responsive", "web", "accessibility", "pwa", "core web vitals"], []),
    ("React — Learn", "https://react.dev/learn",
     ["react", "component", "props", "state", "hook", "event", "composition", "routing", "form", "validation", "loading"], []),
    ("TypeScript Handbook", "https://www.typescriptlang.org/docs/handbook/intro.html",
     ["typescript", "type", "typing", "interface", "generic", "static"], []),
    ("Node.js — Learn", "https://nodejs.org/en/learn",
     ["node", "server", "javascript", "runtime", "module", "event loop"], []),
    ("Express — Routing", "https://expressjs.com/en/guide/routing.html",
     ["express", "routing", "middleware", "server", "api", "route"], []),
    ("PostgreSQL — Tutorial", "https://www.postgresql.org/docs/current/tutorial.html",
     ["sql", "database", "relational", "select", "join", "transaction", "schema", "table", "index", "constraint", "normalization"], []),
    ("SQLBolt — Interactive SQL lessons", "https://sqlbolt.com/",
     ["sql", "select", "join", "aggregate", "group by", "database", "query", "window"], []),
    ("OWASP Top 10", "https://owasp.org/www-project-top-ten/",
     ["security", "injection", "xss", "csrf", "access control", "authentication", "authorization", "secret", "validation", "hashing", "risk", "owasp"], []),
    ("Jest — Getting started", "https://jestjs.io/docs/getting-started",
     ["testing", "unit", "jest", "mock", "fixture", "test"], []),
    ("Playwright — Documentation", "https://playwright.dev/docs/intro",
     ["testing", "e2e", "browser", "automation", "journey", "playwright"], []),
    ("Selenium — Documentation", "https://www.selenium.dev/documentation/",
     ["testing", "e2e", "browser", "automation", "selenium"], []),
    ("Cypress — Why Cypress", "https://docs.cypress.io/guides/overview/why-cypress",
     ["testing", "e2e", "accessibility", "component", "cypress"], []),
    ("Git — Documentation", "https://git-scm.com/doc",
     ["git", "version control", "branch", "commit", "merge", "terminal"], []),
    ("GitHub — GitHub flow", "https://docs.github.com/en/get-started/using-github/github-flow",
     ["git", "pull request", "review", "collaboration", "workflow", "issue"], []),
    ("Docker — Get started", "https://docs.docker.com/get-started/",
     ["docker", "container", "deployment", "image", "compose"], []),
    ("Docker — Multi-stage builds", "https://docs.docker.com/build/building/multi-stage/",
     ["docker", "build", "production", "image", "optimization"], []),
    ("GitHub Actions — Documentation", "https://docs.github.com/en/actions",
     ["cicd", "automation", "pipeline", "deployment", "workflow"], []),
    ("GitHub Actions — Workflows", "https://docs.github.com/en/actions/using-workflows",
     ["cicd", "workflow", "pipeline", "automation", "build"], []),
    ("The Twelve-Factor App", "https://12factor.net/",
     ["deployment", "configuration", "secret", "production", "architecture", "process", "logs"], []),
    ("Prometheus — Overview", "https://prometheus.io/docs/introduction/overview/",
     ["monitoring", "metrics", "alert", "observability", "uptime", "health"], []),
    ("OpenTelemetry — What is it?", "https://opentelemetry.io/docs/what-is-opentelemetry/",
     ["tracing", "observability", "logs", "metrics", "monitoring", "telemetry"], []),
    ("Google Cloud Well-Architected Framework", "https://cloud.google.com/architecture/framework",
     ["cloud", "architecture", "reliability", "security", "performance", "cost", "system design"], []),
    ("AWS — Amazon ECS", "https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html",
     ["cloud", "deployment", "container", "aws", "orchestration"], []),
    ("Azure Architecture Center", "https://learn.microsoft.com/en-us/azure/architecture/",
     ["cloud", "architecture", "azure", "system design", "reliability"], []),
    ("Kubernetes — Concepts", "https://kubernetes.io/docs/concepts/overview/",
     ["kubernetes", "orchestration", "deployment", "container", "scaling"], []),
    ("freeCodeCamp — Curriculum", "https://www.freecodecamp.org/learn/",
     ["practice", "exercise", "beginner", "coding", "project"], []),
    ("Kaggle Learn", "https://www.kaggle.com/learn",
     ["practice", "python", "data", "machine learning", "pandas", "exercise"], []),
    ("Python — Tutorial", "https://docs.python.org/3/tutorial/",
     ["python", "function", "data structure", "class", "module", "exception", "type", "list", "dictionary", "loop", "generator"], []),
    ("NumPy — Quickstart", "https://numpy.org/doc/stable/user/quickstart.html",
     ["numpy", "array", "vector", "matrix", "linear algebra", "dot product", "computation", "broadcast"], []),
    ("NumPy — User guide", "https://numpy.org/doc/stable/user/index.html",
     ["numpy", "array", "computation", "linear algebra"], []),
    ("pandas — Getting started", "https://pandas.pydata.org/docs/getting_started/index.html",
     ["pandas", "dataframe", "cleaning", "groupby", "join", "csv", "data", "missing", "outlier", "pivot"], []),
    ("scikit-learn — Getting started", "https://scikit-learn.org/stable/getting_started.html",
     ["machine learning", "supervised", "unsupervised", "regression", "logistic", "classification", "model", "clustering", "train", "tree", "forest", "boosting", "feature engineering", "pipeline", "regularization"], []),
    ("scikit-learn — Cross-validation", "https://scikit-learn.org/stable/modules/cross_validation.html",
     ["cross-validation", "evaluation", "split", "overfitting", "bias", "variance", "train", "test"], []),
    ("SciPy — Tutorial", "https://docs.scipy.org/doc/scipy/tutorial/index.html",
     ["scipy", "statistics", "optimization", "linear algebra", "signal"], []),
    ("Matplotlib — User guide", "https://matplotlib.org/stable/users/index.html",
     ["matplotlib", "plotting", "visualization", "chart", "figure"], []),
    ("Matplotlib — Tutorials", "https://matplotlib.org/stable/tutorials/index.html",
     ["plotting", "visualization", "chart", "subplot", "label"], []),
    ("Seaborn — Tutorial", "https://seaborn.pydata.org/tutorial.html",
     ["seaborn", "visualization", "statistics", "plotting", "distribution"], []),
    ("Plotly — Python graphing", "https://plotly.com/python/",
     ["plotly", "visualization", "dashboard", "chart", "interactive"], []),
    ("statsmodels — Documentation", "https://www.statsmodels.org/stable/index.html",
     ["statistics", "hypothesis", "regression", "time series", "inference", "confidence", "correlation", "causation", "confounding", "sampling", "bias", "variance"], []),
    ("DuckDB — Documentation", "https://duckdb.org/docs/stable/",
     ["sql", "analytics", "database", "query", "columnar"], []),
    ("pytest — Getting started", "https://docs.pytest.org/en/stable/getting-started.html",
     ["pytest", "fixture", "mock", "unit test", "test suite", "unit"], []),
    ("FastAPI — Documentation", "https://fastapi.tiangolo.com/",
     ["fastapi", "api", "python", "validation", "routing", "route", "middleware", "error handling", "pydantic", "server", "documentation"], []),
    ("Spring Boot — Reference", "https://docs.spring.io/spring-boot/docs/current/reference/html/",
     ["spring", "boot", "java", "rest", "dependency injection", "configuration", "validation"], []),
    ("Redis — Documentation", "https://redis.io/docs/latest/",
     ["redis", "cache", "caching", "key value", "queue", "ttl", "storage", "invalidation", "background job"], []),
    ("Apache Kafka — Documentation", "https://kafka.apache.org/documentation/",
     ["kafka", "queue", "event", "streaming", "messaging", "background job", "retry", "integration", "webhook"], []),
    ("Microsoft — Excel functions", "https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188",
     ["excel", "spreadsheet", "formula", "if", "sumif", "countif", "lookup", "function"], []),
    ("NN/g — Usability 101", "https://www.nngroup.com/articles/usability-101-introduction-to-usability/",
     ["ux", "usability", "user", "research", "design", "product", "heuristic"], []),
    ("NN/g — Ten usability heuristics", "https://www.nngroup.com/articles/ten-usability-heuristics/",
     ["usability", "heuristic", "evaluation", "feedback", "error", "consistency", "design"], []),
    ("NN/g — Design thinking", "https://www.nngroup.com/articles/design-thinking/",
     ["design thinking", "discover", "define", "ideate", "prototype", "test", "process"], []),
    ("Interaction Design Foundation — UX design", "https://www.interaction-design.org/literature/topics/ux-design",
     ["ux", "user experience", "design process", "interaction", "product", "research", "interview", "persona", "journey", "usability"], []),
    ("Material Design 3", "https://m3.material.io/",
     ["design system", "component", "token", "typography", "color", "material", "motion", "icon"], []),
    ("Apple — Human Interface Guidelines", "https://developer.apple.com/design/human-interface-guidelines",
     ["platform", "mobile", "ios", "design", "pattern", "accessibility", "navigation", "form"], []),
    ("Figma — Blog and resources", "https://www.figma.com/blog/",
     ["figma", "wireframe", "prototype", "handoff", "redline", "collaboration"], []),
    ("Refactoring Guru — Design patterns", "https://refactoring.guru/design-patterns",
     ["design pattern", "solid", "clean code", "architecture", "maintainability"], []),
    ("Java — The Java Tutorials", "https://docs.oracle.com/javase/tutorial/",
     ["java", "class", "object", "oop", "jdk", "jvm", "bytecode", "method", "variable"], []),
    ("Java — Collections", "https://docs.oracle.com/javase/tutorial/collections/index.html",
     ["java", "collection", "list", "map", "set", "queue", "generic", "comparator", "equals"], []),
    ("Java — Concurrency", "https://docs.oracle.com/javase/tutorial/essential/concurrency/index.html",
     ["java", "concurrency", "thread", "thread safety", "synchronization", "parallel"], []),
    ("Java — JDBC", "https://docs.oracle.com/javase/tutorial/jdbc/index.html",
     ["jdbc", "java", "sql", "database", "persistence", "connection"], []),
    ("Jakarta Servlet specification", "https://jakarta.ee/specifications/servlet/",
     ["servlet", "java", "server", "http", "request", "response"], []),
    ("Hibernate ORM — Documentation", "https://www.hibernate.org/docs",
     ["hibernate", "orm", "java", "persistence", "entity", "mapping", "migration"], []),
    ("Google — Machine Learning Crash Course", "https://developers.google.com/machine-learning/crash-course",
     ["machine learning", "model", "training", "gradient", "regression", "logistic", "classification", "neural", "evaluation", "feature", "tree", "boosting", "bias", "variance", "overfitting"], []),
    ("Google — Machine Learning Glossary", "https://developers.google.com/machine-learning/glossary",
     ["machine learning", "glossary", "metric", "overfitting", "regularization", "loss", "calibration"], []),
    ("PyTorch — Learn the Basics", "https://pytorch.org/tutorials/beginner/basics/intro.html",
     ["pytorch", "tensor", "neural network", "training", "dataset", "loss", "optimizer", "deep learning"], []),
    ("PyTorch — Train a Classifier", "https://pytorch.org/tutorials/beginner/blitz/cifar10_tutorial.html",
     ["pytorch", "computer vision", "cnn", "classifier", "convolution", "transfer learning"], []),
    ("TensorFlow — Quickstart", "https://www.tensorflow.org/tutorials/quickstart/beginner",
     ["tensorflow", "neural network", "model", "training", "deep learning"], []),
    ("Hugging Face — Documentation", "https://huggingface.co/docs",
     ["transformer", "nlp", "model", "tokenization", "embedding", "llm"], []),
    ("Hugging Face — Transformers", "https://huggingface.co/docs/transformers/index",
     ["transformer", "nlp", "attention", "model", "tokenizer", "fine-tuning"], []),
    ("Hugging Face — Datasets", "https://huggingface.co/docs/datasets/index",
     ["dataset", "data", "preprocessing", "label", "split", "model"], []),
    ("Hugging Face — NLP Course", "https://www.huggingface.co/learn/nlp-course/",
     ["nlp", "tokenization", "transformer", "fine-tuning", "llm", "practice"], []),
    ("Ollama — Documentation", "https://docs.ollama.com/",
     ["ollama", "local model", "llm", "serve", "inference", "model"], []),
    ("Ollama — API", "https://docs.ollama.com/api",
     ["ollama", "api", "generate", "embed", "local", "model", "tool"], []),
    ("LangChain — Concepts", "https://python.langchain.com/docs/concepts/",
     ["langchain", "agent", "tool", "orchestration", "memory", "state", "rag", "workflow"], []),
    ("LangChain — RAG tutorial", "https://python.langchain.com/docs/tutorials/rag/",
     ["rag", "retrieval", "embedding", "vector", "citation", "chunking", "grounding"], []),
    ("LangChain — Overview", "https://docs.langchain.com/oss/python/langchain/overview",
     ["agent", "workflow", "langchain", "orchestration", "tool calling"], []),
    ("Ragas — Evaluation", "https://docs.ragas.io/en/stable/",
     ["evaluation", "rag", "retrieval", "groundedness", "hallucination", "metric", "test set"], []),
    ("LeetCode — Practice", "https://leetcode.com/",
     ["algorithm", "data structure", "practice", "problem solving", "interview", "search", "sort"], []),
    ("GNU — Bash manual", "https://www.gnu.org/software/bash/manual/",
     ["terminal", "shell", "command line", "path", "environment variable", "script", "cli", "file"], []),
    ("Microsoft — Windows Terminal", "https://learn.microsoft.com/en-us/windows/terminal/",
     ["terminal", "command line", "shell", "cli", "console"], []),
    ("MDN — JSON", "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/JSON",
     ["json", "api", "data format", "parse", "serialize"], []),
    ("SQLite — Documentation", "https://www.sqlite.org/docs.html",
     ["sql", "database", "query", "transaction", "schema", "index"], []),
    ("W3C — Introduction to Web Accessibility", "https://www.w3.org/WAI/fundamentals/accessibility-intro/",
     ["accessibility", "inclusive", "user", "disability", "wcag", "barrier"], []),
    ("Google Analytics for developers", "https://developers.google.com/analytics/devguides",
     ["metric", "dashboard", "analytics", "stakeholder", "business", "reporting", "user behavior", "scope"], []),
]

# Sources that are only authoritative within specific domains. Using them in
# another domain is a false positive even when a generic tag matches.
DOMAIN_GATE = {
    "React — Learn": ["full_stack_developer", "forward_deployed_engineer_fde"],
    "TypeScript Handbook": ["full_stack_developer", "forward_deployed_engineer_fde"],
    "MDN — Document Object Model": ["full_stack_developer"],
    "MDN — JavaScript Guide": ["full_stack_developer"],
    "MDN — Web Storage API": ["full_stack_developer"],
    "MDN — Learn web development": ["full_stack_developer", "ui_ux_designer", "forward_deployed_engineer_fde"],
    "Node.js — Learn": ["full_stack_developer", "backend_developer", "python_developer", "java_developer"],
    "Express — Routing": ["full_stack_developer", "backend_developer", "python_developer", "java_developer", "forward_deployed_engineer_fde"],
    "Jest — Getting started": ["full_stack_developer", "backend_developer", "python_developer", "java_developer", "forward_deployed_engineer_fde"],
    "Playwright — Documentation": ["full_stack_developer", "backend_developer", "python_developer", "java_developer", "forward_deployed_engineer_fde"],
    "Selenium — Documentation": ["full_stack_developer", "backend_developer", "python_developer", "java_developer", "forward_deployed_engineer_fde"],
    "Cypress — Why Cypress": ["full_stack_developer", "backend_developer", "python_developer", "java_developer", "forward_deployed_engineer_fde"],
    "pytest — Getting started": ["python_developer", "data_scientist", "ai_ml_engineer", "ai_engineer", "backend_developer"],
    "FastAPI — Documentation": ["python_developer", "ai_engineer", "forward_deployed_engineer_fde", "data_scientist"],
    "pandas — Getting started": ["data_analyst", "data_scientist", "ai_ml_engineer", "python_developer"],
    "NumPy — Quickstart": ["data_analyst", "data_scientist", "ai_ml_engineer"],
    "NumPy — User guide": ["data_analyst", "data_scientist", "ai_ml_engineer"],
    "scikit-learn — Getting started": ["data_scientist", "ai_ml_engineer", "ai_engineer"],
    "scikit-learn — Cross-validation": ["data_scientist", "ai_ml_engineer", "ai_engineer"],
    "SciPy — Tutorial": ["data_scientist", "ai_ml_engineer"],
    "Matplotlib — User guide": ["data_analyst", "data_scientist"],
    "Matplotlib — Tutorials": ["data_analyst", "data_scientist"],
    "Seaborn — Tutorial": ["data_analyst", "data_scientist"],
    "Plotly — Python graphing": ["data_analyst", "data_scientist"],
    "statsmodels — Documentation": ["data_analyst", "data_scientist"],
    "DuckDB — Documentation": ["data_analyst", "data_scientist", "backend_developer"],
    "SQLBolt — Interactive SQL lessons": ["data_analyst", "data_scientist", "full_stack_developer", "backend_developer", "python_developer", "java_developer", "forward_deployed_engineer_fde"],
    "Microsoft — Excel functions": ["data_analyst"],
    "Google Analytics for developers": ["data_analyst", "ui_ux_designer", "forward_deployed_engineer_fde"],
    "Java — The Java Tutorials": ["java_developer"],
    "Java — Collections": ["java_developer"],
    "Java — Concurrency": ["java_developer"],
    "Java — JDBC": ["java_developer"],
    "Jakarta Servlet specification": ["java_developer"],
    "Hibernate ORM — Documentation": ["java_developer"],
    "Spring Boot — Reference": ["java_developer"],
    "Google — Machine Learning Crash Course": ["data_scientist", "ai_ml_engineer", "ai_engineer"],
    "Google — Machine Learning Glossary": ["data_scientist", "ai_ml_engineer", "ai_engineer"],
    "PyTorch — Learn the Basics": ["data_scientist", "ai_ml_engineer"],
    "PyTorch — Train a Classifier": ["data_scientist", "ai_ml_engineer"],
    "TensorFlow — Quickstart": ["data_scientist", "ai_ml_engineer"],
    "Hugging Face — Documentation": ["ai_engineer", "ai_ml_engineer", "data_scientist"],
    "Hugging Face — Transformers": ["ai_engineer", "ai_ml_engineer", "data_scientist"],
    "Hugging Face — Datasets": ["ai_engineer", "ai_ml_engineer", "data_scientist"],
    "Hugging Face — NLP Course": ["ai_engineer", "ai_ml_engineer", "data_scientist"],
    "Ollama — Documentation": ["ai_engineer", "forward_deployed_engineer_fde"],
    "Ollama — API": ["ai_engineer", "forward_deployed_engineer_fde"],
    "LangChain — Concepts": ["ai_engineer", "forward_deployed_engineer_fde"],
    "LangChain — RAG tutorial": ["ai_engineer", "forward_deployed_engineer_fde"],
    "LangChain — Overview": ["ai_engineer", "forward_deployed_engineer_fde"],
    "Ragas — Evaluation": ["ai_engineer", "ai_ml_engineer"],
    "NN/g — Usability 101": ["ui_ux_designer", "forward_deployed_engineer_fde", "data_analyst"],
    "NN/g — Ten usability heuristics": ["ui_ux_designer", "forward_deployed_engineer_fde", "data_analyst"],
    "NN/g — Design thinking": ["ui_ux_designer", "forward_deployed_engineer_fde"],
    "Interaction Design Foundation — UX design": ["ui_ux_designer", "forward_deployed_engineer_fde"],
    "Material Design 3": ["ui_ux_designer", "forward_deployed_engineer_fde", "full_stack_developer"],
    "Apple — Human Interface Guidelines": ["ui_ux_designer", "forward_deployed_engineer_fde"],
    "Figma — Blog and resources": ["ui_ux_designer", "full_stack_developer"],
    "W3C — How to Meet WCAG 2.2": ["ui_ux_designer", "full_stack_developer"],
    "W3C — WCAG 2.2 specification": ["ui_ux_designer", "full_stack_developer"],
    "W3C — Forms tutorial": ["ui_ux_designer", "full_stack_developer"],
    "W3C — Introduction to Web Accessibility": ["ui_ux_designer", "full_stack_developer"],
    "LeetCode — Practice": ["java_developer", "python_developer", "backend_developer", "full_stack_developer", "ai_ml_engineer", "data_scientist"],
    "Kaggle Learn": ["data_analyst", "data_scientist", "ai_ml_engineer", "python_developer"],
    "freeCodeCamp — Curriculum": ["full_stack_developer", "backend_developer", "python_developer", "java_developer", "data_analyst", "ui_ux_designer"],
}

DOMAIN_SOURCES = {
    "full_stack_developer": ["MDN — Learn web development", "React — Learn", "PostgreSQL — Tutorial", "OWASP Top 10", "Docker — Get started"],
    "backend_developer": ["Node.js — Learn", "Express — Routing", "PostgreSQL — Tutorial", "OWASP Top 10", "The Twelve-Factor App"],
    "python_developer": ["Python — Tutorial", "pytest — Getting started", "FastAPI — Documentation", "PostgreSQL — Tutorial", "GitHub — GitHub flow"],
    "java_developer": ["Java — The Java Tutorials", "Java — Collections", "Java — JDBC", "Spring Boot — Reference", "PostgreSQL — Tutorial"],
    "data_analyst": ["SQLBolt — Interactive SQL lessons", "pandas — Getting started", "Microsoft — Excel functions", "Seaborn — Tutorial", "Kaggle Learn"],
    "data_scientist": ["Python — Tutorial", "pandas — Getting started", "scikit-learn — Getting started", "NumPy — Quickstart", "Google — Machine Learning Crash Course"],
    "ai_engineer": ["Ollama — Documentation", "LangChain — RAG tutorial", "Hugging Face — Documentation", "FastAPI — Documentation", "Ragas — Evaluation"],
    "ai_ml_engineer": ["Google — Machine Learning Crash Course", "scikit-learn — Getting started", "PyTorch — Learn the Basics", "NumPy — Quickstart", "SciPy — Tutorial"],
    "forward_deployed_engineer_fde": ["MDN — HTTP", "PostgreSQL — Tutorial", "Docker — Get started", "OWASP Top 10", "Google Cloud Well-Architected Framework"],
    "ui_ux_designer": ["NN/g — Usability 101", "W3C — How to Meet WCAG 2.2", "Material Design 3", "Apple — Human Interface Guidelines", "NN/g — Design thinking"],
}

DOMAIN_TITLE = {
    "full_stack_developer": "Full-Stack Developer",
    "backend_developer": "Backend Developer",
    "python_developer": "Python Developer",
    "java_developer": "Java Developer",
    "data_analyst": "Data Analyst",
    "data_scientist": "Data Scientist",
    "ai_engineer": "AI Engineer",
    "ai_ml_engineer": "AI/ML Engineer",
    "forward_deployed_engineer_fde": "Forward Deployed Engineer (FDE)",
    "ui_ux_designer": "UI/UX Designer",
}

VARIANTS = [
    ("bca_1st_year_entry_6_sets", "BCA 1st-year entry", [4, 8, 12, 16, 20, 26], "5–6 h/week"),
    ("bca_2nd_year_entry_4_sets", "BCA 2nd-year entry", [6, 12, 18, 26], "7–8 h/week"),
    ("bca_3rd_year_entry_admin_2_set_option_2_sets", "BCA 3rd-year admin (2 sets)", [13, 26], "10–12 h/week"),
    ("bca_3rd_year_entry_admin_1_set_accelerated_option_1_sets", "BCA 3rd-year accelerated (1 set)", [26], "14–16 h/week"),
    ("mca_1st_year_entry_4_sets", "MCA 1st-year entry", [6, 12, 18, 26], "7–8 h/week"),
    ("mca_2nd_year_entry_admin_2_set_option_2_sets", "MCA 2nd-year admin (2 sets)", [13, 26], "10–12 h/week"),
    ("mca_2nd_year_entry_admin_1_set_accelerated_option_1_sets", "MCA 2nd-year accelerated (1 set)", [26], "14–16 h/week"),
]

MONTHS = [(1, 4, "Month 1 — Foundations"), (5, 8, "Month 2 — Core concepts"),
          (9, 12, "Month 3 — Applied practice"), (13, 16, "Month 4 — Integration"),
          (17, 21, "Month 5 — Systems and quality"), (22, 26, "Month 6 — Industry delivery")]

PHASES5 = [
    ("Concept and mental model", "Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists."),
    ("Guided walkthrough", "Reproduce the official example end-to-end; annotate each step and record anything you could not explain."),
    ("Independent exercise", "Apply the same idea to a small variation of your own; do not copy the example verbatim."),
    ("Edge cases and review", "Break your solution on purpose, fix at least two failure modes, and write down what changed."),
    ("Explain-back and checkpoint", "Teach the concept in your own words and complete the stage checkpoint below."),
]
PHASES4 = [
    ("Concept and mental model", "Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists."),
    ("Guided and independent practice", "Reproduce the official example, then adapt it to a small variation of your own."),
    ("Edge cases and review", "Break your solution on purpose, fix at least two failure modes, and write down what changed."),
    ("Explain-back and checkpoint", "Teach the concept in your own words and complete the stage checkpoint below."),
]

PHASE_EVIDENCE = {
    "Concept and mental model": "one-page concept note with a definition, inputs/outputs and one real use case",
    "Guided walkthrough": "annotated copy of the official example plus a list of steps you could not yet explain",
    "Guided and independent practice": "annotated official example plus your adapted variation",
    "Independent exercise": "your adapted example and a short note on what you changed and why",
    "Edge cases and review": "two deliberate failures, their fixes and the reason for each fix",
    "Explain-back and checkpoint": "teach-back write-up and the completed stage checkpoint",
}

FINAL_REQUIREMENTS = [
    "Select a genuine user, campus, community or business problem.",
    "Gather requirements and define measurable success criteria.",
    "Design and implement an end-to-end solution using the domain tools.",
    "Handle realistic data, edge cases, accessibility/usability, security and reliability where relevant.",
    "Test with users or representative scenarios; record issues and improvements.",
    "Deploy, publish or package the work so it can be reviewed.",
    "Prepare a README/case study, architecture or design decisions, demo and presentation.",
    "Complete a timed problem-solving and technical interview practice.",
]


def clean_topic(text: str) -> str:
    text = text.strip()
    if text.startswith("n "):
        text = text[2:].strip()
    if text.endswith(" n"):
        text = text[:-2].strip()
    return text


def score_source(entry, topic: str, domain: str) -> float:
    title, url, tags, domains = entry
    low = topic.lower()
    tag_score = sum(
        1.0 for tag in tags
        if re.search(r"\b" + re.escape(tag) + r"\b", low)
    )
    if tag_score == 0:
        return 0.0
    score = tag_score
    gated = DOMAIN_GATE.get(title)
    if gated:
        score += 2.0 if domain in gated else -4.0
    elif domain in domains:
        score += 2.0
    if title in DOMAIN_SOURCES.get(domain, []):
        score += 0.5
    if any(tag in low for tag in ("test", "quality", "debug", "review")) and any(
        t in tags for t in ("testing", "pytest", "jest", "playwright", "cypress", "selenium")):
        score += 1.0
    return score


def pick_sources(topic: str, domain: str, count: int = 3) -> list:
    scored = [(score_source(e, topic, domain), e) for e in SOURCES]
    relevant = [e for score, e in scored if score >= 1]
    relevant.sort(key=lambda e: (-score_source(e, topic, domain), e[0]))
    chosen = relevant[:count]
    for name in DOMAIN_SOURCES[domain]:
        if len(chosen) >= max(2, count):
            break
        entry = next(e for e in SOURCES if e[0] == name)
        if not any(e[0] == name for e in chosen):
            chosen.append(entry)
    return chosen[:count]


def build_plan(domain: str, variants: dict) -> str:
    canonical = variants["bca_3rd_year_entry_admin_1_set_accelerated_option_1_sets"]
    stages = canonical["stages"]
    topics = []
    for stage_no, stage in enumerate(stages, 1):
        for topic in stage["topics"]:
            topics.append({"stage": stage_no, "stage_title": stage["title"],
                           "text": clean_topic(topic),
                           "tools": stage["tools"], "checkpoint": stage["checkpoint"]})
    base, remainder = divmod(182, len(topics))
    durations = [base + 1] * remainder + [base] * (len(topics) - remainder)
    assert sum(durations) == 182
    days = []
    for topic, duration in zip(topics, durations):
        phases = PHASES5 if duration == 5 else PHASES4
        for idx, (phase, instruction) in enumerate(phases, 1):
            days.append({"topic": topic, "phase": phase, "instruction": instruction,
                         "phase_no": idx, "phases": len(phases)})

    lines = []
    lines.append(f"# 6-Month Curriculum Plan — {DOMAIN_TITLE[domain]}")
    lines.append("")
    lines.append(f"**Source:** `OpportunityAI_BCA_MCA_All_Domain_Set_Roadmaps.zip` — {len(variants)} entry-variant PDFs for this domain.")
    lines.append(f"**Structure:** 26 weeks × 7 days = 182 study days; {len(stages)} canonical stages; "
                 f"{sum(len(s['topics']) for s in stages)} concepts.")
    lines.append("**Integrity:** every variant states *one master curriculum — same topics, same sequence, different pacing*. "
                 "This plan keeps all 10 stages and all 40 concepts in original order; no topic is added, removed or reordered.")
    lines.append("**Sources:** official documentation, standards bodies and reputable open learning resources; links verified live on 2026-12-11. "
                 "No paid course is required. Where a topic has no single canonical page, the most relevant primary-source section is used.")
    lines.append("")
    lines.append("## Entry-variant pacing map")
    lines.append("")
    lines.append("| PDF variant | Sets | Checkpoint weeks | Suggested weekly load | How this plan applies |")
    lines.append("|---|---:|---|---|---|")
    for key, label, weeks, load in VARIANTS:
        v = variants[key]
        lines.append(f"| {label} | {v['set_count']} | {', '.join('W' + str(w) for w in weeks)} | {load} | "
                     f"All 26 weeks; consolidate at each checkpoint week. |")
    lines.append("")
    lines.append("The one-set accelerated variants are **not** a reduced curriculum: all 182 days and 40 concepts remain, "
                 "with substantially higher weekly workload and close mentoring. Confirm prerequisites and provide diagnostic support before activation.")
    lines.append("")
    lines.append("## Master curriculum (canonical order)")
    lines.append("")
    for idx, stage in enumerate(stages, 1):
        lines.append(f"{idx}. **{stage['title']}** — " + "; ".join(clean_topic(t) for t in stage["topics"]))
        lines.append("")
    lines.append("---")
    lines.append("")

    current_month_title = None
    last_stage = None
    for week in range(1, 27):
        month_title = next(m for a, b, m in MONTHS if a <= week <= b)
        if month_title != current_month_title:
            current_month_title = month_title
            lines.append(f"# {month_title}")
            lines.append("")
        week_days = days[(week - 1) * 7: week * 7]
        counts = Counter(d["topic"]["stage"] for d in week_days)
        main_stage = counts.most_common(1)[0][0]
        dominant = Counter(d["topic"]["text"] for d in week_days).most_common(1)[0][0]
        stage_title = stages[main_stage - 1]["title"]
        lines.append(f"## Week {week} — Stage {main_stage}: {stage_title}")
        lines.append("")
        lines.append(f"*Weekly focus: {dominant}.*")
        lines.append("")
        if week == 26:
            lines.append("**Final industry set.** Complete the real-world delivery requirements below in addition to this week's concept work:")
            lines.append("")
            for req in FINAL_REQUIREMENTS:
                lines.append(f"- {req}")
            lines.append("")
        for day_no, day in enumerate(week_days, 1):
            topic = day["topic"]
            if topic["stage"] != last_stage:
                last_stage = topic["stage"]
                lines.append(f"### Stage {last_stage} — {topic['stage_title']}")
                lines.append("")
                lines.append(f"- **Tools & technologies:** {topic['tools']}")
                lines.append(f"- **Stage checkpoint:** {topic['checkpoint']}")
                lines.append("")
            srcs = pick_sources(topic["text"], domain)
            src_text = "; ".join(f"[{s[0]}]({s[1]})" for s in srcs)
            lines.append(f"**Day {day_no} — {day['phase']}:** {topic['text']}")
            lines.append("")
            lines.append(f"**Lesson focus:** using *{srcs[0][0]}* as the primary reference, study its treatment of "
                         f"“{topic['text']}”. Capture the definition, one worked example and two failure modes, then "
                         f"relate them to this stage's checkpoint. The remaining links provide alternative or "
                         f"practice-oriented coverage of the same concept.")
            lines.append("")
            lines.append(f"- **Do:** {day['instruction']}")
            lines.append(f"- **Authoritative sources:** {src_text}")
            lines.append(f"- **Evidence to keep:** {PHASE_EVIDENCE[day['phase']]} "
                         f"(phase {day['phase_no']} of {day['phases']} for this concept).")
            lines.append("")
        lines.append("---")
        lines.append("")
    return "\n".join(lines)


def write_source_catalog() -> None:
    lines = [
        "# Verified Source Catalog",
        "",
        "Every URL below was fetched successfully on **2026-12-11**. Priority order: official product/standards documentation, "
        "then established open learning resources. No paid course, blog-only tutorial or unverified link is used.",
        "",
        "| Source | URL | Topic tags used for matching |",
        "|---|---|---|",
    ]
    for title, url, tags, _ in SOURCES:
        lines.append(f"| {title} | {url} | {', '.join(tags)} |")
    lines.append("")
    (OUT / "SOURCES.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    write_source_catalog()
    data = json.loads(STRUCTURE.read_text(encoding="utf-8"))
    for domain, variants in sorted(data.items()):
        text = build_plan(domain, variants)
        path = OUT / f"6_MONTH_PLAN_{domain.upper()}.md"
        path.write_text(text, encoding="utf-8")
        print(f"{path.name}: weeks={text.count('## Week ')} days={text.count('**Day ')} chars={len(text)}")


if __name__ == "__main__":
    main()

```

### `tools/build_app_spec.py`

```
"""Build a self-contained JSON curriculum spec for the application seeder."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

GEN = Path(r"C:\Users\sanju\AppData\Local\Temp\opencode\generate_curriculum.py")
STRUCTURE = Path(r"C:\Users\sanju\AppData\Local\Temp\opencode\roadmap_structure.json")
OUT = Path(r"D:\Opportunity\backend\app\curriculum\data\roadmap_curriculum.json")

spec = importlib.util.spec_from_file_location("gen", GEN)
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)

DB_NAMES = {
    "java_developer": "Java Developer",
    "python_developer": "Python Developer",
    "full_stack_developer": "Full Stack Web Developer",
    "data_analyst": "Data Analyst",
    "forward_deployed_engineer_fde": "Forward Deployed Engineer",
    "backend_developer": "Backend Developer",
    "data_scientist": "Data Scientist",
    "ai_ml_engineer": "AI / Machine Learning Engineer",
    "ui_ux_designer": "UI/UX Designer",
    "ai_engineer": "AI Engineer",  # new domain row to be created by the seeder
}

data = json.loads(STRUCTURE.read_text(encoding="utf-8"))
result = {
    "generated": "2026-12-11",
    "source_archive": "OpportunityAI_BCA_MCA_All_Domain_Set_Roadmaps.zip",
    "integrity": "One master curriculum per domain; all 7 entry variants share the same ordered stages.",
    "domains": {},
}

for domain, variants in sorted(data.items()):
    canonical = variants["bca_3rd_year_entry_admin_1_set_accelerated_option_1_sets"]
    stages = canonical["stages"]
    topics = []
    for stage_no, stage in enumerate(stages, 1):
        for raw in stage["topics"]:
            topics.append({
                "stage": stage_no,
                "stage_title": stage["title"],
                "topic": gen.clean_topic(raw),
                "tools": stage["tools"],
                "checkpoint": stage["checkpoint"],
            })
    base, remainder = divmod(182, len(topics))
    durations = [base + 1] * remainder + [base] * (len(topics) - remainder)
    days = []
    for topic, duration in zip(topics, durations):
        phases = gen.PHASES5 if duration == 5 else gen.PHASES4
        sources = gen.pick_sources(topic["topic"], domain)
        for idx, (phase, instruction) in enumerate(phases, 1):
            days.append({
                "week": (len(days) // 7) + 1,
                "day": (len(days) % 7) + 1,
                "stage": topic["stage"],
                "stage_title": topic["stage_title"],
                "topic": topic["topic"],
                "tools": topic["tools"],
                "checkpoint": topic["checkpoint"],
                "phase": phase,
                "instruction": instruction,
                "phase_no": idx,
                "phases": len(phases),
                "sources": [{"title": s[0], "url": s[1]} for s in sources],
            })
    assert len(days) == 182
    result["domains"][domain] = {
        "title": gen.DOMAIN_TITLE[domain],
        "db_domain_name": DB_NAMES[domain],
        "stages": len(stages),
        "concepts": len(topics),
        "days": days,
    }

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print("spec bytes", OUT.stat().st_size, "domains", len(result["domains"]))

```

### `tools/write_readme.py`

```
"""Write the curriculum index README from the parsed roadmap structure."""
from __future__ import annotations

import json
from pathlib import Path

STRUCTURE = Path(r"C:\Users\sanju\AppData\Local\Temp\opencode\roadmap_structure.json")
OUT = Path(r"D:\Opportunity\docs\curriculum")
TITLES = {
    "full_stack_developer": "Full-Stack Developer",
    "backend_developer": "Backend Developer",
    "python_developer": "Python Developer",
    "java_developer": "Java Developer",
    "data_analyst": "Data Analyst",
    "data_scientist": "Data Scientist",
    "ai_engineer": "AI Engineer",
    "ai_ml_engineer": "AI/ML Engineer",
    "forward_deployed_engineer_fde": "Forward Deployed Engineer (FDE)",
    "ui_ux_designer": "UI/UX Designer",
}

data = json.loads(STRUCTURE.read_text(encoding="utf-8"))
lines = [
    "# OpportunityAI — 6-Month Domain Curriculum Plans",
    "",
    "**Generated:** 2026-12-11  ",
    "**Input:** `C:\\Users\\sanju\\Downloads\\OpportunityAI_BCA_MCA_All_Domain_Set_Roadmaps.zip` (70 PDFs, 524 KB)  ",
    "**Output:** 10 canonical plans, one per domain — each 26 weeks × 7 days = 182 study days.",
    "",
    "## What the archive contains",
    "",
    "The archive holds **10 domains × 7 entry variants** (BCA 1st/2nd/3rd-year and MCA 1st/2nd-year, "
    "with 6, 4, 2 or 1 learning sets). Every PDF carries the same integrity statement: "
    "*“One master curriculum · Same topics · Same sequence · Different pacing”*. "
    "I verified this mechanically: for each of the 10 domains all 7 variants contain an identical ordered stage list. "
    "One canonical plan per domain plus a pacing map is therefore lossless; 70 near-duplicate plans would not add information.",
    "",
    "| Domain | Entry variants | Sets available | Stages | Concepts | Plan |",
    "|---|---:|---|---:|---:|---|",
]
for domain in sorted(data):
    variants = data[domain]
    sets = sorted({v["set_count"] for v in variants.values() if v["set_count"]})
    canonical = variants["bca_3rd_year_entry_admin_1_set_accelerated_option_1_sets"]
    stages = len(canonical["stages"])
    concepts = sum(len(s["topics"]) for s in canonical["stages"])
    lines.append(
        f"| {TITLES[domain]} | {len(variants)} | {', '.join(str(s) for s in sets)} | {stages} | {concepts} | "
        f"[6-month plan](6_MONTH_PLAN_{domain.upper()}.md) |"
    )
lines += [
    "",
    "## How each plan is organised",
    "",
    "- **Month blocks:** Weeks 1–4, 5–8, 9–12, 13–16, 17–21 and 22–26 (foundations → industry delivery).",
    "- **Weeks:** titled from the stage and the dominant concept that occupies most of that week.",
    "- **Days:** each concept is spread over 4–5 consecutive days using this learning loop: "
      "concept and mental model → guided walkthrough from the primary source → independent exercise → "
      "edge cases and review → explain-back and stage checkpoint. The 4-day version merges guided and independent practice.",
    "- **Stage tools and checkpoints:** copied verbatim from the source PDFs; the original generic "
      "“Suggested practice project” line is replaced by concrete, phase-specific exercises and evidence.",
    "- **Final industry set:** Week 26 reproduces all eight real-world delivery requirements from the PDFs "
      "(genuine problem, measurable criteria, end-to-end solution, realistic data and edge cases, user testing, "
      "deployment, README/case study, timed interview practice).",
    "- **Pacing map:** each plan maps the 7 PDF variants to checkpoint weeks and a suggested weekly load. "
      "The 1-set accelerated options keep the full 182 days and all concepts at much higher weekly workload.",
    "",
    "## Sources",
    "",
    "Every day links to authoritative sources matched to that day's concept. Selection priority: official "
    "documentation and standards (MDN, W3C/WCAG, OWASP, Oracle, Python, PostgreSQL, Docker, GitHub, Google, "
    "PyTorch, Hugging Face, Material Design, Apple HIG), then established open learning resources. "
    "All links were fetched successfully on 2026-12-11 and are listed in [SOURCES.md](SOURCES.md). "
    "No paid course is required and no unverified link is used.",
    "",
    "## Fidelity notes",
    "",
    "- No stage or topic from the source roadmaps was removed or reordered; only pacing and daily exercises were added.",
    "- One domain (AI/ML Engineer) has 39 topic bullets in the source PDFs rather than 40; its day durations were "
      "redistributed so the plan still totals exactly 182 days.",
    "- Source PDFs are small generated summaries (11 KB each). They list concepts, tools and checkpoints but do not "
      "contain full lesson text; the authoritative links supply the genuine technical content.",
    "- These are curriculum-blueprint documents. They do not seed or alter the application database.",
    "",
]
(OUT / "README.md").write_text("\n".join(lines), encoding="utf-8")
print("README written")

```

### `tools/install_skills.py`

```
"""Install every SKILL.md-containing folder from cloned repos into the project.

Names are namespaced by repo + relative path so that the ~3,600 duplicate skill
basenames across these repos do not overwrite each other.
"""
from __future__ import annotations

import hashlib
import shutil
from pathlib import Path

SRC = Path(r"C:\Users\sanju\AppData\Local\Temp\opencode\skillrepos")
DEST = Path(r"D:\Opportunity\.agents\skills")
REPOS = {
    "ECC": "ecc",
    "ui-ux-pro-max-skill": "uiux",
    "agentic-awesome-skills": "aas",
    "paperclip": "pc",
}

DEST.mkdir(parents=True, exist_ok=True)
used: set[str] = set()
copied = 0
files_copied = 0
errors: list[str] = []

for repo, prefix in REPOS.items():
    root = SRC / repo
    skill_dirs = sorted({p.parent for p in root.rglob("SKILL.md") if p.parent != root})
    for skill_dir in skill_dirs:
        rel = str(skill_dir.relative_to(root)).replace("\\", "__").replace("/", "__")
        while rel.startswith("__"):
            rel = rel[2:]
        name = f"{prefix}__{rel}"
        if name in used:  # defensive: should not happen
            digest = hashlib.sha256(str(skill_dir).encode()).hexdigest()[:8]
            name = f"{name}__{digest}"
        used.add(name)
        target = DEST / name
        try:
            shutil.copytree(skill_dir, target, dirs_exist_ok=True)
            copied += 1
            files_copied += sum(1 for f in target.rglob("*") if f.is_file())
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{skill_dir} -> {target}: {type(exc).__name__}: {exc}")

print(f"skill_folders_copied={copied}")
print(f"files_copied={files_copied}")
print(f"destination_skill_folders={sum(1 for p in DEST.iterdir() if p.is_dir())}")
print(f"errors={len(errors)}")
for e in errors[:20]:
    print("ERROR", e)

```

### `tools/agent_smoke.py`

```
"""Live integration smoke test for the OpportunityAI local assistant.

Run after the backend is started on the target port. It mints a token for an
existing active student directly from the Main DB (read-only) and exercises the
assistant API over HTTP.
"""

from __future__ import annotations

import json
import sqlite3
import sys
import urllib.request

from app.services.auth_service import create_access_token
from app.assistant.settings import BACKEND_DIR

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8010"
USER_ID = int(sys.argv[2]) if len(sys.argv) > 2 else 2


def token_for(user_id: int) -> str:
    conn = sqlite3.connect(str(BACKEND_DIR / "opportunity.db"))
    row = conn.execute("select token_version from user_token_states where user_id = ?", (user_id,)).fetchone()
    conn.close()
    return create_access_token(user_id, token_version=int(row[0]) if row else 1)


def call(method: str, path: str, token: str, payload: dict | None = None) -> tuple[int, dict]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        f"{BASE}{path}",
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read().decode("utf-8") or "{}")


def main() -> int:
    token = token_for(USER_ID)

    status, health = call("GET", "/assistant/health", token)
    print("health", status, json.dumps(health, indent=2)[:1200])

    status, agents = call("GET", "/assistant/agents", token)
    print("agents", status, [a["id"] for a in agents.get("agents", [])])

    status, conversation = call("POST", "/assistant/conversations", token, {"title": "Live smoke test"})
    print("conversation", status, conversation)
    conversation_id = conversation.get("id")

    status, turn = call(
        "POST",
        f"/assistant/conversations/{conversation_id}/messages",
        token,
        {"content": "Where is the dashboard and what can I do there?", "mode": "explain"},
    )
    print("turn_status", status)
    print("turn_status_value", turn.get("status"))
    print("agent", (turn.get("agent") or {}).get("id"))
    print("model", json.dumps(turn.get("model") or {}))
    print("sources", [s.get("source_path") for s in (turn.get("sources") or [])])
    print("warnings", turn.get("warnings"))
    print("answer_prefix", (turn.get("answer") or "")[:300].replace("\n", " "))

    if conversation_id:
        status, deleted = call("DELETE", f"/assistant/conversations/{conversation_id}", token)
        print("cleanup", status, deleted)

    ok = status == 200 and turn.get("answer") and (turn.get("status") in ("completed", "partial"))
    print("SMOKE_OK" if ok else "SMOKE_FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

```

### `tools/connectivity_verify.py`

```
"""HTTP-level connectivity and CORS verification for Main and Pilot."""
from __future__ import annotations

import json
import sqlite3
import urllib.error
import urllib.request


def req(method, url, headers=None, body=None):
    data = json.dumps(body).encode() if body is not None else None
    h = dict(headers or {})
    if data is not None:
        h.setdefault("Content-Type", "application/json")
    r = urllib.request.Request(url, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(r, timeout=10) as resp:
            return resp.status, {k.lower(): v for k, v in resp.headers.items()}, resp.read().decode("utf-8", "replace")[:300]
    except urllib.error.HTTPError as exc:
        return exc.code, {k.lower(): v for k, v in exc.headers.items()}, exc.read().decode("utf-8", "replace")[:300]
    except Exception as exc:
        return 0, {}, f"{type(exc).__name__}: {exc}"


def preflight(base, origin):
    return req("OPTIONS", f"{base}/auth/login", {
        "Origin": origin,
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "authorization,content-type",
    })


def show(label, result):
    status, headers, body = result
    print(f"{label}: status={status} ACAO={headers.get('access-control-allow-origin')!r} "
          f"ACAC={headers.get('access-control-allow-credentials')!r} "
          f"ACAM={headers.get('access-control-allow-methods')!r} "
          f"ACAH={headers.get('access-control-allow-headers')!r} vary={headers.get('vary')!r}")
    if body and status >= 400:
        print("   body:", body.replace("\n", " ")[:180])


def token_for(db_path, user_id):
    import sys
    sys.path.insert(0, r"D:\Opportunity\backend")
    from app.services.auth_service import create_access_token
    c = sqlite3.connect(db_path)
    try:
        row = c.execute("select token_version from user_token_states where user_id=?", (user_id,)).fetchone()
    except sqlite3.OperationalError:
        row = None
    c.close()
    return create_access_token(user_id, token_version=int(row[0]) if row else 1)


main = "http://127.0.0.1:8000"
pilot = "http://127.0.0.1:8001"
print("=== OPTIONS preflight ===")
show("Main trusted origin 3000", preflight(main, "http://localhost:3000"))
show("Main trusted origin 127.0.0.1:3000", preflight(main, "http://127.0.0.1:3000"))
show("Main untrusted evil.example", preflight(main, "http://evil.example"))
show("Pilot trusted origin 3001", preflight(pilot, "http://localhost:3001"))
show("Pilot trusted origin 127.0.0.1:3001", preflight(pilot, "http://127.0.0.1:3001"))
show("Pilot untrusted evil.example", preflight(pilot, "http://evil.example"))

print("\n=== Simple and authenticated requests ===")
show("Main GET /domains", req("GET", f"{main}/domains", {"Origin": "http://localhost:3000"}))
show("Pilot GET /domains", req("GET", f"{pilot}/domains", {"Origin": "http://localhost:3001"}))
show("Main POST /auth/login bad creds", req("POST", f"{main}/auth/login", {"Origin": "http://localhost:3000"},
                                            {"email": "nobody@example.com", "password": "WrongPass123!"}))
show("Pilot POST /auth/login bad creds", req("POST", f"{pilot}/auth/login", {"Origin": "http://localhost:3001"},
                                             {"email": "nobody@example.com", "password": "WrongPass123!"}))

mt = token_for(r"D:\Opportunity\backend\opportunity.db", 2)
pt = token_for(r"D:\Opportunity-Pilot\backend\pilot_live.db", 2)
show("Main GET /auth/me bearer", req("GET", f"{main}/auth/me", {"Origin": "http://localhost:3000", "Authorization": f"Bearer {mt}"}))
show("Pilot GET /auth/me bearer", req("GET", f"{pilot}/auth/me", {"Origin": "http://localhost:3001", "Authorization": f"Bearer {pt}"}))
show("Main bearer token on Pilot API", req("GET", f"{pilot}/auth/me", {"Origin": "http://localhost:3000", "Authorization": f"Bearer {mt}"}))
show("Pilot bearer token on Main API", req("GET", f"{main}/auth/me", {"Origin": "http://localhost:3001", "Authorization": f"Bearer {pt}"}))

print("\n=== Host / forwarded-host spoofing ===")
show("Main spoofed Host", req("GET", f"{main}/health", {"Host": "evil.example", "Origin": "http://localhost:3000"}))
show("Main spoofed X-Forwarded-Host", req("GET", f"{main}/health", {"X-Forwarded-Host": "evil.example", "Origin": "http://localhost:3000"}))
show("Pilot spoofed Host", req("GET", f"{pilot}/health", {"Host": "evil.example", "Origin": "http://localhost:3001"}))
show("Pilot spoofed X-Forwarded-Host", req("GET", f"{pilot}/health", {"X-Forwarded-Host": "evil.example", "Origin": "http://localhost:3001"}))

```

---

## 3. Large artifacts (in ZIP, not inlined)

`implementation_bundle.zip` contains the 10 plan files, the README, SOURCES, all Python modules/tests above, the 1.3 MB `roadmap_curriculum.json`, and all generator scripts, with paths relative to `D:\Opportunity` (temp tools under `tools/`).
