# Main Unified Learning — Phase 1 Audit

**Date:** 2026-12-12
**Workspace:** `D:\Opportunity` (Main only; Pilot untouched)
**Baseline:** branch `integration/phase1-phase2-mastery`, HEAD `af316cf7ece1bf4217fc24c60b8ad7ba0158c0e1`, 12 untracked entries (prior work preserved). Main DB `backend\opportunity.db`, 93,777,920 B, SHA-256 `c82b538b99b82b9f854d0d60f1aad735c0a1e1d685fb667b15e0eee9c1642406`, integrity `ok`, 6 pre-existing `task_hints` FK violations. Main uses `opportunity.db` / ports 3000+8000; Pilot uses `pilot_live.db` / ports 3001+8001. No DB was modified in this phase.

---

## 1. Existing pages and feature map

| Page | Route | Features | Data source / API | Writes |
|---|---|---|---|---|
| Today | `/today` | Plan-driven current day; W1D1 welcome; on-track/behind badge; flattened quick checks across all concepts; ungated `TaskCard`s; strict reflection (≥5 chars each field); breadcrumbs to `/curriculum` and `/plan/{id}/syllabus` | `GET /curriculum/today`, `/curriculum/path`, `/curriculum/days/{w}/{d}` | quick checks; task attempts/hints; reflection (sets day completed) |
| Curriculum | `/curriculum` | Semester roadmap hub; path-set/semester budget; progress card (completed days %); 26 week cards with day status cells; spaced-review queue | `GET /curriculum/weeks`, `/curriculum/path` | spaced-review submissions only |
| Week | `/curriculum/week/[weekNum]` | Week header + goal; 7 day cards with lock state, concept/task counts; Start/Review Drill links | `GET /curriculum/weeks` (no dedicated week endpoint) | none |
| Day | `/curriculum/day/[weekNum]/[dayNum]` | Prepare checklist (local); previous-day recap; concept list with Core/Short Lesson/Go Deeper; `ConceptReader` modal; practice **gated** until all concepts complete/needs-revision; `TaskCard`s; wrap-up reflection; inline `UnderstandingPulse` | `GET /curriculum/today`, `/curriculum/days/{w}/{d}` | concept completion; understanding feedback; task attempts; misconception logs; reflection |
| Full Syllabus | `/plan/[id]/syllabus` | Plan header; program/semester/target role; metrics; 6 month-phase buttons; 26 week pills; selected-week day cards; full 26-week matrix; print/PDF; `TopicPillarsModal` | `GET /plans/{id}`, `/curriculum/path`, `/curriculum/weeks?domain_id=…`; domain inferred from `target_role` | none directly (modal writes attempts/CUI) |

## 2. Reusable components

| Component | Used by | Coupling / reuse notes |
|---|---|---|
| `ConceptReader` | day page | Full learning: 4-tier pedagogy, quick checks, visualizers, `completeConcept`, `UnderstandingPulse`. Props `{concept,onClose,onCompleted}`. Reusable in unified page. |
| `TaskCard` | today, day | Reusable; server-persisted hints; run/grade/attempt; optional `onAttemptSubmitted`. |
| `UnderstandingPulse` | `ConceptReader`, day wrap-up | Reusable; writes understanding feedback; tier adaptation only inside `ConceptReader`. |
| `SpacedReviewQueueCard` | curriculum | Self-fetching, no props; reuse in unified overview. |
| `TopicPillarsModal` | today, syllabus | Duplicate concept/task UI; local (non-persisted) hints; `taskId` fallback `1`; does not call `completeConcept`. Should be **replaced** by `ConceptReader` in the unified page. |
| `StudentPilotFeedbackWidget` | none | Dormant; API/table remain. Not migrated or deleted. |

## 3. Duplicate functionality

- Concept study: `ConceptReader` vs `TopicPillarsModal` — overlapping theory/program/visualizer; only `ConceptReader` has adaptive pedagogy and concept progress writes.
- Quick checks: flattened on Today vs per-concept in `ConceptReader`.
- Task practice: `TaskCard` vs `TopicPillarsModal` pillar 4 — duplicate run/grade/hint/attempt flows with different hint persistence.
- Reflection: Today and Day both call `submitReflection(dayId, …)` with different validation.
- Progress displays recalculated client-side on Curriculum, Week and Syllabus.
- Path/semester metadata rendered on Curriculum and Syllabus.

## 4. Authoritative data source (single source to preserve)

Backend router `/curriculum` (`backend/app/api/curriculum.py`) + `/curriculum/understanding` (`understanding.py`); service `curriculum_service.py`; tables: `curriculum_weeks`, `curriculum_days`, `concepts` (string IDs), `quick_check_questions`, `day_tasks`, `task_hints`, `student_day_progress`, `student_concept_progress`, `student_task_attempts`, `student_reflections`, CUI/understanding/misconception/spaced-review tables. Route params are **week_number/day_number**, not DB ids.

Server rules to preserve: concept completion immutable; 1-question concept completes on 1 correct answer, multi-question needs ≥2 distinct correct; wrong after 2 attempts → `needs_revision`; hints need ≥30 chars and sequential levels; reflection is the **only** UI action setting day progress `completed`; `GET /curriculum/today` has a write side-effect syncing plan steps.

## 5. Routes/links needing compatibility handling

Navbar `/today` and `/curriculum` (with active-prefix logic); in-page links from Dashboard, Plan detail, Curriculum, Week, Day, Today, Syllabus, Diagnostic result, Projects. Middleware allowlist names `/today*`, `/curriculum*` for `student` + `head_admin`; unified route must be added. No existing rewrites in `next.config.mjs`.

## 6. Risks if replaced without migration

1. Losing the plan-driven "current day" + plan-step sync from `/today`.
2. Losing gating semantics (day page gates practice; today shows all unlocked).
3. Losing adaptive pedagogy and explicit concept completion if `TopicPillarsModal` is reused instead of `ConceptReader`.
4. Losing reflection-driven day completion or spaced-review queue.
5. Losing domain inference from plan/role and authoring-only guards.
6. Breaking deep links/bookmarks and Navbar active states.

---

## 7. Consolidation decision

Build `/my-learning` with four in-page sections — Overview, Today, Weekly Plan, Full Syllabus — plus a topic reader overlay using `ConceptReader`. All data comes from the existing `/curriculum*` APIs. Legacy routes become thin server redirects preserving query/params. `TopicPillarsModal` is replaced by `ConceptReader`; `TaskCard`, `UnderstandingPulse` and `SpacedReviewQueueCard` are reused unchanged. No new curriculum data source, no new API endpoints, no DB schema change.
